import unittest

from ut.helper.helper import Helper


# -------------------
## UT for basic, normal, green path tests for 'get' calls
class TestTp001BasicGet(unittest.TestCase):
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
    def test_tp001_basic_get(self):
        print(f'mut version: {self.helper.mut.version}')

        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        # check /home page
        basic_urls = {
            '/home': {'call-id': 1, 'status': 200, 'desc': 'home page'},
            '/status_code_410': {'call-id': 2, 'status': 410, 'desc': 'dead page'},
            '/redir-dest': {'call-id': 3, 'status': 200, 'desc': 'redirect destination'},
            '/status_code_444': {'call-id': 4, 'status': 444, 'desc': 'ngninx closed', 'content': ''},
            '/bad-url': {'call-id': 5, 'status': 444, 'desc': 'unknown url', 'content': ''},
            '/status_code_301/redir-dest-301': {'call-id': 6, 'status': 301, 'desc': '301', 'content': '', 'redir-page': '/redir-dest-301'},
            '/status_code_302/redir-dest-302': {'call-id': 7, 'status': 302, 'desc': '302', 'content': '', 'redir-page': '/redir-dest-302'},
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.set_timeouts(1, 1, 1)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp001 basic get')

        self.assertEqual(len(self.helper.last_calls), 7)
        for call_id, act_call_info in self.helper.last_calls.items():
            self.assertIn(call_id, exp_calls)
            exp_call_info = exp_calls[call_id]
            self.helper.assert_call_info(self, act_call_info, exp_call_info)

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp001_basic_get_excluded(self):
        print(f'mut version: {self.helper.mut.version}')

        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            '/home': {'call-id': 1, 'status': 200, 'desc': 'home page'},
            '/excluded': {'call-id': 2, 'status': 200, 'desc': 'home page'},
        }

        urls, _ = self.helper.get_info_from('get', basic_urls)

        from ut.helper.helper import ModuleUnderTest

        self.helper.mut = ModuleUnderTest()
        self.helper.mut_init()
        self.helper.mut.set_timeouts(1, 1, 1)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp001 excluded get')

        # if /excluded was not excluded, will be 2 calls
        # if excluded, will be 1 call
        self.assertEqual(len(self.helper.last_calls), 1)

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp001_basic_get_503(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            '/status_code_503': {
                'call-id': 1,
                'status': None,
                'desc': 'gen 503 HTML',
                'content': '1=0.3;2=0.6;',
                # 'excp': 'TimeoutError',
            },
        }

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        # allow 3 loops, but the max_timeout kicks in
        self.helper.mut.set_timeouts(max_loops=3, max_timeout=2.200, timeouts=0.260, delay=1.000)
        self.helper.mut.run_all_tests(urls, self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp001 503 response')

        self.assertEqual(len(self.helper.last_calls), 0)
        # TODO detect the 503 was returned. Coverage shows it, but there's no call to cb_get()

        # all done, do some cleanup
        # restore default timeouts
        self.helper.mut.set_timeouts(-1, -1, -1)
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())


# sudo lsof -nP -iTCP:8001 -sTCP:LISTEN


# TODO check with allow_redirects=True
