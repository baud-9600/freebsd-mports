--- searx/network/client.py.orig
+++ searx/network/client.py
@@ -16,7 +16,7 @@
 LOOP: asyncio.AbstractEventLoop = None  # pyright: ignore[reportAssignmentType]
 
 # chrome is used by default
-DEFAULT_IMPERSONATE = "chrome"
+DEFAULT_IMPERSONATE = "chrome152"
 NO_IMPERSONATE = "none"
 
 
