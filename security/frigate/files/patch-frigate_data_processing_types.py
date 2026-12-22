--- a/data_processing/types.py
+++ b/data_processing/types.py
@@ -3,12 +3,18 @@
 from __future__ import annotations
 
 from enum import Enum
 from multiprocessing.managers import DictProxy, SyncManager, ValueProxy
-from typing import Any
-
-import sherpa_onnx
-
-from frigate.data_processing.real_time.whisper_online import FasterWhisperASR
+from typing import TYPE_CHECKING, Any, Union
+
+if TYPE_CHECKING:
+    # sherpa-onnx and the audio transcription stack (librosa, soundfile)
+    # are not packaged for FreeBSD; keep the imports lazy so frigate
+    # starts without them
+    import sherpa_onnx
+
+    from frigate.data_processing.real_time.whisper_online import (
+        FasterWhisperASR,
+    )
 
 
 class DataProcessorMetrics:
@@ -66,4 +72,4 @@
     tracked_object = "tracked_object"
 
 
-AudioTranscriptionModel = FasterWhisperASR | sherpa_onnx.OnlineRecognizer | None
+AudioTranscriptionModel = Union["FasterWhisperASR", "sherpa_onnx.OnlineRecognizer", None]
