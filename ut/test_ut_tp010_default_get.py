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
    def test_tp001_basic(self):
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

        urls, exp_calls = self.helper.get_info_from('get', basic_urls)

        self.helper.mut_init()
        self.helper.mut.run_all_tests(urls, cb_get=None, need_content=True, allow_redirects=False)

        self.helper.print_utlines('default cb_get()')

        # all done, do some cleanup
        self.helper.exit_server()
        self.assertFalse(self.helper.is_server_running())

        # sudo lsof -nP -iTCP:8001 -sTCP:LISTEN


# TODO add exceptions here if possible
