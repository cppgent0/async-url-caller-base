import unittest

from ut.helper.helper import Helper


# -------------------
## UT for basic, normal, green path tests for 'get' calls
class TestTp010DefaultGet(unittest.TestCase):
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
    def test_tp010_default_basic(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        # check /home page
        basic_urls = {
            '/home': {'call-id': 1, 'status': 200, 'desc': 'home page'},
        }

        urls, _ = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.run_all_tests(urls, cb_get=None, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp010 default cb_get()')
        self.assertEqual(len(self.helper.log.ut_lines), 2)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 36')
        self.assertEqual(self.helper.log.ut_lines[1], 'get: 200 /home Status: 200')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp010_default_excp_client_conn_error(self):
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

        urls, _ = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.run_all_tests(urls, cb_get=None, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp010 default client_conn_error()')
        self.assertEqual(len(self.helper.log.ut_lines), 3)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], '(get) ClientError excp occurred: ClientConnectorError')
        self.assertEqual(self.helper.log.ut_lines[2], '      /home http://127.0.0.1:8001/home')

        # still not running
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp010_default_excp_general(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            '/excp-general': {'call-id': 1, 'status': 200, 'desc': 'gen excp', 'content': 'mock_excp_general', 'excp': 'Exception'},
        }

        urls, _ = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.cb_verbose = True
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.run_all_tests(urls, cb_get=self.helper.cb_get, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp010 default general')

        self.assertEqual(len(self.helper.log.ut_lines), 10)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], 'get: 1] url: /excp-general')
        self.assertEqual(self.helper.log.ut_lines[2], '   call type : get')
        self.assertEqual(self.helper.log.ut_lines[3], '   full url  : http://127.0.0.1:8001/excp-general')
        self.assertEqual(self.helper.log.ut_lines[4], '   exp desc  : gen excp')
        self.assertEqual(self.helper.log.ut_lines[5], '   act status: 200')
        self.assertEqual(self.helper.log.ut_lines[6], '   content   : "mock_excp_general"')
        self.assertEqual(self.helper.log.ut_lines[7], '(get) General excp: unexpected error: Exception')
        self.assertEqual(self.helper.log.ut_lines[8], '  url  : /excp-general')
        self.assertEqual(self.helper.log.ut_lines[9], '  full : http://127.0.0.1:8001/excp-general')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp010_default_excp_client_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            '/excp-client-error': {
                'call-id': 1,
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'ClientOSError',
            },
        }

        urls, _ = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.cb_verbose = True
        self.helper.mut.thread_multiplier = 1
        self.helper.mut.run_all_tests(urls, cb_get=None, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp010 default client-error')

        self.assertEqual(len(self.helper.log.ut_lines), 3)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], '(get) ClientError excp occurred: ClientOSError')
        self.assertEqual(self.helper.log.ut_lines[2], '      /excp-client-error http://127.0.0.1:8001/excp-client-error')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp010_default_excp_payload_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            '/excp-client-payload-error': {
                'call-id': 1,
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'ClientPayloadError',
            },
        }

        urls, _ = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.cb_verbose = True
        self.helper.mut.run_all_tests(urls, cb_get=None, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp10 default payload')

        self.assertEqual(len(self.helper.log.ut_lines), 3)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], '(get) ClientError excp occurred: ClientPayloadError')
        self.assertEqual(self.helper.log.ut_lines[2], '      /excp-client-payload-error http://127.0.0.1:8001/excp-client-payload-error')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp010_default_excp_invalid_url(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            '/excp-client-invalid-url': {
                'call-id': 1,
                'http': f'htxtp://{self.helper.server_host}:{self.helper.server_port}',
                'status': 444,
                'desc': 'gen excp',
                'content': None,
                'excp': 'NonHttpUrlClientError',
            },
        }

        urls, _ = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.cb_verbose = True
        self.helper.mut.run_all_tests(urls, cb_get=None, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp010 default invalid_url')

        self.assertEqual(len(self.helper.log.ut_lines), 3)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], '(get) ClientError excp occurred: NonHttpUrlClientError')
        self.assertEqual(self.helper.log.ut_lines[2], '      /excp-client-invalid-url htxtp://127.0.0.1:8001/excp-client-invalid-url')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_tp010_default_excp_timeout_error(self):
        self.helper.log.ut_clear()

        if self.helper.is_server_running():
            self.helper.exit_server()

        self.assertFalse(self.helper.is_server_running())
        self.helper.start_server()
        self.assertTrue(self.helper.is_server_running())

        basic_urls = {
            '/excp-timeout-error': {
                'call-id': 1,
                'status': None,
                'desc': 'gen excp',
                'content': '1=0.3;2=0.6;',
                'excp': 'TimeoutError',
            },
        }

        urls, _ = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 1
        self.helper.cb_verbose = True
        # allow 3 loops, but the max_timeout kicks in
        self.helper.mut.set_timeouts(max_loops=3, max_timeout=0.500, timeouts=0.260, delay=0.100)
        self.helper.mut.run_all_tests(urls, cb_get=None, need_content=True, allow_redirects=False)

        self.helper.print_utlines('tp010 default timeout')

        self.assertEqual(len(self.helper.log.ut_lines), 5)
        self.assertEqual(self.helper.log.ut_lines[0], 'AsyncUrlCallerBase: num cpus: 12, threads: 12')
        self.assertEqual(self.helper.log.ut_lines[1], '(get) Timeout excp occurred, loop:  1 elapsed:0.3 TimeoutError')
        self.assertEqual(self.helper.log.ut_lines[2], '        1] /excp-timeout-error http://127.0.0.1:8001/excp-timeout-error')
        self.assertEqual(self.helper.log.ut_lines[3], '(get) Timeout excp occurred, loop:  2 elapsed:0.6 TimeoutError')
        self.assertEqual(self.helper.log.ut_lines[4], '        2] /excp-timeout-error http://127.0.0.1:8001/excp-timeout-error')

        # all done, do some cleanup
        # restore default timeouts
        self.helper.mut.set_timeouts(-1, -1, -1)
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())
