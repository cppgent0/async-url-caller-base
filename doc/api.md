## API documentation

**_Under Construction_**

TODO top level

## AsyncUrlCallerBase

#### Common functions

* `run_all_tests(urls, cb_get=None, cb_raw=None, need_content=False, allow_redirects=True, is_https=True)` - xx

* `cb_get(url, info, response, content=None)` - xx

* `cb_raw(url, info, response, content=None)` - xx

* `version` - (property) current version

* `thread_multiplier` - (property) sets the thread multiplier; default: 3

```python
caller = AsyncUrlCallerBase()
caller.thread_multiplier = 2
# if the PC has 12 CPUs, then there will be 24 threads used
```

TODO

* `set_raw_parms(ip_address, port)` - xx

* `set_timeouts(max_loops=None, max_timeout=None, timeouts=None, delay=None)` - xx

#### Callbacks - handle exceptions

* `set_excp_general_cb(cb_func)` - xx

* `set_excp_timeout_error_cb(cb_func)` - xx

* `set_excp_client_error_cb(cb_func)` - xx
* `set_excp_reset_error_cb(cb_func)` - xx
* `set_unknown_status_code_cb(cb_func)` - xx

#### Overridable

* `is_excluded_get(url)` - xx

* `is_excluded_raw(url)` - xx

---

* `fn_name` - (property) desc

```bash
sample usage
```
