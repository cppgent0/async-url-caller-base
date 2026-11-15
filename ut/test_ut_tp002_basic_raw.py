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
    def test_tp002_basic_raw(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_raw_urls = {
            'PATCH /patch-url': {
                'call-id': 1,
                'status': 444,
                'desc': 'patch url page',
                'content': '',  # empty
            },
        }

        urls, exp_calls = self.helper.get_info_from('raw', basic_raw_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_timeouts(1, 1, 1)
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp002 basic raw')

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
    def test_tp002_basic_raw_excluded(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_raw_urls = {
            'PATCH /patch-url': {
                'call-id': 1,
                'status': 444,
                'desc': 'patch url page',
                'content': '',  # empty
            },
            'ABCD /some-url': {
                'call-id': 2,
                'status': 444,
                'desc': 'patch url page',
                'content': '',  # empty
            },
        }

        urls, _ = self.helper.get_info_from('raw', basic_raw_urls)

        from ut.helper.helper import ModuleUnderTest

        self.helper.mut = ModuleUnderTest()
        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp002 excluded raw')

        # if ABCD was not excluded, will be 2 calls
        # if excluded, will be 1 call
        self.assertEqual(len(self.helper.last_calls), 1)

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # sudo lsof -nP -iTCP:8001 -sTCP:LISTEN
