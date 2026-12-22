--- a/data_processing/common/audio_transcription/model.py
+++ b/data_processing/common/audio_transcription/model.py
@@ -3,10 +3,8 @@
 import logging
 import os
 
-import sherpa_onnx
-
 from frigate.comms.inter_process import InterProcessRequestor
 from frigate.const import MODEL_CACHE_DIR
 from frigate.data_processing.types import AudioTranscriptionModel
@@ -58,6 +56,8 @@
                 )
                 self.downloader.ensure_model_files()
                 self.downloader.wait_for_download()
 
+            import sherpa_onnx
+
             self.model = sherpa_onnx.OnlineRecognizer.from_transducer(
                 tokens=os.path.join(MODEL_CACHE_DIR, "sherpa-onnx/tokens.txt"),
