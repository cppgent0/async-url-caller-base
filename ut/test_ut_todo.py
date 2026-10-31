import unittest

from falcon_logger import FalconLogger

from src.async_url_caller_base.caller_base import AsyncUrlCallerBase

log = FalconLogger(mode='ut')
log.set_format('none')


# -------------------
## UT for TODO ...
class TestTodo(unittest.TestCase):
    # --------------------
    ## done once at start of the unit test suite
    @classmethod
    def setUpClass(cls):
        pass

    # -------------------
    ## done once at start of each unit test in the suite
    def setUp(self):
        print('')
        self.mut = AsyncUrlCallerBase()

    # -------------------
    ## done once at end of each unit test in the suite
    def tearDown(self):
        pass

    # --------------------
    ## done once at end of the unit test suite
    @classmethod
    def tearDownClass(cls):
        pass

    # -------------------
    # @pytest.mark.skip(reason='skip')
    def test_todo_1(self):
        log.ut_clear()
        log.info('line1')
        log.info('line2')
        self.assertEqual(2, len(log.ut_lines))
        self.assertEqual('line1', log.ut_lines[0])
        self.assertEqual('line2', log.ut_lines[1])

        # TODO add UTs
        # self.assertTrue(self.mut.do_ut_true())
        # self.assertFalse(self.mut.do_ut_false())

    # TODO test bad schemes:
    # with pytest.raises((ValueError, Exception)) as exc_info:
    #     await my_async_fetch_function("ftp://127.0.0.1:8000/test")
    # print(f"Caught protocol error for FTP: {type(exc_info.value)}")

    # # 2. Test a localized scheme that doesn't use standard sockets
    # with pytest.raises((ValueError, Exception)):
    #     await my_async_fetch_function("file:///etc/passwd")

    # # 3. Test a completely typoed/malformed scheme
    # with pytest.raises((ValueError, Exception)):
    #     await my_async_fetch_function("htttps://google.com")


# import asyncio
# import pytest


# # Your hypothetical module function using asyncio streams
# async def fetch_status(url, port):
#     # Splits out host/path just as an example of an asyncio HTTP client call
#     path = url.split('/')[-1]
#     reader, writer = await asyncio.open_connection('127.0.0.1', port)

#     request = f'GET /{path} HTTP/1.1\r\nHost: localhost\r\n\r\n'
#     writer.write(request.encode())
#     await writer.drain()

#     # Read response line (e.g. "HTTP/1.1 410 OK\r\n")
#     response_line = await reader.readline()
#     writer.close()
#     await writer.wait_closed()

#     if not response_line:
#         return 444  # Server closed connection without bytes (simulating 444)

#     # Extract status code integer
#     return int(response_line.decode().split(' ')[1])


# @pytest.mark.asyncio
# async def test_async_url_calls():
#     port = 8001
#     # Start the test server in the background on the active loop
#     server = await asyncio.start_server(handle_client, '127.0.0.1', port)

#     try:
#         # Test normal 200
#         status = await fetch_status('http://localhost/200', port)
#         assert status == 200

#         # Test 410 Gone
#         status = await fetch_status('http://localhost/410', port)
#         assert status == 410

#         # Test Nginx 444 drop behavior
#         status = await fetch_status('http://localhost/444', port)
#         assert status == 444

#     finally:
#         # Gracefully shut down the server when finished
#         server.close()
#         await server.wait_closed()
