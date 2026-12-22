--- searx/engines/seznam.py.orig
+++ searx/engines/seznam.py
@@ -26,7 +26,7 @@
 
 
 def request(query, params):
-    response_index = get(base_url, headers=params['headers'], raise_for_httperror=True, timeout=3)
+    response_index = get(base_url, headers=params['headers'], raise_for_httperror=True, timeout=8)
     dom = response_index.html()
 
     url_params = {
