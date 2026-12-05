import asyncio
import os
import re
import ssl
import time
from dataclasses import dataclass

import aiohttp
from falcon_logger import FalconLogger

from .constants import Constants


# --------------------
## do async calls for a URL list
class AsyncUrlCallerBase:
    # --------------------
    ## constructor
    # @param logger    the logger to use. if None, then FalconLogger is used
    #                  the logger must have these functions:
    #                     line      - print a line
    #                     dbg       - print a debug line e.g. prefix "DBG"
    #                     exception - print exception information
    def __init__(self, logger=None):
        if logger is None:
            ## reference to the logger to use
            self._log = FalconLogger(mode='immediate')
            self._log.set_format('prefix')
        else:
            self._log = logger
        ## prefix tax in log lines
        self._tag = self.__class__.__name__

        ## ip address to use for raw calls
        self._ip_address = None
        ## ip port to use for raw calls
        self._port = None

        ## holds ssl information
        self._ssl_context = None
        ## allow redirect status codes
        self._allow_redirects = True

        ## max number of retry loops when a timeout occurs
        self._max_loops = 2
        ## max time out to wait for a response
        self._max_timeout = 9.0
        ## the timeout for socket connect and for socket read
        self._base_timeout = 4.0
        ## how long to pause the async thread when a timeout occurs
        self._delay = 0.300

        ## multiplier for cpu count for total number of threads
        self._thread_multiplier = 3

        ## True if is there ssl encryption, False otherwise
        self._is_https = True

        ## set default handler for general excp
        self._cb_handle_excp_general = self._default_excp_general
        ## set default handler for timeout error excp
        self._cb_handle_excp_timeout_error = self._default_excp_timeout_error
        ## set default handler for client error excp
        self._cb_handle_excp_client_error = self._default_excp_client_error
        ## set default handler for reset error excp
        self._cb_handle_excp_reset_error = self._default_excp_reset_error
        ## set default handler for unknown status code
        self._cb_handle_unknown_status_code = self._default_unknown_status_code

    # --------------------
    ## return current version string
    # @return current version string
    @property
    def version(self):
        return Constants.version

    # --------------------
    ## the thread multiplier.
    # This is used to calculated the number of threads:
    #   * number of cpus * this multiplier
    #
    # @param new_val   the new multiplier value
    def _set_thread_multiplier(self, new_val):
        if new_val == 0:
            self._log.err('thread_multipler can not be 0, skipping')
            return

        self._thread_multiplier = new_val

    ## setter for thread multiplier
    thread_multiplier = property(fset=_set_thread_multiplier)

    # --------------------
    ## these are parameters needed for raw calls.
    # @param ip_address   the IP address to use for these calls
    # @param port         the IP port to use, typically 443
    def set_raw_params(self, ip_address, port):
        self._ip_address = ip_address
        self._port = port

    # --------------------
    ## set timeout parameters
    # @param max_loops    the maximum number of times to retry
    # @param max_timeout  the maximum total accumulated timeout
    # @param timeouts     the individual timeout for socket connection and socket reads
    # @param delay        the delay between calls
    def set_timeouts(self, max_loops=None, max_timeout=None, timeouts=None, delay=None):
        if max_loops is None or max_loops <= 0:
            # reset to default
            self._max_loops = 2
        else:
            self._max_loops = max_loops

        if max_timeout is None or max_timeout <= 0:
            # reset to default
            self._max_timeout = 9.0
        else:
            self._max_timeout = max_timeout

        if timeouts is None or timeouts <= 0:
            # reset to default
            self._base_timeout = 4.0
        else:
            self._base_timeout = timeouts

        if delay is None or delay <= 0:
            # reset to default
            self._delay = 0.300
        else:
            self._delay = delay

    # -------------------
    ## default - exclude a url from running in a normal get()
    # @param url   the full url to skip
    # @return  if True, the url is skipped, otherwise it is run
    def is_excluded_get(self, url):  # pylint: disable=unused-argument
        # don't exclude
        return False

    # -------------------
    ## default - exclude a url from running in a raw request
    # @param url   the url to skip
    # @return  if True, the url is skipped, otherwise it is run
    def is_excluded_raw(self, url):  # pylint: disable=unused-argument
        # don't exclude
        return False

    # --------------------
    ## set the callback function for general exceptions
    # @param cb_func   the callback function to use
    def set_excp_general_cb(self, cb_func):
        self._cb_handle_excp_general = cb_func

    # --------------------
    ## set the callback function for TimeoutError exceptions
    # @param cb_func   the callback function to use
    def set_excp_timeout_error_cb(self, cb_func):
        self._cb_handle_excp_timeout_error = cb_func

    # --------------------
    ## set the callback function for ClientError exceptions
    # @param cb_func   the callback function to use
    def set_excp_client_error_cb(self, cb_func):
        self._cb_handle_excp_client_error = cb_func

    # --------------------
    ## set the callback function for ResetError exceptions in raw() calls
    # @param cb_func   the callback function to use
    def set_excp_reset_error_cb(self, cb_func):
        self._cb_handle_excp_reset_error = cb_func

    # --------------------
    ## set the callback function for handling unknown status codes in raw() calls
    # @param cb_func   the callback function to use
    def set_unknown_status_code_cb(self, cb_func):
        self._cb_handle_unknown_status_code = cb_func

    # --------------------
    ## run tests on all provided urls.
    # @param urls             a dict of urls to use;
    #                         key : the url with no scheme
    #                         info: a triplet or longer:
    #                           *  0:  "raw" vs "get"
    #                           *  1:  full url (including scheme)
    #                           *  2:  additional info for this call required by cb_xx function
    # @param cb_get           the callback function for HTTP GETs URLs
    # @param cb_raw           the callback function for URLs sent to ip_address/port
    # @param need_content     if True, the content is retrieved; default is False
    # @param allow_redirects  if True, reports 301 and 302's,
    #                         otherwise the final result is returned; default is True
    # @param is_https         if True, use SSL context
    def run_all_tests(self, urls, cb_get=None, cb_raw=None, need_content=False, allow_redirects=True, is_https=True):
        self._allow_redirects = allow_redirects
        self._is_https = is_https
        if self._is_https:
            self._ssl_context = ssl.create_default_context()
            self._ssl_context.check_hostname = False
            self._ssl_context.verify_mode = ssl.CERT_NONE
        else:
            self._ssl_context = None

        if not cb_get:
            cb_get = self._default_cb_get

        if not cb_raw:
            cb_raw = self._default_cb_raw

        time_start = time.monotonic()
        asyncio.run(self._run_tests_async(urls, cb_get, cb_raw, need_content))
        elapsed = time.monotonic() - time_start
        return elapsed

    # === private from here on

    ## used to simulate a Response object when there isn't one e.g. nginx 444s
    @dataclass
    class MockResponse:
        status: int
        history: dict
        url: str
        headers: str
        reason: str

    # --------------------
    ## run the async tests
    # @param urls          dict of urls:
    #                         key : the url with no scheme
    #                         info: a triplet or longer:
    #                           *  0:  "raw" vs "get"
    #                           *  1:  full url (including scheme)
    #                           *  2:  additional info for this call required by cb_xx function
    # @param cb_get        callback for "get" urls
    # @param cb_raw        callback for "raw" urls
    # @param need_content  if true, get the content and pass it to the cb_xx function
    async def _run_tests_async(self, urls, cb_get, cb_raw, need_content):
        num_threads = os.cpu_count() * self._thread_multiplier
        self._log.line(f'{self._tag}: num cpus: {os.cpu_count()}, threads: {num_threads}')
        semaphore = asyncio.Semaphore(num_threads)

        timeout_budget = aiohttp.ClientTimeout(connect=self._base_timeout, sock_read=self._base_timeout)
        # headers = {
        #     'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        #     'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
        # }
        headers = {
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
            ),
            'Accept': ('text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8'),
            'Accept-Language': 'en-US,en;q=0.9',
        }
        async with aiohttp.ClientSession(
            timeout=timeout_budget,
            headers=headers,
            connector=aiohttp.TCPConnector(ssl=self._ssl_context),
        ) as session:
            # --- async call to do a normal get
            async def bounded_fetch(url, info, cb_get, need_content):
                # Acquire the semaphore to respect the concurrency limit
                async with semaphore:
                    await self._fetch_get(session, url, info, cb_get, need_content)

            # --- async call to do a raw call e.g. CONNECT, PRI, etc.
            async def raw_fetch(url, info, cb_raw):
                async with semaphore:
                    await self._fetch_raw(url, info, cb_raw)

            # load tasks with all calls to do
            tasks = []
            for url, info in sorted(urls.items()):
                if info[0] == 'raw':
                    tasks.append(raw_fetch(url, info, cb_raw))
                else:
                    tasks.append(bounded_fetch(url, info, cb_get, need_content))

            await asyncio.gather(*tasks)

    # --------------------
    ## do the GET fetch for on the URL
    # @param session   reference to session object
    # @param key       raw url, no leading root e.g. https://your_server
    # @param info      triplet:
    #                    *  0:  "raw" vs "get": for this call should be "get"
    #                    *  1:  full url
    #                    *  2:  additional callers info for this call e.g. list of IPs
    # @param cb_get        callback function when
    # @param need_content   if true, then read and return the content of the call's response, else return None for content
    async def _fetch_get(self, session, key, info, cb_get, need_content):
        url = info[1]
        call_type = 'get'

        if self.is_excluded_get(key):
            return

        done = False
        loop = 0
        start_time = time.monotonic()
        while not done and loop < self._max_loops:
            loop += 1

            try:
                async with session.get(
                    url,
                    timeout=self._base_timeout,
                    ssl=self._ssl_context,
                    allow_redirects=self._allow_redirects,
                ) as response:
                    if need_content:
                        content = await response.read()
                    else:
                        content = None
                    if response.status == 503:
                        elapsed = time.monotonic() - start_time
                        if elapsed > self._max_timeout:
                            done = True
                        else:
                            time.sleep(self._delay)
                            self._delay = self._delay * 1.5
                    else:
                        cb_get(key, info, response, content)
                        done = True
            except asyncio.TimeoutError as excp:
                done = self._check_timeout_error(done, excp, start_time, key, info, loop)
            except (
                aiohttp.ClientOSError,
                aiohttp.ClientPayloadError,
                aiohttp.ClientError,
                aiohttp.InvalidURL,
                asyncio.IncompleteReadError,
            ) as excp:
                done = self._check_client_error(done, excp, key, info, cb_get)
            except Exception as excp:  # pylint: disable=broad-exception-caught
                self._cb_handle_excp_general(excp, call_type, key, info, response)
                done = True

    # -------------------
    ## do a fetch on a raw url
    # @param key       raw url, no leading root e.g. https://ip_addr
    # @param info      triplet:
    #                    *  0:  "raw" vs "get": for this call should be "get"
    #                    *  1:  full url
    #                    *  2:  additional callers info for this call e.g. list of IPs
    # @param cb_raw    callback function when
    async def _fetch_raw(self, key, info, cb_raw):  # pylint: disable=too-many-locals, too-many-statements
        url = info[1]
        call_type = 'raw'

        if self.is_excluded_raw(url):
            return

        request_lines = [
            f'{url} HTTP/1.1',
            f'Host: {self._ip_address}:{self._port}',
            'Content-Length: 0',
            'Connection: close',
            '',
            '',
        ]
        full_request = '\r\n'.join(request_lines)
        # print(f'full_request: >>>\n{full_request}\n<<<', flush=True)
        encoded_request = full_request.encode('latin-1', errors='ignore')

        done = False
        loop = 0
        start_time = time.monotonic()
        while not done and loop < self._max_loops:
            loop += 1

            response = None
            try:
                reader, writer = await asyncio.open_connection(self._ip_address, self._port, ssl=self._ssl_context)
                writer.write(encoded_request)
                await writer.drain()  # Ensure buffer is flushed

                response = await asyncio.wait_for(reader.read(10), timeout=self._base_timeout)

                content = ''
                if response is not None and response != b'':
                    remaining_data = await reader.read(4096)
                    response = response + remaining_data
                    content = response.decode('utf-8')

                if response is None or response == b'':
                    # this is an assumption based on what occurs with MKCOL calls
                    response = self.MockResponse(status=444, history={}, url=url, headers=None, reason='response is empty')
                else:
                    m = re.search(r'HTTP/.* (\d+) ', content)
                    if m:
                        status_code = m.group(1)
                    else:
                        status_code = 600
                        self._cb_handle_unknown_status_code(call_type, key, info, content, status_code)
                    response = self.MockResponse(status=status_code, history={}, url=url, headers=None, reason='response is empty')

                cb_raw(key, info, response, content)
                done = True

                # close after the wait_for otherwise socket may close
                writer.close()
                await writer.wait_closed()
            except asyncio.TimeoutError as excp:
                done = self._check_timeout_error(done, excp, start_time, key, info, loop)
            except (
                aiohttp.ClientOSError,
                aiohttp.ClientError,
                asyncio.IncompleteReadError,
                ConnectionResetError,
            ) as excp:
                done = self._check_client_error(done, excp, key, info, cb_raw)
            except OSError:
                self._log.line(f'({call_type}) excp OSError occurred for connection, url:{url}. Does server exist?')
                done = True
            except Exception as excp:  # pylint: disable=broad-exception-caught
                self._cb_handle_excp_general(excp, call_type, key, info, response)
                done = True

            # TODO excp reset error?
            # TODO unknown status code?

    # === check functions

    # -------------------
    ## check and handle a timeout error exception.
    # @param done        flag to indicate if the timeout loop should end
    # @param excp        the excp that was thrown
    # @param start_time  the start time of the loop
    # @param key         raw url, no leading root e.g. https://ip_addr
    # @param info        triplet:
    #                      *  0:  "raw" vs "get": for this call should be "get"
    #                      *  1:  full url
    #                      *  2:  additional callers info for this call e.g. list of IPs
    # @param loop        the current loop counter
    # @return the updated done value
    def _check_timeout_error(self, done, excp, start_time, key, info, loop):
        if done:
            # already claimed to be done
            return done

        elapsed = time.monotonic() - start_time
        call_type = info[0]
        self._cb_handle_excp_timeout_error(excp, call_type, key, info, loop, elapsed)
        if elapsed > self._max_timeout:
            done = True
        else:
            time.sleep(self._delay)
            self._delay = self._delay * 1.5
        return done

    # -------------------
    ## check and handle a client error exception.
    # @param done        flag to indicate if the timeout loop should end
    # @param excp        the excp that was thrown
    # @param key         raw url, no leading root e.g. https://ip_addr
    # @param info        triplet:
    #                      *  0:  "raw" vs "get": for this call should be "get"
    #                      *  1:  full url
    #                      *  2:  additional callers info for this call e.g. list of IPs
    # @param cb_func     the callback function to call
    # @return the updated done value
    def _check_client_error(self, done, excp, key, info, cb_func):
        url = info[1]
        if str(excp) in ['Server disconnected', 'Session is closed']:
            response = self.MockResponse(status=444, history={}, url=url, headers=None, reason='clienterror excp')
            content = b''
            cb_func(key, info, response, content)
            done = True
        else:
            call_type = info[0]
            self._cb_handle_excp_client_error(excp, call_type, key, info)
            done = True
        return done

    # === default handlers & callbacks

    # --------------------
    ## a default callback function for GET URLs
    # @param url       url w/ no scheme e.g. https://ip_addr
    # @param info      triplet:
    #                    *  0:  "raw" vs "get": for this call should be "get"
    #                    *  1:  full url
    #                    *  2:  additional callers info for this call e.g. list of IPs
    # @param response  reference to response from call
    # @param content   content returned by call
    def _default_cb_get(self, url, info, response, content=None):
        status_code = response.status

        # url => url with no scheme
        # info[0] => raw/get call
        # info[1] => url (with scheme)
        if content:
            content = content.decode('utf-8').strip()
        self._log.line(f'{info[0]}: {status_code} {url} {content}')

    # --------------------
    ## a default callback function for raw URLs
    # @param url       url w/ no scheme e.g. https://ip_addr
    # @param info      triplet:
    #                    *  0:  "raw" vs "get": for this call should be "raw"
    #                    *  1:  full url
    #                    *  2:  additional callers info for this call e.g. list of IPs
    # @param response  reference to response from call
    # @param content   content returned by call
    def _default_cb_raw(self, url, info, response, content=None):
        status_code = response.status

        # url => url with no scheme
        # info[0] => raw/get call
        # info[1] => url (with scheme)
        if content:
            content = content.decode('utf-8').strip()
        self._log.line(f'{info[0]}: {status_code} {url} {content}')

    # --------------------
    ## default function to handle reporting general exceptions
    # @param excp       reference to the exception
    # @param call_type  'raw' or 'get'
    # @param url        the url that was called
    # @param info       the associated info from the dict for this url
    # @param response   the response from the call
    def _default_excp_general(self, excp, call_type, url, info, response):
        # uncomment to debug
        # self._log.exception(excp, max_lines=10)

        self._log.err(f'({call_type}) General excp: unexpected error: {type(excp).__name__}')
        self._log.err(f'  url  : {url}')
        self._log.err(f'  full : {info[1]}')
        if call_type == 'get' and response is not None:
            redir_url = response.headers.get('Location')
            if redir_url is not None:
                self._log.err(f'  redir: {redir_url}')

    # --------------------
    ## default function to handle reporting TimeoutError exceptions
    # @param excp       reference to the exception
    # @param call_type  'raw' or 'get'
    # @param url        the url that was called
    # @param info       the associated info from the dict for this url
    # @param loop       which delay loop
    # @param elapsed    total time elasped since the call was invoked
    def _default_excp_timeout_error(self, excp, call_type, url, info, loop, elapsed):
        self._log.err(f'({call_type}) Timeout excp occurred, loop:{loop: >3} elapsed:{round(elapsed, 1)} {type(excp).__name__}')
        self._log.err(f'      {loop: >3}] {url} {info[1]}')

    # --------------------
    ## default function to handle reporting ClientError exceptions
    # @param excp       reference to the exception
    # @param call_type  'raw' or 'get'
    # @param url        the url that was called
    # @param info       the associated info from the dict for this url
    def _default_excp_client_error(self, excp, call_type, url, info):
        self._log.err(f'({call_type}) ClientError excp occurred: {type(excp).__name__}')
        self._log.err(f'      {url} {info[1]}')

    # --------------------
    ## default function to handle reporting ResetError or IncompleteReadError exceptions
    # @param excp       reference to the exception
    # @param call_type  'raw' or 'get'
    # @param url        the url that was called
    # @param info       the associated info from the dict for this url
    def _default_excp_reset_error(self, excp, call_type, url, info):
        self._log.err(f'({call_type}) Reset excp occurred: {type(excp).__name__}')
        self._log.err(f'      {url} {info[1]}')

    # --------------------
    ## default function to handle responses with unknown status codes
    # @param call_type    'raw' or 'get'
    # @param url          the url that was called
    # @param info         the associated info from the dict for this url
    # @param content      the returned content
    # @param status_code  the response status code
    def _default_unknown_status_code(self, call_type, url, info, content, status_code):
        self._log.err(f'({call_type}): unknown status code in response: assuming {status_code}')
        self._log.err(f'   url    : {url} {info[1]}')
        self._log.err(f'   content: "{content}"')
