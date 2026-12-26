--- a/frigate/record/maintainer.py
+++ b/frigate/record/maintainer.py
@@ -286,9 +286,14 @@
                 .order_by(ReviewSegment.start_time)
             )
 
+            newest_path = newest_cache_segments.get(camera, {}).get("cache_path")
             tasks.extend(
-                [self.validate_and_move_segment(camera, reviews, r) for r in recordings]
+                [
+                    self.validate_and_move_segment(camera, reviews, r)
+                    for r in recordings
+                    if r["cache_path"] != newest_path
+                ]
             )
 
             # publish most recently available recording time and None if disabled
             camera_cfg = self.config.cameras.get(camera)
