import unittest

from ut.helper.helper import Helper


# -------------------
## UT for excps when running cb_raw()
# ok asyncio.TimeoutError - run out of loops or max timeout
# ok ClientOSError
# ok Exception
#    OSError              - caused by a socket reset
#    aiohttp.ClientError
# -- ClientPayloadError - not used in raw
# -- aiohttp.InvalidURL   - not used in raw
# -- ClientConnectorError - server not running (see tp003 excp)
class TestTp004ExcpRaw(unittest.TestCase):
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
    def test_tp004_excp_general(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            'PATCH /excp-general': {
                'call-id': 1,
                'status': 444,
                'desc': 'gen excp',
                'content': 'mock_excp_general',  # gen the exception
                'excp': 'Exception',  # type of excp to expect
            },
        }

        urls, exp_calls = self.helper.get_info_from('raw', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_timeouts(1, 1, 1)
        self.helper.mut.set_excp_general_cb(self.helper.handle_excp_general)
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp004 raw excp general')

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
    def test_tp004_excp_conn_reset_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            'PATCH /excp-client-error': {
                'call-id': 1,
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'ConnectionResetError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('raw', basic_urls)

        self.helper.mut_init()
        self.helper.mut.set_excp_client_error_cb(self.helper.handle_excp_client_error)
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp004 client-error')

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
    def test_tp004_excp_timeout_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            'PATCH /excp-timeout-error': {
                'call-id': 1,
                'status': None,
                'desc': 'gen excp',
                'content': '1=0.3;2=0.6;',
                'excp': 'TimeoutError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('raw', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        # allow 3 loops, but the max_timeout kicks in
        self.helper.mut.set_timeouts(max_loops=3, max_timeout=0.500, timeouts=0.260, delay=0.100)
        self.helper.mut.set_excp_timeout_error_cb(self.helper.handle_timeout_error)
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp004 excp timeout')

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

    # # sudo lsof -nP -iTCP:8001 -sTCP:LISTEN
