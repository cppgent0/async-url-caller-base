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

        basic_urls = {
            # '/home': {'desc': 'home page'},
            # '/status_code_410': {'desc': 'dead page'},
            # '/status_code_444': {'desc': 'ngninx closed'},
            # '/status_code_301/redir-dest-301': {'desc': '301'},
            # '/status_code_302/redir-dest-302': {'desc': '302'},
            # '/redir-dest': {'desc': 'redirect destination'},
            # '/excp-connection-reset-error': {'desc': 'gen excp ConnectionResetError'},
            # '/excp-incomplete-read-error': {'desc': 'gen excp asyncio.IncompleteReadError'},
            '/excp-general': {'desc': 'gen excp Exception'},  # TODO fails
            '/home': {'desc': 'home page'},
            # '/junk': {'desc': 'unknown request type'},
        }

        # server_ip = '10.0.0.23'
        server_ip = '127.0.0.1:8001'
        server = f'http://{server_ip}'
        urls = {}
        for url, info in basic_urls.items():
            if url in urls:
                svc.log.warn(f'duplicate url: {url}, overwriting')
            # *  0:  "raw" vs "get"
            # *  1:  full url (including scheme)
            # *  2:  additional info for this call required by cb_xx function
            urls[url] = ('get', f'{server}{url}', info)

        self._called_count = 0
        start_time = time.time()
        caller = UrlCaller(svc.log)
        caller.run_all_tests(urls, self._cb_get, need_content=True, allow_redirects=False)
        elapsed = time.time() - start_time
        if self._called_count == 0:
            self._called_count = 1

        svc.log.line(f'handled      : {self._called_count: >2}    urls')
        svc.log.line(f'elapsed      : {elapsed: >5.2f} seconds, {1000 * (elapsed / self._called_count): >0.3f} ms/url')

    # --------------------
    def _cb_get(self, url, info, response, content):
        self._called_count += 1
        content = content.decode('utf-8').strip()

        svc.log.line(f'{self._called_count}] url: {url}')
        svc.log.line(f'   call type : {info[0]}')
        svc.log.line(f'   full url  : {info[1]}')
        svc.log.line(f'   exp desc  : {info[2]}')
        svc.log.line(f'   act status: {response.status}')
        if response.status in (301, 302):
            redir_page = response.headers['Location']
            svc.log.line(f'   redir url : {redir_page}')
        svc.log.line(f'   content   : "{content}"')

        if content == 'mock_excp_general':
            # simulate a thrown exception
            raise Exception('MockException')
