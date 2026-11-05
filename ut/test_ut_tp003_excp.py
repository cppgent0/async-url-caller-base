import unittest

from ut.helper.helper import Helper


# -------------------
## UT for excps
class TestTp003Excp(unittest.TestCase):
    # --------------------
    ## done once at start of the unit test suite
    @classmethod
    def setUpClass(cls):
        pass

    # -------------------
    ## done once at start of each unit test in the suite
    def setUp(self):
        print('')

        self.helper = Helper()

    # -------------------
    ## done once at end of each unit test in the suite
    def tearDown(self):
        self.helper.kill_process()

    # --------------------
    ## done once at end of the unit test suite
    @classmethod
    def tearDownClass(cls):
        pass

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp003_excp_client_conn_error(self):
        self.helper.log.ut_clear()

        # ensure server is not running
        if self.helper.is_server_running():
            self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

        # try a call, should fail with excp
        basic_urls = {
            '/home': {
                'call-id': 1,
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'ClientConnectorError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_excp_client_error_cb(self.helper.handle_excp_client_error)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('here1')

        # excp shows up as a "call"
        self.assertEqual(len(self.helper.last_calls), 1)
        for call_id, act_call_info in self.helper.last_calls.items():
            self.assertIn(call_id, exp_calls)
            exp_call_info = exp_calls[call_id]
            self.helper.assert_call_info(self, act_call_info, exp_call_info)

        # still not running
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp003_excp_general(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()

        basic_urls = {
            '/excp-general': {'call-id': 1, 'status': 200, 'desc': 'gen excp', 'content': 'mock_excp_general', 'excp': 'Exception'},
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.set_excp_general_cb(self.helper.handle_excp_general)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp003 general')

        self.assertEqual(len(self.helper.last_calls), 1)
        for call_id, act_call_info in self.helper.last_calls.items():
            self.assertIn(call_id, exp_calls)
            exp_call_info = exp_calls[call_id]
            self.helper.assert_call_info(self, act_call_info, exp_call_info)

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp003_excp_client_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()

        basic_urls = {
            '/excp-client-error': {
                'call-id': 1,
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'ClientOSError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.set_excp_client_error_cb(self.helper.handle_excp_client_error)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp003 client-error')

        self.assertEqual(len(self.helper.last_calls), 1)
        for call_id, act_call_info in self.helper.last_calls.items():
            self.assertIn(call_id, exp_calls)
            exp_call_info = exp_calls[call_id]
            self.helper.assert_call_info(self, act_call_info, exp_call_info)

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp003_excp_payload_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()

        basic_urls = {
            '/excp-client-payload-error': {
                'call-id': 1,
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'ClientPayloadError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_excp_client_error_cb(self.helper.handle_excp_client_error)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('here1')

        self.assertEqual(len(self.helper.last_calls), 1)
        for call_id, act_call_info in self.helper.last_calls.items():
            self.assertIn(call_id, exp_calls)
            exp_call_info = exp_calls[call_id]
            self.helper.assert_call_info(self, act_call_info, exp_call_info)

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp003_excp_invalid_url(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()

        basic_urls = {
            '/excp-client-invalid_url': {
                'call-id': 1,
                'http': f'htxtp://{self.helper.server_host}:{self.helper.server_port}',
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'NonHttpUrlClientError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_excp_client_error_cb(self.helper.handle_excp_client_error)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('here1')

        self.assertEqual(len(self.helper.last_calls), 1)
        for call_id, act_call_info in self.helper.last_calls.items():
            self.assertIn(call_id, exp_calls)
            exp_call_info = exp_calls[call_id]
            self.helper.assert_call_info(self, act_call_info, exp_call_info)

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp003_excp_timeout_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()

        basic_urls = {
            '/excp-timeout-error': {
                'call-id': 1,
                'status': None,
                'desc': 'gen excp',
                'content': '1=0.3;2=0.6;',
                'excp': 'TimeoutError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_timeouts(0.500, 0.260, 0.100)
        self.helper.mut.set_excp_timeout_error_cb(self.helper.handle_timeout_error)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('here1')

        self.assertEqual(len(self.helper.last_calls), 1)
        for call_id, act_call_info in self.helper.last_calls.items():
            self.assertIn(call_id, exp_calls)
            exp_call_info = exp_calls[call_id]
            self.helper.assert_call_info(self, act_call_info, exp_call_info)

        # all done, do some cleanup
        # restore default timeouts
        self.helper.mut.set_timeouts(-1, -1, -1)
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # sudo lsof -nP -iTCP:8001 -sTCP:LISTEN

    # TODO check these are done for cb_get()
    # -1 asyncio.TimeoutError
    # ok aiohttp.InvalidURL          (subclass of ClientError) (Malformed HTTP headers / bad status line)
    # ok aiohttp.ClientError
    # ok ClientOSError
    # ok OSError (caused by a socket reset)
    # ok ClientPayloadError
    # ok Exception
    # ok ClientConnectorError (server not running)

    # TODO '/excp-timeout-error': {'desc': 'gen excp asyncio.TimeoutError'},
    # TODO '/excp-incomplete-read-error': {'desc': 'gen excp asyncio.IncompleteReadError'},
    # TODO '/excp-connection-reset-error': {'desc': 'gen excp ConnectionResetError'},
    # TODO '/excp-client-response-error' : {}


# TODO del; note: may apply for raw
# -------------------
# # @pytest.mark.skip(reason='skip')
# def test_tp003_excp_conn_reset_error(self):
#     self.helper.log.ut_clear()

#     if self.helper.is_server_running():
#         self.helper.exit_server()

#     self.assertFalse(self.helper.is_server_running())
#     self.helper.start_server()

#     basic_urls = {
#         '/excp-connection-reset-error': {
#             'call-id': 1,
#             'status': 500,
#             'desc': 'gen excp',
#             'content': '',
#             'excp': None,
#             # 'excp': 'ConnectionResetError',
#         },
#     }

#     urls, exp_calls = self.helper.get_info_from('get', basic_urls)

#     self.helper.mut_init()
#     self.helper.mut.thread_multiplier = 1
#     self.helper.mut.set_excp_reset_error_cb(self.helper.handle_excp_conn_reset_error)
#     self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

#     self.helper.print_utlines('here1')

#     self.assertEqual(len(self.helper.last_calls), 1)
#     for call_id, act_call_info in self.helper.last_calls.items():
#         self.assertIn(call_id, exp_calls)
#         exp_call_info = exp_calls[call_id]
#         self.helper.assert_call_info(self, act_call_info, exp_call_info)

#     # all done, do some cleanup
#     self.helper.exit_server()
#     self.assertFalse(self.helper.is_server_running())
