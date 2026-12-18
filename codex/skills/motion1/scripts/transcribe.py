import json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None
from faster_whisper import WhisperModel
src, out, size = sys.argv[1], sys.argv[2], sys.argv[3]
m = WhisperModel(size, device="cpu", compute_type="int8", cpu_threads=4)
import subprocess, numpy as np
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout
audio=np.frombuffer(raw,np.float32).copy()
segs, info = m.transcribe(audio, language="ko", word_timestamps=True, vad_filter=True, beam_size=5)
words = []
for s in segs:
    for w in s.words:
        words.append({"w": w.word, "s": round(w.start, 3), "e": round(w.end, 3)})
    print(f"{s.end:.1f}", flush=True)
json.dump(words, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", len(words))
