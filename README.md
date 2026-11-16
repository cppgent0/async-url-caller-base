* website: [Website](https://arrizza.com/async-url-caller-base.html)
* copyright: [Copyright and License](https://arrizza.com/copyright-license.html)
* repo status: [Repo Information](https://arrizza.com/repo-information.html)
* installation: [Common Setup](https://arrizza.com/setup-common.html)

## Summary

A python base class for calling URLs on a web server in parallel.

I use this to double-check if my website's valid pages are accessible (e.g. check-valid-pages and check-sitemap).

I also use it to check for any incoming URLs are correctly handled by web-server's nginx. For example, in the last 15 days it had 33,000 calls, it tested all of those in 23 seconds.

* See `sample/app.py` for some code that you can run using ```zpm doit```. Note this uses the unit test server in `ut/helper/ut_server.py`.
* See `doc/usage-scenarios.md` for common scenarios
* See `doc/api.md` for a list of functions.

It can handle normal HTTP GET URLs and it can also handle, what I've called "raw" URLs e.g. those using "CONNECT", "PRI", "MKCOL", or those with other formats specific to your server.

## Why a Base Class?

In my experience, this kind of code is needed in a variety of scenarios. So a base class gives substantial flexibility in extending the behavior available.

Also, the behavior tends to be a part of a larger utility. A base class allows it to be embedded much easier into that larger code base.
