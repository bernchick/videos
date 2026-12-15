import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("/home/claude/voices/kokoro-v1.0.onnx", "/home/claude/voices/voices-v1.0.bin")
voice, speed, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
text = sys.stdin.read().strip()
s, sr = k.create(text, voice=voice, speed=speed, lang="pt-br")
sf.write(out, s, sr)
