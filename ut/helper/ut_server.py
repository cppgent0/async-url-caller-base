import asyncio
import socket
import struct


# -------------------
class Server:
    # -------------------
    def __init__(self):
        self._writer: any = None
        self._instruction: str = ''
        self._parts: list = ''
        self._call_type: str = ''
        self._page: str = ''
        self._status_code: int = 0
        self._response: str = ''

    # -------------------
    ##  Read the HTTP request line
    #   e.g. "GET /410 HTTP/1.1\r\n"
    async def handle_client(self, reader, writer):
        # read request e.g., "GET /410 HTTP/1.1\r\n"
        data = await reader.readline()
        request_line = data.decode().strip()
        print(f'srvr: request_line: {request_line}', flush=True)

        if not request_line:
            print('    : request_line is empty, closing', flush=True)
            writer.close()
            await writer.wait_closed()
            return

        self._writer = writer
        # Extract the URL path from the request line
        try:
            self._call_type, self._instruction, _ = request_line.split(' ')
            self._parts = self._instruction.lstrip('/').split('/')
            self._page = self._parts[0]
        except (IndexError, ValueError):
            self._status_code = 998

        print(f'    : page: "{self._page}"', flush=True)

        if self._page == 'status_code_444':
            await self._handle_444()
            return

        if self._page == 'excp-connection-reset-error':
            await self._handle_excp_connection_reset_error()
            return

        if self._page == 'excp-incomplete-read-error':
            await self._handle_excp_incomplete_read_error()
            return

        if self._page in ('home', 'redir-dest'):
            self._handle_normal_page()
        elif self._page in ('status_code_301', 'status_code_302'):
            self._handle_redirect_page()
        elif self._page.startswith('status_code_'):
            self._handle_status_code_page()
        elif self._page == 'excp-general':
            await self._handle_excp_general()
        else:
            print('BUG : unknown request type', flush=True)
            print(f'BUG : call_type:{self._call_type} inst:{self._instruction} status_code:{self._status_code}', flush=True)

        self._writer.write(self._response.encode())
        await self._writer.drain()
        self._writer.close()
        await self._writer.wait_closed()

    # -------------------
    def _log_info(self):
        print(f'    : call_type:{self._call_type} inst:{self._instruction} status_code:{self._status_code}', flush=True)

    # -------------------
    def _build_response(self):
        response_body = f'Status: {self._status_code}\n'
        self._response = ''
        self._response += f'HTTP/1.1 {self._status_code} OK\r\n'
        self._response += 'Content-Type: text/plain\r\n'
        self._response += f'Content-Length: {len(response_body)}\r\n'
        self._response += 'Connection: close\r\n'
        self._response += '\r\n'
        self._response += f'{response_body}'

    # -------------------
    def _handle_status_code_page(self):
        self._status_code = self._page.replace('status_code_', '')
        self._status_code = int(self._status_code)

        print(f'    : {self._status_code} page', flush=True)
        self._build_response()

    # -------------------
    def _handle_normal_page(self):
        self._status_code = 200
        print(f'    : {self._status_code} page', flush=True)

        self._build_response()

    # -------------------
    # # handle 301 and 302 redirects
    def _handle_redirect_page(self):
        self._status_code = self._page.replace('status_code_', '')
        self._status_code = int(self._status_code)
        self._log_info()

        redirect_to = f'/{self._parts[1]}'
        print(f'    : {self._status_code} redirect-to:{redirect_to}', flush=True)

        # set up rebuild
        self._response = ''
        self._response += f'HTTP/1.1 {self._status_code} Redirect\r\n'
        self._response += f'Location: {redirect_to}\r\n'
        self._response += 'Content-Length: 0\r\n'
        self._response += 'Connection: close\r\n'
        self._response += '\r\n'

    # TODO handle legit raw calls
    # try:
    #     # Split the request line (e.g., "CONNECT google.com:443 HTTP/1.1")
    #     # parts[0] = Method, parts[1] = Target/Path
    #     parts = request_line.split(' ')
    #     method = parts[0].upper()
    #     raw_path = parts[1].strip('/')
    # except IndexError:
    #     method = "GET"
    #     raw_path = ""
    # # 1. Handle HTTP CONNECT Method
    # if method == "CONNECT":
    #     # Standard proxy response to a CONNECT request is 200 Connection Established
    #     response = (
    #         "HTTP/1.1 200 Connection Established\r\n"
    #         "Proxy-Agent: Mock-Asyncio-Test-Server\r\n"
    #         "\r\n"
    #     )
    #     writer.write(response.encode())
    #     await writer.drain()
    #     # NOTE: In a real proxy, you would now bridge this socket to the target.
    #     # For a unit test, you can just close it or write mock payload data here.
    #     writer.close()
    #     await writer.wait_closed()
    #     return

    # -------------------
    ## Nginx 444: close connection instantly without response
    async def _handle_444(self):
        self._status_code = 444
        self._log_info()
        print('    : handling 444', flush=True)

        # TODO del;
        # sock = self.writer.get_extra_info('socket')
        # if sock:
        #     # Disable Nagle's algorithm to flush data immediately
        #     sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

        self._writer.close()
        await self._writer.wait_closed()

    # -------------------
    ## cause a ConnectionResetError excp on client
    async def _handle_excp_connection_reset_error(self):
        self._status_code = 999
        self._log_info()
        print('    : cause ConnectionResetError excp on client', flush=True)

        # Force the socket to instantly reset (send TCP RST)
        l_onoff = 1
        l_linger = 0
        self._writer.get_extra_info('socket').setsockopt(
            socket.SOL_SOCKET,
            socket.SO_LINGER,
            struct.pack('ii', l_onoff, l_linger),
        )
        self._writer.close()
        await self._writer.wait_closed()

    # -------------------
    ## cause an asyncio.IncompleteReadError excp on client
    async def _handle_excp_incomplete_read_error(self):
        self._status_code = 999
        self._log_info()
        print('    : cause asyncio.IncompleteReadError excp on client', flush=True)

        # Promise 500 bytes, but only send 10 bytes before shutting down
        self._response = 'HTTP/1.1 200 OK\r\nContent-Length: 500\r\nConnection: close\r\n\r\nHalf data'
        self._writer.write(self._response.encode())
        await self._writer.drain()

        # Abruptly kill the connection so the client is left hungry for the remaining 491 bytes
        self._writer.close()
        await self._writer.wait_closed()

    # -------------------
    # Send random binary corruption that violates the HTTP protocol completely
    async def _handle_excp_general(self):
        self._status_code = 200
        self._log_info()
        print('    : cause general excp on client', flush=True)

        # Send a string that completely violates the HTTP protocol status line
        response_body = 'mock_excp_general\r\n'
        self._response = ''
        self._response += f'HTTP/1.1 {self._status_code} OK\r\n'
        self._response += 'Content-Type: text/plain\r\n'
        self._response += f'Content-Length: {len(response_body)}\r\n'
        self._response += 'Connection: close\r\n'
        self._response += '\r\n'
        self._response += f'{response_body}'

        # # send random text
        # gibberish = b'\x00\x01\x02\xff\xfe\xfdMalformedDataNoHTTPHeadersHere'
        # self.writer.write(gibberish)
        # await self.writer.drain()
        # self.writer.close()
        # await self.writer.wait_closed()

    # -------------------
    async def run_server(self):
        port = 8001
        server = await asyncio.start_server(
            self.handle_client,
            '127.0.0.1',
            port,
            backlog=100,
            start_serving=True,
            reuse_address=True,
        )
        print(f'srvr: started on port {port}', flush=True)
        async with server:
            await server.serve_forever()


# -------------------
def main():
    srvr = Server()
    try:
        asyncio.run(srvr.run_server())
    except KeyboardInterrupt:
        pass


# -------------------
main()
