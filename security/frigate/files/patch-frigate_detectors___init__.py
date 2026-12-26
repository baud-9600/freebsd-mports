--- a/frigate/detectors/__init__.py
+++ b/frigate/detectors/__init__.py
@@ -7,7 +7,7 @@
 
 
 def create_detector(detector_config):
-    if detector_config.type == DetectorTypeEnum.cpu:
+    if detector_config.type == "cpu":
         logger.warning(
             "CPU detectors are not recommended and should only be used for testing or for trial purposes."
         )
