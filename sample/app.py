import time

from url_caller import UrlCaller

from sample.svc import svc


# --------------------
## sample App to set up a background process to run the OnelineServer and
# to run the OnelineClient locally
class App:
    # --------------------
    ## constructor
    def __init__(self):
        ## when done indicates all done with the bg process
        self._finished = False

        self._called_count = 0

    # --------------------
    ## initialize
    #
    # @return None
    def init(self):
        svc.log.info('App.init')

    # --------------------
    ## run the client for various scenarios
    #
    # @return None
    def run(self):
        svc.log.info('App.run')

        #                           *  0:  "raw" vs "get"
        #                           *  1:  full url (including scheme)
        #                           *  2:  additional info for this call required by cb_xx function
        basic_urls = {
            'home': {'desc': 'home page'},
            'career-cool-things': {'desc': 'career page'},
        }

        server_ip = '10.0.0.23'
        server = f'https://{server_ip}'
        urls = {}
        for url, info in basic_urls.items():
            if url in urls:
                svc.log.warn(f'duplicate url: {url}, overwriting')
            urls[url] = ('get', f'{server}/{url}', info)

        self._called_count = 0
        caller = UrlCaller(svc.log)
        start_time = time.time()
        caller = UrlCaller(svc.log)
        caller.run_all_tests(urls, self._cb_get, need_content=False)
        elapsed = time.time() - start_time
        svc.log.line(f'elapsed      : {elapsed: >5.2f} seconds, {1000 * (elapsed / self._called_count): >0.3f} ms/url')

        # --------------------

    def _cb_get(self, url, info, response, content):
        url = info[1]
        self._called_count += 1
        if self._called_count % 25 == 0:
            svc.log.dot()
        svc.log.line(f'{self._called_count}] {url} {info[2]} ')
