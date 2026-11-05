import unittest

from ut.helper.helper import Helper


# -------------------
## UT for various invalid calls
class TestTp090Invalid(unittest.TestCase):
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
    def test_tp090_multiplier0(self):
        self.helper.log.ut_clear()

        self.helper.mut_init()
        self.helper.mut.thread_multiplier = 0

        self.assertEqual(len(self.helper.log.ut_lines), 1)
        self.assertEqual(self.helper.log.ut_lines[0], 'thread_multipler can not be 0, skipping')
