import unittest

from ut.helper.helper import Helper


# -------------------
## UT for basic, normal, green path tests for 'raw' calls
class TestTp011DefaultRaw(unittest.TestCase):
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
    def test_tp011_default_basic(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        # check simple PATCH
        basic_urls = {
            'PATCH /patch-url': {'call-id': 1, 'status': 444, 'desc': 'patch-url', 'content': ''},
        }

        urls, _ = self.helper.get_info_from('raw', basic_urls)

        self.helper.mut_init()
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=None, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp011 default cb_raw()')
        self.assertEqual(len(self.helper.log.ut_lines), 2)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 36')
        # has trailing space because of the empty content
        self.assertEqual(self.helper.log.ut_lines[1], 'raw: 444 PATCH /patch-url ')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp011_default_excp_general(self):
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
                'content': 'mock_excp_general',
                'excp': 'Exception',
            },
        }

        urls, _ = self.helper.get_info_from('raw', basic_urls)

        self.helper.mut_init()
        self.helper.cb_verbose = True
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp011 default general')

        self.assertEqual(len(self.helper.log.ut_lines), 10)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], 'raw: 1] url: PATCH /excp-general')
        self.assertEqual(self.helper.log.ut_lines[2], '   call type : raw')
        self.assertEqual(self.helper.log.ut_lines[3], '   full url  : PATCH /excp-general')
        self.assertEqual(self.helper.log.ut_lines[4], '   exp desc  : gen excp')
        self.assertEqual(self.helper.log.ut_lines[5], '   act status: 444')
        self.assertEqual(self.helper.log.ut_lines[6], '   content   : "mock_excp_general"')
        self.assertEqual(self.helper.log.ut_lines[7], '(raw) General excp: unexpected error: Exception')
        self.assertEqual(self.helper.log.ut_lines[8], '  url  : PATCH /excp-general')
        self.assertEqual(self.helper.log.ut_lines[9], '  full : PATCH /excp-general')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp011_default_excp_conn_reset_error(self):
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

        urls, _ = self.helper.get_info_from('raw', basic_urls)

        self.helper.mut_init()
        self.helper.cb_verbose = True
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)
        self.helper.print_utlines('tp011 default conn_reset')

        self.assertEqual(len(self.helper.log.ut_lines), 3)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], '(raw) ClientError excp occurred: ConnectionResetError')
        self.assertEqual(self.helper.log.ut_lines[2], '      PATCH /excp-client-error PATCH /excp-client-error')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp011_default_excp_timeout_error(self):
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

        urls, _ = self.helper.get_info_from('raw', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.cb_verbose = True
        # allow 3 loops, but the max_timeout kicks in
        self.helper.mut.set_timeouts(max_loops=3, max_timeout=0.500, timeouts=0.260, delay=0.100)
        self.helper.mut.set_raw_params(self.helper.server_host, self.helper.server_port)
        self.helper.mut.run_all_tests(urls, cb_raw=self.helper.cb_raw, need_content=True, allow_redirects=False, is_https=False)

        self.helper.print_utlines('tp011 default timeout')

        self.assertEqual(len(self.helper.log.ut_lines), 5)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], '(raw) Timeout excp occurred, loop:  1 elapsed:0.3 TimeoutError')
        self.assertEqual(self.helper.log.ut_lines[2], '        1] PATCH /excp-timeout-error PATCH /excp-timeout-error')
        self.assertEqual(self.helper.log.ut_lines[3], '(raw) Timeout excp occurred, loop:  2 elapsed:0.6 TimeoutError')
        self.assertEqual(self.helper.log.ut_lines[4], '        2] PATCH /excp-timeout-error PATCH /excp-timeout-error')

        # all done, do some cleanup
        # restore default timeouts
        self.helper.mut.set_timeouts(-1, -1, -1)
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())
