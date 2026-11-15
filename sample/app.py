import socket
import subprocess
import time

from url_caller import UrlCaller

from sample.svc import svc


# --------------------
## sample App to set up a background process to run the OnelineServer and
# to run the OnelineClient locally
class App:
    # --------------------
    ## constructor
    def __init__(self):
        ## when done indicates all done with the bg process
        self._finished = False

        self._called_count = 0

    # --------------------
    ## initialize
    #
    # @return None
    def init(self):
        pass

    # --------------------
    ## run the client for various scenarios
    #
    # @return None
    def run(self):
        basic_get_urls = {
            # TODO temp
            # '/home': {'desc': 'home page'},
            # '/status_code_410': {'desc': 'dead page'},
            # '/status_code_444': {'desc': 'ngninx closed'},
            # '/status_code_301/redir-dest-301': {'desc': '301'},
            # '/status_code_302/redir-dest-302': {'desc': '302'},
            # '/redir-dest': {'desc': 'redirect destination'},
            # '/excp-connection-reset-error': {'desc': 'gen excp ConnectionResetError'},
            # '/excp-incomplete-read-error': {'desc': 'gen excp asyncio.IncompleteReadError'},
            # '/excp-general': {'desc': 'gen excp Exception'},
            # '/junk': {'desc': 'unknown request type'},
        }
        basic_raw_urls = {
            'PATCH /patch-url': {'desc': 'patch url page'},
            'ABCD ': {'desc': 'abcd should be skipped'},
        }

        server_host = '127.0.0.1'
        server_port = '8001'
        server_ip = f'{server_host}:{server_port}'
        server_http = f'http://{server_ip}'

        caller = UrlCaller(svc.log)

        # start the server
        is_running = self.is_server_running(server_host, server_port)

        if is_running:
            svc.log.line('server is running, skipping ClientConnectorError test')
        else:
            self._check_client_connector_error(server_http, caller)
            self._start_server(server_host, server_port)

        svc.log.highlight('running all urls...')
        # load dict with urls and other info
        urls = {}
        for url, info in basic_get_urls.items():
            if url in urls:
                svc.log.warn(f'duplicate basic_get_urls: {url}, overwriting')
            # *  0:  "raw" vs "get"
            # *  1:  full url (including scheme)
            # *  2:  additional info for this call required by cb_xx function
            urls[url] = ('get', f'{server_http}{url}', info)

        for url, info in basic_raw_urls.items():
            if url in urls:
                svc.log.warn(f'duplicate basic_raw_urls: {url}, overwriting')
            urls[url] = ('raw', url, info)

        # run them all
        self._called_count = 0
        start_time = time.time()
        caller.set_raw_params(server_host, server_port)
        caller.run_all_tests(urls, self._cb_get, self._cb_raw, need_content=True, allow_redirects=False, is_https=False)
        elapsed = time.time() - start_time
        if self._called_count == 0:
            self._called_count = 1

        # TODO temp:
        # wait a bit...
        svc.log.line('admiring the results...')
        time.sleep(1.5)

        svc.log.line('request to exit the server...')
        self._exit_server(server_http, caller)

        svc.log.line(f'handled      : {self._called_count: >2}    urls')
        svc.log.line(f'elapsed      : {elapsed: >5.2f} seconds, {1000 * (elapsed / self._called_count): >0.3f} ms/url')

    # --------------------
    ## check ClientConnectorError will be thrown if the server is not up
    def _check_client_connector_error(self, server_http, caller):
        svc.log.highlight('server is not running, checking for ClientConnectorError...')
        home_url = '/home'
        home_urls = {}
        home_urls[home_url] = ('get', f'{server_http}{home_url}', {'desc': 'unknown request type'})
        caller.run_all_tests(home_urls, self._cb_get, need_content=True, allow_redirects=False)

    # --------------------
    def is_server_running(self, host, port, timeout=0.5):
        is_up = False
        try:
            # Create a raw TCP socket
            with socket.create_connection((host, port), timeout=timeout):
                is_up = True
            # socket is closed here
        except (ConnectionRefusedError, socket.timeout):
            is_up = False
        return is_up

    # --------------------
    def _start_server(self, host, port):
        svc.log.highlight('starting server...')
        server_cmd = ['bash', 'ut/helper/ut_run_server']
        process = subprocess.Popen(server_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        loop = 0
        while loop < 15:  # 1.5s or so
            loop += 1
            is_running = self.is_server_running(host, port)
            if is_running:
                svc.log.line(f'{loop: >3}] server has started')
                break
            svc.log.line(f'{loop: >3}] poll says bg process is started: {process.poll() is None}')
            time.sleep(0.100)

    # --------------------
    def _exit_server(self, server_http, caller):
        exit_url = '/exit'
        exit_urls = {}
        exit_urls[exit_url] = ('get', f'{server_http}{exit_url}', {'desc': 'unknown request type'})
        caller.run_all_tests(exit_urls, self._cb_get, need_content=True, allow_redirects=False)

    # --------------------
    def _cb_get(self, url, info, response, content):
        self._called_count += 1
        content = content.decode('utf-8').strip()

        svc.log.line(f'{self._called_count}] url: {url}')
        svc.log.line(f'   call type : {info[0]}')
        svc.log.line(f'   full url  : {info[1]}')
        svc.log.line(f'   exp desc  : {info[2]}')
        svc.log.line(f'   act status: {response.status}')
        if response.status in (301, 302):
            redir_page = response.headers['Location']
            svc.log.line(f'   redir url : {redir_page}')
        svc.log.line(f'   content   : "{content}"')

        if content == 'mock_excp_general':
            # simulate a thrown exception
            raise Exception('MockException')

    # --------------------
    def _cb_raw(self, url, info, response, content):
        self._called_count += 1
        content = content.strip()

        svc.log.line(f'{self._called_count}] url: {url}')
        svc.log.line(f'   call type : {info[0]}')
        svc.log.line(f'   full url  : {info[1]}')
        svc.log.line(f'   exp desc  : {info[2]}')
        svc.log.line(f'   act status: {response.status}')

    # raw
    #   PATCH /api/v1/users/42 HTTP/1.1\r\n
    #   Host: ://example.com\r\n
    #   Content-Type: application/merge-patch+json\r\n
    #   Content-Length: 34\r\n
    #   Connection: keep-alive\r\n
    #   \r\n
    #   {"email": "new-email@example.com"}
    #
    #   PRI * HTTP/2.0\r\n
    #   \r\n
    #   SM\r\n
    #   \r\n
    #
    #   MKCOL /public/folder HTTP/1.1\r\n
    #
    # def parse_incoming_method(raw_socket_bytes: bytes) -> str:
    #     Read just the very first chunk to inspect the method
    #     e.g., b"PATCH / " or b"PRI * "
    #     first_space = raw_socket_bytes.find(b' ')
    #     if first_space != -1:
    #       return raw_socket_bytes[:first_space].decode('ascii', errors='ignore')
    #     return "UNKNOWN"
