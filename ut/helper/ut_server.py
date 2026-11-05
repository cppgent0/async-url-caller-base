import asyncio
import socket
import struct
import time
from dataclasses import dataclass

_server_instance = None


# -------------------
@dataclass
class CallInfo:
    writer: any = None
    instruction: str = ''
    parts: list = ''
    call_type: str = ''
    page: str = ''
    status_code: int = 0
    response: str = ''


# -------------------
##  Read the HTTP request line
#   e.g. "GET /410 HTTP/1.1\r\n"
async def handle_client(reader, writer):
    # read request e.g., "GET /410 HTTP/1.1\r\n"
    data = await reader.readline()
    request_line = data.decode().strip()
    print(f'srvr: request_line: {request_line}', flush=True)

    if not request_line:
        print('    : request_line is empty, closing', flush=True)
        writer.close()
        await writer.wait_closed()
        return

    call_info = CallInfo()
    call_info.writer = writer
    # Extract the URL path from the request line
    try:
        call_info.call_type, call_info.instruction, _ = request_line.split(' ')
        call_info.parts = call_info.instruction.lstrip('/').split('/')
        call_info.page = call_info.parts[0]
    except (IndexError, ValueError):
        call_info.status_code = 998

    print(f'    : page: "{call_info.page}"', flush=True)

    if call_info.page == 'status_code_444':
        await handle_444(call_info)
        return

    # TODO for raw()
    # if call_info.page == 'excp-connection-reset-error':
    #     await handle_excp_connection_reset_error(call_info)
    #     return

    if call_info.page == 'excp-client-payload-error':
        await handle_excp_clientpayload_error(call_info)
        return

    if call_info.page == 'excp-client-error':
        await handle_excp_client_error(call_info)
        return

    print(f'page: {call_info.page}')
    if call_info.page == 'exit':
        handle_exit(call_info)
    elif call_info.page in ('home', 'redir-dest'):
        handle_normal_page(call_info)
    elif call_info.page == 'excp-timeout-error':
        handle_timeout_error_page(call_info)
    elif call_info.page in ('status_code_301', 'status_code_302'):
        handle_redirect_page(call_info)
    elif call_info.page.startswith('status_code_'):
        handle_status_code_page(call_info)
    elif call_info.page == 'excp-general':
        handle_excp_general(call_info)
    else:
        print('BUG : unknown request type', flush=True)
        print(f'BUG : call_type:{call_info.call_type} inst:{call_info.instruction} status_code:{call_info.status_code}', flush=True)

    call_info.writer.write(call_info.response.encode())
    await call_info.writer.drain()
    call_info.writer.close()
    await call_info.writer.wait_closed()

    if call_info.page == 'exit':
        if _server_instance:
            print('srvr: closing instance', flush=True)
            _server_instance.close()


# -------------------
def log_info(call_info):
    print(f'    : call_type:{call_info.call_type} inst:{call_info.instruction} status_code:{call_info.status_code}', flush=True)


# -------------------
def build_response(call_info):
    response_body = f'Status: {call_info.status_code}\n'
    call_info.response = ''
    call_info.response += f'HTTP/1.1 {call_info.status_code} OK\r\n'
    call_info.response += 'Content-Type: text/plain\r\n'
    call_info.response += f'Content-Length: {len(response_body)}\r\n'
    call_info.response += 'Connection: close\r\n'
    call_info.response += '\r\n'
    call_info.response += f'{response_body}'


# -------------------
def handle_normal_page(call_info):
    call_info.status_code = 200
    print(f'    : {call_info.status_code} page', flush=True)

    build_response(call_info)


# -------------------
def handle_status_code_page(call_info):
    call_info.status_code = call_info.page.replace('status_code_', '')
    call_info.status_code = int(call_info.status_code)

    print(f'    : {call_info.status_code} page', flush=True)
    build_response(call_info)


# -------------------
def handle_timeout_error_page(call_info):
    call_info.status_code = int(call_info.status_code)

    time.sleep(0.300)

    print(f'    : {call_info.status_code} page', flush=True)
    build_response(call_info)


# -------------------
def handle_exit(call_info):
    call_info.status_code = 200

    print('    : exiting server', flush=True)
    build_response(call_info)


