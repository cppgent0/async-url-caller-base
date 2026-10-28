import re

from src.async_url_caller_base import AsyncUrlCallerBase


# --------------------
## do async calls for a URL list
class UrlCaller(AsyncUrlCallerBase):
    # --------------------
    ## constructor
    # @param logger    the logger to use
    def __init__(self, logger):
        super().__init__(logger)

    # -------------------
    ## check if url should be excluded
    # @param url   the url to check
    # @return True to exclude the url, False otherwise
    def is_excluded_raw(self, url):
        # skip these since they are common but have no data or checks
        # all are 444's
        if url.startswith(
            (
                'PRI ',
                'MKCOL ',
                'PATCH ',
                'CONNECT ',
            )
        ):
            # known bad request methods
            return True

        if re.match(r'^.... ', url):
            # known bad request methods
            return True
        return False
