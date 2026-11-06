import unittest

from ut.helper.helper import Helper


# -------------------
## UT for basic, normal, green path tests for 'raw' calls
class TestTp002BasicRaw(unittest.TestCase):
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
    def test_tp002_basic(self):
        self.helper.log.ut_clear()

        # if self.helper.is_server_running():
        #     self.helper.exit_server()

        # self.assertFalse(self.helper.is_server_running())
        # self.helper.start_server()

        # # check /home page
        # basic_urls = {
        #     '/home': {'call-id': 1, 'status': 200, 'desc': 'home page'},
        #     '/status_code_410': {'call-id': 2, 'status': 410, 'desc': 'dead page'},
        #     '/redir-dest': {'call-id': 3, 'status': 200, 'desc': 'redirect destination'},
        #     '/status_code_444': {'call-id': 4, 'status': 444, 'desc': 'ngninx closed', 'content': ''},
        #     '/bad-url': {'call-id': 5, 'status': 444, 'desc': 'unknown url', 'content': ''},
        #     # TODO add 301
        #     # TODO add 302
        # }

        # urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        # self.helper.mut_init()
        # self.helper.mut.thread_multiplier = 1
        # self.helper.mut.set_timeouts(1, 1, 1)
        # self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        # self.helper.print_utlines('here1')

        # self.assertEqual(len(self.helper.last_calls), 5)
        # for call_id, act_call_info in self.helper.last_calls.items():
        #     self.assertIn(call_id, exp_calls)
        #     exp_call_info = exp_calls[call_id]
        #     self.helper.assertCallInfo(self, act_call_info, exp_call_info)

        # # all done, do some cleanup
        # self.helper.exit_server()
        # self.assertFalse(self.helper.is_server_running())

        # # sudo lsof -nP -iTCP:8001 -sTCP:LISTEN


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
