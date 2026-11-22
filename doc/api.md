## API documentation

## AsyncUrlCallerBase

For real life examples, see `sample/app.py` or the calls in `ut/helper/helper.py` or unit tests.

#### Common functions

* `AsyncUrlCallerBase(logger)` - constructor
    * `logger` : (optional) pass in a logger for module to use. If not provided,
    [FalconLogger](https://arrizza.com/python-falcon-logger.html) is used. Note the logger must provide the following functions:
        * `err(msg)` - prints the error message
        * `line(msg)` - prints the line

* `run_all_tests(urls, cb_get=None, cb_raw=None, need_content=False, allow_redirects=True, is_https=True)` - runs all tests given in the urls parameter.

    * `urls` - a dict with the complete list of urls to call.
        * The key is the url (no scheme or ip address)
        * the body is a triplet:
            * item 0:  `get` or `raw` - use `get` is for HTTP GET URLs; use `raw` for all other URLs e.g. `PRI`, `MKCOL`, etc.
            * item 1: the full URL to use e.g. `http://127.0.0.1:8001/the-url-html`
            * item 2: any additional info (e.g. a dict) passed on to the cb_get, cb_raw callbacks

    * `cb_get` - a reference to the callback function for `get` URLs, e.g. `cb_get=self._my_get_cb`. If None, then the default callback is used, see below, or see `sample/app.py` for full example.
    * `cb_raw` - a reference to the callback function for `raw` URLs, e.g. `cb_rawself._my_raw_cb`. If None, then the default callback is used, see below, or see `sample/app.py` for full example.
    * `need_content` - if True, pass the full page content to the cb_xx functions, otherwise pass None.
    * `allow_redirects` - if True (default) allow redirected calls to occur. The cb_get will then get the final redirected call done. If False, will redirect the 301 or 302 content returned.
    * `is_https` - If True (default) will add SSL context for the async call, see `aiohttp`. To skip this, use False.

    ```python
    # example
    caller = AsyncUrlCaller(svc.log)
    caller.run_all_tests(urls, self._cb_get, self._cb_raw, need_content=True, allow_redirects=False, is_https=False)
    ```

* `cb_get(url, info, response, content=None)` - the default callback used when a `get` URL is called and completed.
    * `url` - the url called (no scheme or ip address)
    * `info` - the triplet provided in the `urls` dict
    * `response` - reference to the call response see `aiohttp`, e.g. response.status for the HTML status 200, 301, etc.
    * `content` - the page content from the call (may be None)

* `cb_raw(url, info, response, content=None)` - the default callback used when a `raw` URL is called and completed.
    * `url` - the raw value called (no scheme or ip address)
    * `info` - the triplet provided in the `urls` dict
    * `response` - reference to the call response
    * `content` - the page content from the call (may be None)

* `version` - (property) current version

* `thread_multiplier` - (property) sets the thread multiplier; default: 3

    ```python
    # example
    caller = AsyncUrlCallerBase()
    caller.thread_multiplier = 2
    # if the PC has 12 CPUs, then there will be 24 threads created and used
    ```

* `set_raw_parms(ip_address, port)` - used to set server information for `raw` URLs.
    * `ip_address` - the IP address of the server
    * `port` - the Port of the server

    Note: the `get` URLs use the full scheme, address and port specified in the triplet item[1].

    ```python
    # example
    server_host = '127.0.0.1'
    server_port = '8001'
    caller = AsyncUrlCallerBase()
    caller.set_raw_params(server_host, server_port)
    # any raw URLs will use this host and port
    ```

* `set_timeouts(max_loops=None, max_timeout=None, timeouts=None, delay=None)` - used to set timeouts for retries of calls.
    * `max_loops` - the maximum number of times to retry any calls; default: 2
    * `max_timeout` - the maximum total timeout in seconds for
      all retries to take; default: 9.0 seconds
    * `timeouts` - the individual timeout for any socket connection or
      socket read to take; default: 4.0 seconds
    * `delay` - the delay between calls; default: 0.300 seconds.
      Note: this is the value of the first delay in a call.
      Subsequent delays are multiplied by 1.5 for each loop

    ```python
    # example
    caller = AsyncUrlCallerBase()
    caller.set_timeouts(max_loops=3, max_timeout=10, timeouts=2.00, delay=1.000)
    ```

#### Callbacks - handle exceptions

When an exception occurs during a call, a callback function is used
depending on which exception occurred. The defaults generally just print to
stdout.

* `set_excp_general_cb(cb_func)` - set the callback for general exceptions to the given function.

    That function must have these arguments:
    * `excp` - a reference to the exception
    * `call_type` - either `raw` or `get`
    * `url` - the called URL (no scheme or ip address)
    * `info` - the info triplet
    * `response` - the response, if any, from the call

    ```python
    # example
    def _handler_excp(self, excp, call_type, url, info, response):
        # handle the Exception here
        pass

    caller = AsyncUrlCallerBase()
    caller.set_excp_general_cb(self._handle_excp)
    ```

* `set_excp_timeout_error_cb(cb_func)` - set the callback for TimeoutError exceptions to the given function.

    That function must have these arguments:
    * `excp` - a reference to the exception
    * `call_type` - either `raw` or `get`
    * `url` - the called URL (no scheme or ip address)
    * `info` - the info triplet
    * `loop` - which delay loop the exception occurred
    * `elapsed` - the total time, so far, since the call was invoked

    ```python
    # example
    def _handler_excp(self, excp, call_type, url, info, response, loop, elapsed):
        # handle the TimeoutError excp here
        pass

    caller = AsyncUrlCallerBase()
    caller.set_excp_timeout_error_cb(self._handle_excp)
    ```

* `set_excp_client_error_cb(cb_func)` - set the callback for ClientError exceptions to the given function.

    That function must have these arguments:
    * `excp` - a reference to the exception
    * `call_type` - either `raw` or `get`
    * `url` - the called URL (no scheme or ip address)
    * `info` - the info triplet

    ```python
    # example
    def _handler_excp(self, excp, call_type, url, info):
        # handle the ClientError excp here
        pass

    caller = AsyncUrlCallerBase()
    caller.set_excp_client_error_cb(self._handle_excp)
    ```

* `set_excp_reset_error_cb(cb_func)` - set the callback for ResetError exceptions to the given function.

    That function must have these arguments:
    * `excp` - a reference to the exception
    * `call_type` - either `raw` or `get`
    * `url` - the called URL (no scheme or ip address)
    * `info` - the info triplet

    ```python
    # example
    def _handler_excp(self, excp, call_type, url, info):
        # handle the ClientError excp here
        pass

    caller = AsyncUrlCallerBase()
    caller.set_excp_reset_error_cb(self._handle_excp)
    ```

* `set_unknown_status_code_cb(cb_func)` - set the callback for unknown status codes to the given function. This is used only for `raw` URL calls.

    That function must have these arguments:
    * `call_type` - either `raw` or `get`
    * `url` - the called URL (no scheme or ip address)
    * `info` - the info triplet
    * `content` - the content from the call
    * `status_code` - the status code used (currently set to 600)

    ```python
    # example
    def _handler_excp(self, excp, call_type, url, info, content, status_code):
        # handle the unknown status code here
        pass

    caller = AsyncUrlCallerBase()
    caller.set_unknown_status_code_cb(self._handle_excp)
    ```

#### Overridable

* `is_excluded_get(url)` - used to exclude `get` URLs. The default is to allow all URLs.

    ```python
    # example
    class UrlCaller(AsyncUrlCallerBase):
        def __init__(self, logger):
            super().__init__(logger)

        def is_excluded_get(self, url):
            if url.startswith('/some-prefix'):
                return True
            return False
    ```

* `is_excluded_raw(url)` - used to exclude `raw` URLs. The default is to allow all URLs.

    ```python
    # example
    class UrlCaller(AsyncUrlCallerBase):
        def __init__(self, logger):
            super().__init__(logger)

        def is_excluded_raw(self, url):
            if url.startswith('PRI '):
                return True
            return False
    ```
