## Common usage scenarios

These show some sample code from utilities I have using `AsyncUrlCallerBase`.

##### GET/POST URLs only

This scenario is used in a utility I have for checking my website correctly handles all valid pages. Also have a utilitiy for checking all URLs in my sitemap are valid and accessible. These are all `get` URLs.

Note: I can run this utility against the real website or against a dev version running on a local VirtualBox VM.
The output shows the results against the VM only. The real website takes longer.

```python
class CheckValidPages:
    # ...skipped...

    def _load_exp_urls(self):
        self._exp_urls = {}
        # skipped: collect all URLs for all valid pages

    def run_async_requests(self):
        self._errs = 0

        # note: these server variables are set for either a local VM or 
        # for my remote website  (arrizza.com) as needed
        server_host = '127.0.0.1'
        server_port = '8001'
        server_ip = f'{server_host}:{server_port}'

        urls = {}
        for key, info in self._exp_urls.items():
            urls[url] = ('get', f'{server_http}{url}', info)

        svc.log.highlight('starting async calls...')
        self._called_count = 0
        start_time = time.time()
        caller = AsyncUrlCaller(svc.log)
        caller.run_all_tests(urls, self._cb_get, need_content=True)
        elapsed = time.time() - start_time

        svc.log.highlight('done')
        svc.log.line(f'url list     : {len(self._exp_urls.keys()): >5}')
        svc.log.line(f'total urls   : {self._called_count: >5}')
        svc.log.line(f'elapsed      : {elapsed:>5.2f} seconds, {1000 * (elapsed / self._called_count):>0.3f} ms/url')
        svc.log.line(f'errs found    : {self._errs}')
        return self._errs

    # --------------------
    def _cb_get(self, key, info, response, content):
        url = info[1] # the full URL
        # track the total number of calls done
        self._called_count += 1

        # print a dot on stdout every so often for logging
        if self._called_count % 25 == 0:
            svc.log.dot()

        # check the call worked as expected, e.g. status code was 200, etc.
        self._check_content(response, url, self._called_count, info[2], content)
        # --- skipped --- 
```

Typical output:

```text
---> found: 1307 urls
---> starting async calls...
     AsyncUrlCaller: num cpus: 12, threads: 36
....................................................
---> done
     url list     :  1307
     total urls   :  1307
     elapsed      :  2.16 seconds, 1.650 ms/url
     errs found    : 0
```

#### Both "get" and "raw"

I keep track of all the IPs doing calls on my website. I use these to figure out which ones are likely hackers.
Then I use that list to update the website's UFW.

I also use this info to see if the nginx configuration is correct and handling the spammers and valid callers correctly.

And I have had other websites in the past e.g. a wiki, WordPress, and so I want to redirect any URLs from those old sites to the new one. The current one is static and so I can easily identify ALL valid URLs and mark the bad ones as a 410 or 444.

Note: I can run this utility only against the local VirtualBox VM.

```python
class AsyncUrlCaller(AsyncUrlCallerBase):
    def __init__(self, logger):
        super().__init__(logger)

    def is_excluded_raw(self, url):
        if url.startswith(
            (
                'PRI ',
                'MKCOL ',
                'PATCH ',
                'CONNECT ',
            )
        ):
            return True

        if re.match(r'^.... ', url):
            return True
        return False


class NginxTester:
    def run(self):
        urls = parser.load_all_logs(self._log_days)
        self._do_all_calls(urls)
        # ...skipped...

    def _do_all_calls(self, urls):
        last_url = ''
        url_count = 0
        for url, info in sorted(urls.items()):
            url_count += 1

        svc.log.highlight('starting async calls...')
        start_time = time.monotonic()
        caller = AsyncUrlCaller(svc.log)
        caller.set_raw_params(svc.cfg.vm_raw_ip, 443)
        self._res_data.start_bg_thread()
        caller.run_all_tests(fixed_urls, cb_get=self._cb_get, cb_raw=self._cb_raw, need_content=True)
        self._res_data.end_bg_thread()
        elapsed = time.monotonic() - start_time

        svc.log.highlight('done')
        svc.log.line(f'url list     : {len(urls.keys()): >5}')
        svc.log.line(f'total urls   : {self._called_count: >5}')
        # svc.log.line(f'fixed urls   : {len(fixed_urls): >5}')
        # svc.log.line(f'called urls  : {self._called_count: >5}')
        self._called_count += 1
        svc.log.line(f'elapsed      : {elapsed: >5.2f} seconds, {1000 * (elapsed / self._called_count): >0.3f} ms/url')

    def _cb_raw(self, key, info, response, content):
        self._called_count += 1
        status_code = response.status

        page = None
        for line in content.split('\n'):
            m = re.search(r'<h1>(.*)</h1>', line)
            if m:
                page = m.group(1)
                break

        # update current database (json) with results for this new/existing URL
        self._res_data.update_url(key, page, status_code, info)

    def _cb_get(self, key, info, response, content):
        self._called_count += 1
        status_code = response.status

        if (self._called_count % 1000) == 0:
            svc.log.dot()

        # ... skipped ...
        # update current database (json) with results for this new/existing URL
        self._res_data.update_url(key, page, status_code, info)
```

Typical output usually done daily:

```text
WARN skipped 24722 URLs with UFW ip addresses
     urls: 36001 entries in 15 of 262 log files
---> starting async calls...
     AsyncUrlCaller: num cpus: 12, threads: 36
.
WARN new   : "/9jcW"                                            "410 Gone"
WARN new   : "/Rmd9"                                            "410 Gone"
.
WARN new   : "/api/system/system/error_reporting_enabled"       "444 closed"
..
WARN new   : "/havoc/"                                          "410 Gone"
....
WARN new   : "/wiki/WhatLinksHere/Mock_Object_Types&limit=250&hideredirs=1&hidetrans=1" "200 Home - John Arrizza"
..
WARN new   : "/wiki/index.php?title=Special%3AUserLogin&returnto=Fast%2BInteger%2BRounding&returntoquery=oldid%3D967%26printable%3Dyes" "410 Gone"
WARN new   : "/wiki/index.php?title=Special%3AUserLogin&returnto=Main%2BPage&returntoquery=diff%3D19%26oldid%3D18" "410 Gone"
...
WARN new   : "/wp-content/plugins/super-forms/uploads/php/index.php?file=tf2rghf.jpg" "444 image"
WARN new   : "X"                                                "444 None"
---> done
     url list     : 36001
     total urls   : 14030
     elapsed      : 47.34 seconds, 3.374 ms/url
```

Typical output for running against all the URLs from all the logs I currently have:

```text
WARN skipped 808895 URLs with UFW ip addresses
     urls: 161270 entries in 262 of 262 log files
---> starting async calls...
     AsyncUrlCaller: num cpus: 12, threads: 36
.........................
.........................
..................
---> done
     url list     : 161270
     total urls   : 69223
     elapsed      : 158.22 seconds, 2.286 ms/url
```
