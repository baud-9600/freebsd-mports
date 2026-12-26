--- a/frigate/util/services.py
+++ b/frigate/util/services.py
@@ -1644,8 +1644,14 @@
 def calculate_shm_requirements(config) -> dict:
+    # FreeBSD jails may not provide /dev/shm; fall back to /tmp for capacity.
     try:
         storage_stats = shutil.disk_usage("/dev/shm")
+        shm_dir = "/dev/shm"
     except (FileNotFoundError, OSError):
-        return {}
+        try:
+            storage_stats = shutil.disk_usage("/tmp")
+            shm_dir = "/tmp"
+        except (FileNotFoundError, OSError):
+            return {}
 
     total_mb = round(storage_stats.total / pow(2, 20), 1)
     used_mb = round(storage_stats.used / pow(2, 20), 1)
@@ -1685,7 +1691,7 @@ def calculate_shm_requirements(config) -> dict:
         "total": total_mb,
         "used": used_mb,
         "free": free_mb,
-        "mount_type": get_fs_type("/dev/shm"),
+        "mount_type": get_fs_type(shm_dir),
         "available": round(available_shm, 1),
         "camera_frame_size": cam_total_frame_size,
         "shm_frame_count": shm_frame_count,
