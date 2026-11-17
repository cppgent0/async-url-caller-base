# TODO

#### hi

* None

#### med

* convert the triplet into a dict, for readability
* allow both fetch_raw and fetch_get to call different IP addresses based on the info in the base urls:
    * convert the item 2 from a string into a dict
        * for `get` URLs: key is the URL; holds the scheme, ip address and port
        * for `raw` URLs: key is ip address and port; holds a reference to the session for this combo
    * for fetch_raw, get the session object to use from the address and port from item 2
    * for fetch_get, build the full URL from the sheme, ip address and port from item 2

#### lo

* None
