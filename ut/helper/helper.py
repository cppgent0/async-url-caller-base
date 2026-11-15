import socket
import subprocess
import time

import aiohttp
import psutil
from falcon_logger import FalconLogger

from src.async_url_caller_base.caller_base import AsyncUrlCallerBase


# --------------------
class ModuleUnderTest(AsyncUrlCallerBase):
    # -------------------
    def is_excluded_get(self, url):
        if url == '/excluded':
            return True
        return False

    # -------------------
    def is_excluded_raw(self, url):
        if url.startswith('ABCD '):
            return True
        return False


# --------------------
class Helper:
    # --------------------
    def __init__(self):
        self.server_host = '127.0.0.1'
        self.server_port = '8001'
        self.server_ip = f'{self.server_host}:{self.server_port}'
        self.server_http = f'http://{self.server_ip}'

        self.log = FalconLogger(mode='ut')
        self.log.set_format('none')

        self.mut = AsyncUrlCallerBase(self.log)

        self.process = None

        self.call_count = 0
        self.last_calls = {}
        self.cb_verbose = True

    # === log related
    def print_utlines(self, prefix=''):
        if self.cb_verbose:
            print(f'dbg {prefix}: ut lines: {len(self.log.ut_lines)}')
            for lineno, line in enumerate(self.log.ut_lines):
                print(f'dbg {lineno: >3}: {line}')

    # === mut related
    def mut_init(self):
        self.last_calls = {}
        self.cb_verbose = True

    # === server related

    # --------------------
    def kill_process(self):
        if self.process is None:
            return

        for loop in range(5):
            if self.process.poll() is not None:
                self.process = None
                break

            print(f'loop {loop}: killing process...')
            # kill processes downwards otherwise zpm is killed
            parent = psutil.Process(self.process.pid)
            children = parent.children(recursive=True)
            for child in children:
                try:
                    child.kill()  # Instantly sends SIGKILL directly to the child PID
                except psutil.NoSuchProcess:
                    pass
            parent.kill()
            self.process.wait()

        if self.process is not None:
            print(f'loop {loop}: failed to kill process...')

    # --------------------
    def is_server_running(self):
        is_up = False
        timeout = 0.500
        try:
            # Create a raw TCP socket
            with socket.create_connection((self.server_host, self.server_port), timeout=timeout):
                is_up = True
            # at this point: socket is closed
        except (ConnectionRefusedError, socket.timeout):
            is_up = False
        return is_up

    # --------------------
    def start_server(self):
        # svc.log.highlight('starting server...')
        server_cmd = ['bash', 'ut/helper/ut_run_server']
        self.process = subprocess.Popen(  # pylint: disable=consider-using-with
            server_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        loop = 0
        while loop < 15:  # 1.5s or so
            loop += 1
            is_running = self.is_server_running()
            if is_running:
                # svc.log.line(f'{loop: >3}] server has started')
                break
            # svc.log.line(f'{loop: >3}] poll says bg process is started: {process.poll() is None}')
            time.sleep(0.100)

    # --------------------
    def exit_server(self):
        exit_url = '/exit'
        exit_urls = {}
        exit_urls[exit_url] = ('get', f'{self.server_http}{exit_url}', {'desc': 'exit server'})
        self.mut.run_all_tests(exit_urls, self.cb_get, need_content=True, allow_redirects=False)
        time.sleep(0.200)

    # --------------------
    def get_full_url(self, server_http, url):
        return f'{server_http}{url}'

    # --------------------
    def get_server_http(self, call_info):
        server_http = self.server_http
        if 'http' in call_info:
            server_http = call_info['http']
        return server_http

    # --------------------
    def get_info_from(self, call_type, basic_urls):
        urls = {}
        call_exp_info = {}
        for url, info in basic_urls.items():
            if url in urls:
                print(f'warn: duplicate url: {url}, overwriting')
            # *  0:  "raw" vs "get"
            # *  1:  full url (including scheme)
            # *  2:  additional info for this call required by cb_xx function

            server_http = self.get_server_http(info)
            full_url = url
            if call_type == 'get':
                full_url = self.get_full_url(server_http, url)
            urls[url] = (call_type, full_url, info)

            call_id = info['call-id']
            exp_status = info['status']
            if 'content' in info:
                exp_content = info['content']
            else:
                exp_content = f'Status: {exp_status}'

            exp_redir = None
            if exp_status in [301, 302]:
                exp_redir = info['redir-page']

            exp_excp = None
            if 'excp' in info:
                exp_excp = info['excp']

            call_exp_info[call_id] = {
                'call-type': call_type,
                'http': server_http,
                'url': url,
                'full-url': full_url,
                'status': exp_status,
                'content': exp_content,
                'desc': info['desc'],
                'redir-page': exp_redir,
                'excp': exp_excp,
            }

        return urls, call_exp_info

    # --------------------
    def assert_call_info(self, ut_ref, call_info, exp_call_info):
        exp_url = exp_call_info['url']
        exp_call_type = exp_call_info['call-type']
        ut_ref.assertEqual(call_info['url'], exp_url)
        ut_ref.assertEqual(call_info['full-url'], exp_call_info['full-url'])
        ut_ref.assertEqual(call_info['act-call-type'], exp_call_type)
        ut_ref.assertEqual(call_info['req-call-type'], exp_call_type)
        ut_ref.assertEqual(call_info['act-desc'], exp_call_info['desc'])
        ut_ref.assertEqual(call_info['act-status'], exp_call_info['status'])
        ut_ref.assertEqual(call_info['redir-page'], exp_call_info['redir-page'])
        ut_ref.assertEqual(call_info['content'], exp_call_info['content'])
        ut_ref.assertEqual(call_info['excp'], exp_call_info['excp'])

    # === default callbacks

    # --------------------
    def cb_get(self, url, info, response, content):
        # print(f'@@@ cb_get: {url}')
        if url == '/exit':
            return

        call_id = info[2]['call-id']
        self.call_count += 1

        # print(f'info: {info[2]["desc"]}')
        call_info = {
            'call-count': self.call_count,
            'url': url,
            'act-call-type': 'get',
            'req-call-type': info[0],
            'full-url': info[1],
            'act-desc': info[2]['desc'],
            'act-status': response.status,
            'redir-page': None,
            'content': None,
            'excp': None,
        }
        if call_id in self.last_calls:
            self.log.bug(f'cb_get: call-id:{call_id} is already in self.last_calls: {self.last_calls[call_id]}')
        self.last_calls[call_id] = call_info
        if self.cb_verbose:
            self.log.line(f'get: {call_info["call-count"]}] url: {call_info["url"]}')
            self.log.line(f'   call type : {call_info["req-call-type"]}')
            self.log.line(f'   full url  : {call_info["full-url"]}')
            self.log.line(f'   exp desc  : {call_info["act-desc"]}')
            self.log.line(f'   act status: {call_info["act-status"]}')

        call_info['content'] = content.decode('utf-8').strip()
        if self.cb_verbose:
            self.log.line(f'   content   : "{call_info["content"]}"')

        if response.status in [301, 302]:
            redir_page = response.headers['Location']
            call_info['redir-page'] = redir_page
            if self.cb_verbose:
                self.log.line(f'   redir url : {redir_page}')

        # simulate thrown exceptions
        if call_info['content'] == 'mock_excp_general':
            raise Exception('MockException')  # pylint: disable=broad-exception-raised

        if call_info['content'] == 'mock_excp_client_error':
            raise aiohttp.ClientError

    # --------------------
    def cb_raw(self, url, info, response, content):
        # print(f'@@@ cb_raw: {url}')
        call_id = info[2]['call-id']
        self.call_count += 1

        # print(f'info: {info[2]["desc"]}')
        call_info = {
            'call-count': self.call_count,
            'url': url,
            'act-call-type': 'raw',
            'req-call-type': info[0],
            'full-url': info[1],
            'act-desc': info[2]['desc'],
            'act-status': 444,
            'redir-page': None,
            'content': None,
            'excp': None,
        }
        if call_id in self.last_calls:
            self.log.bug(f'cb_raw: call-id:{call_id} is already in self.last_calls: {self.last_calls[call_id]}')
        self.last_calls[call_id] = call_info
        if self.cb_verbose:
            self.log.line(f'raw: {call_info["call-count"]}] url: {call_info["url"]}')
            self.log.line(f'   call type : {call_info["req-call-type"]}')
            self.log.line(f'   full url  : {call_info["full-url"]}')
            self.log.line(f'   exp desc  : {call_info["act-desc"]}')
            self.log.line(f'   act status: {call_info["act-status"]}')

        call_info['content'] = info[2]['content']
        if self.cb_verbose:
            self.log.line(f'   content   : "{call_info["content"]}"')

        # simulate thrown exceptions
        if call_info['content'] == 'mock_excp_general':
            raise Exception('MockException')  # pylint: disable=broad-exception-raised

        if call_info['content'] == 'mock_excp_client_error':
            raise aiohttp.ClientError

    # --------------------
    def handle_excp_general(self, excp, _call_type, url, info, _response):
        # TODO why is this happening on an /exit call??
        if url == '/exit':
            return

        # self.log.dbg(f'@@ handle_excp_general: {info}')
        call_id = info[2]['call-id']
        if call_id not in self.last_calls:
            self.log.bug(f'handle_excp_general: call-id:{call_id} missing in self.last_calls')
            return
        call_info = self.last_calls[call_id]
        call_info['excp'] = type(excp).__name__
        if self.cb_verbose:
            self.log.line(f'   excp      : {call_info["excp"]} (general)')

    # --------------------
    def handle_excp_client_error(self, excp, call_type, url, info):
        excp_name = type(excp).__name__
        if excp_name in [
            'ConnectionResetError',
            'ClientConnectorError',
            'ClientOSError',
            'ClientPayloadError',
            'NonHttpUrlClientError',
        ]:
            call_id = info[2]['call-id']
            self.call_count += 1
            # TODO move this to a common function
            call_info = {
                'call-count': self.call_count,
                'url': url,
                'act-call-type': call_type,
                'req-call-type': info[0],
                'full-url': info[1],
                'act-desc': info[2]['desc'],
                'act-status': 444,
                'redir-page': None,
                'content': None,
                'excp': excp_name,
            }
            if call_id in self.last_calls:
                self.log.bug(f'call-id:{call_id} is already in self.last_calls: {self.last_calls[call_id]}')
            self.last_calls[call_id] = call_info
            if self.cb_verbose:
                self.log.line(f'{call_info["call-count"]}] url: {call_info["url"]}')
                self.log.line(f'   call type : {call_info["req-call-type"]}')
                self.log.line(f'   full url  : {call_info["full-url"]}')
                self.log.line(f'   exp desc  : {call_info["act-desc"]}')
                self.log.line(f'   act status: {call_info["act-status"]}')
                self.log.line('   content   : None')
        else:
            call_id = info[2]['call-id']
            if call_id not in self.last_calls:
                self.log.bug(f'handle_excp_client_error: call-id:{call_id} missing in self.last_calls')
                return
            call_info = self.last_calls[call_id]
        call_info['excp'] = type(excp).__name__
        if self.cb_verbose:
            self.log.line(f'   excp      : {call_info["excp"]} (clienterror)')

    # --------------------
    def handle_timeout_error(self, excp, call_type, url, info, loop, elapsed):
        # self.log.dbg(f'@@ handle_timeout_error: {info}')
        call_id = info[2]['call-id']
        self.call_count += 1
        if call_id not in self.last_calls:
            call_info = {
                'call-count': self.call_count,
                'url': url,
                'act-call-type': call_type,
                'req-call-type': info[0],
                'full-url': info[1],
                'act-desc': info[2]['desc'],
                'act-status': None,
                'redir-page': None,
                'content': '',
                'excp': None,
            }
            self.last_calls[call_id] = call_info

        call_info = self.last_calls[call_id]

        # track number of loops
        loop_info = f'{loop}={round(elapsed, 1)};'
        call_info['content'] += loop_info
        if self.cb_verbose:
            self.log.line(f'   loop      : {loop_info}')

        call_info['excp'] = type(excp).__name__
        if self.cb_verbose:
            self.log.line(f'   excp      : {call_info["excp"]} (timeout)')
        return True
