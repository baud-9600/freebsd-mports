--- searx/engines/seznam.py.orig
+++ searx/engines/seznam.py
@@ -26,20 +26,7 @@
 
 
 def request(query, params):
-    response_index = get(base_url, headers=params['headers'], raise_for_httperror=True, timeout=3)
-    dom = response_index.html()
-
-    url_params = {
-        'q': query,
-        'oq': query,
-    }
-    for e in eval_xpath_list(dom, '//input[@type="hidden"]'):
-        name = e.get('name')
-        value = e.get('value')
-        url_params[name] = value
-
-    params['url'] = base_url + '?' + urlencode(url_params)
-    params['cookies'] = response_index.cookies
+    params['url'] = base_url + '?' + urlencode({'q': query, 'oq': query})
     return params
 
 
