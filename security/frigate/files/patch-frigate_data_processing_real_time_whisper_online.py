--- a/data_processing/real_time/whisper_online.py
+++ b/data_processing/real_time/whisper_online.py
@@ -8,13 +8,13 @@
 from functools import lru_cache
 
-import librosa
 import numpy as np
-import soundfile as sf
 
 logger = logging.getLogger(__name__)
 
 
 @lru_cache(10**6)
 def load_audio(fname):
+    import librosa
+
     a, _ = librosa.load(fname, sr=16000, dtype=np.float32)
     return a
@@ -355,6 +355,8 @@
     def transcribe(self, audio_data, prompt=None, *args, **kwargs):
         # Write the audio data to a buffer
+        import soundfile as sf
+
         buffer = io.BytesIO()
         buffer.name = "temp.wav"
         sf.write(buffer, audio_data, samplerate=16000, format="WAV", subtype="PCM_16")
