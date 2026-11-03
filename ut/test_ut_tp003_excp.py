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
    def test_tp003_excp_general(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()

        basic_urls = {
            '/excp-general': {'call-id': 1, 'status': 200, 'desc': 'gen excp Exception', 'content': 'mock_excp_general'},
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
            '/excp-client-error': {'call-id': 1, 'status': 200, 'desc': 'gen excp ClientError', 'content': 'mock_excp_client_error'},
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

        # sudo lsof -nP -iTCP:8001 -sTCP:LISTEN

    # # -------------------
    # # @pytest.mark.skip(reason='skip')
    # def test_tp003_excp_reset_error(self):
    #     self.helper.log.ut_clear()

    #     if self.helper.is_server_running():
    #         self.helper.exit_server()

    #     self.assertFalse(self.helper.is_server_running())
    #     self.helper.start_server()

    #     basic_urls = {
    #         '/excp-client-error': {'call-id': 1, 'status': 444, 'desc': 'gen excp ClientError'},
    #     }

    #     urls, exp_calls = self.helper.get_info_from('get', basic_urls)

    #     self.helper.mut_init()
    #     self.helper.mut.thread_multiplier = 1
    #     self.helper.mut.set_timeouts(1, 1, 1)
    #     self.helper.mut.set_excp_client_error_cb(self.helper.handle_excp_client_error)
    #     self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

    #     self.helper.print_utlines('here1')

    #     self.assertEqual(len(self.helper.last_calls), 1)
    #     for call_id, act_call_info in self.helper.last_calls.items():
    #         self.assertIn(call_id, exp_calls)
    #         exp_call_info = exp_calls[call_id]
    #         self.helper.assertCallInfo(self, act_call_info, exp_call_info)

    #     # all done, do some cleanup
    #     self.helper.exit_server()
    #     self.assertFalse(self.helper.is_server_running())

    # # sudo lsof -nP -iTCP:8001 -sTCP:LISTEN


# '/excp-connection-reset-error': {'desc': 'gen excp ConnectionResetError'},
# '/excp-incomplete-read-error': {'desc': 'gen excp asyncio.IncompleteReadError'},
# '/excp-general': {'desc': 'gen excp Exception'},