# -------------------
# # handle 301 and 302 redirects
def handle_redirect_page(call_info):
    call_info.status_code = call_info.page.replace('status_code_', '')
    call_info.status_code = int(call_info.status_code)
    log_info(call_info)

    redirect_to = f'/{call_info.parts[1]}'
    print(f'    : {call_info.status_code} redirect-to:{redirect_to}', flush=True)

    # set up rebuild
    call_info.response = ''
    call_info.response += f'HTTP/1.1 {call_info.status_code} Redirect\r\n'
    call_info.response += f'Location: {redirect_to}\r\n'
    call_info.response += 'Content-Length: 0\r\n'
    call_info.response += 'Connection: close\r\n'
    call_info.response += '\r\n'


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
async def handle_444(call_info):
    call_info.status_code = 444
    log_info(call_info)
    print('    : handling 444', flush=True)

    # TODO del;
    # sock = self.writer.get_extra_info('socket')
    # if sock:
    #     # Disable Nagle's algorithm to flush data immediately
    #     sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

    call_info.writer.close()
    await call_info.writer.wait_closed()


# -------------------
## cause a ClientError excp on client
async def handle_excp_client_error(call_info):
    call_info.status_code = 999
    log_info(call_info)
    print('    : cause ClientError excp on client', flush=True)

    # Force the socket to instantly reset (send TCP RST)
    l_onoff = 1
    l_linger = 0
    call_info.writer.get_extra_info('socket').setsockopt(
        socket.SOL_SOCKET,
        socket.SO_LINGER,
        struct.pack('ii', l_onoff, l_linger),
    )
    call_info.writer.close()
    await call_info.writer.wait_closed()


# TODO del; may apply for raw()
# # -------------------
# ## cause a ConnectionResetError excp on client
# async def handle_excp_connection_reset_error(call_info):
#     call_info.status_code = 500
#     log_info(call_info)
#     print('    : cause ConnectionResetError excp on client', flush=True)

#     call_info.response = ''
#     call_info.response += 'HTTP/1.1 500 Internal Server Error\r\n'
#     call_info.response += 'Content-Length: 0\r\n'
#     call_info.response += 'Connection: close\r\n'
#     call_info.response += '\r\n'
#     print(f'    : {call_info.status_code} page', flush=True)
#     call_info.writer.write(call_info.response.encode())
#     await call_info.writer.drain()

#     call_info.writer.close()
#     await call_info.writer.wait_closed()


# -------------------
## cause an ClientPayloadError excp on client
async def handle_excp_clientpayload_error(call_info):
    call_info.status_code = 999
    log_info(call_info)
    print('    : cause ClientPayloadError excp on client', flush=True)

    # Promise 500 bytes, but only send 10 bytes before shutting down
    call_info.response = ''
    call_info.response += 'HTTP/1.1 200 OK\r\n'
    call_info.response += 'Content-Length: 500\r\n'
    call_info.response += 'Connection: close\r\n'
    call_info.response += '\r\nHalf data'
    call_info.writer.write(call_info.response.encode())
    await call_info.writer.drain()

    # Abruptly kill the connection so the client is left hungry for the remaining 491 bytes
    call_info.writer.close()
    await call_info.writer.wait_closed()


# -------------------
# cause cb_get to generate a mock Exception
def handle_excp_general(call_info):
    call_info.status_code = 200
    log_info(call_info)
    print('    : cause general excp on client', flush=True)

    response_body = 'mock_excp_general\r\n'
    call_info.response = ''
    call_info.response += f'HTTP/1.1 {call_info.status_code} OK\r\n'
    call_info.response += 'Content-Type: text/plain\r\n'
    call_info.response += f'Content-Length: {len(response_body)}\r\n'
    call_info.response += 'Connection: close\r\n'
    call_info.response += '\r\n'
    call_info.response += f'{response_body}'

    # # send random text
    # gibberish = b'\x00\x01\x02\xff\xfe\xfdMalformedDataNoHTTPHeadersHere'
    # self.writer.write(gibberish)
    # await self.writer.drain()
    # self.writer.close()
    # await self.writer.wait_closed()


# TODO add code to cause an aiohttp.InvalidURL subclass of ClientError
# self._writer.write(b"NOT_A_VALID_HTTP_STATUS_LINE\r\n\r\n")


# -------------------
async def run_server():
    global _server_instance  # pylint: disable=global-statement

    port = 8001
    _server_instance = await asyncio.start_server(
        handle_client,
        '127.0.0.1',
        port,
        backlog=100,
        start_serving=True,
        reuse_address=True,
    )

    try:
        print(f'srvr: started on port {port}', flush=True)
        async with _server_instance:
            await _server_instance.serve_forever()
    except asyncio.CancelledError:
        pass
    finally:
        # ensure the master socket closes  when KeyboardInterrupt is called
        print('srvr: closing master server socket...', flush=True)
        _server_instance.close()
        await _server_instance.wait_closed()


# -------------------
def main():
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        pass


# -------------------
main()
