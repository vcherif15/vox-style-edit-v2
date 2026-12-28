#!/usr/bin/env python3
"""Word timings with faster-whisper. All cuts land on spoken words
from this file, never guessed.
Usage: python3 scripts/words.py voice_track.wav words.json
"""
import json, sys, wave
import numpy as np

def main(wav_path, out_path):
    from faster_whisper import WhisperModel
    with wave.open(wav_path) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float32) / 32768
    x = np.interp(np.arange(int(len(x)*16000/sr))*sr/16000,
                  np.arange(len(x)), x).astype(np.float32)
    model = WhisperModel('small.en', device='cpu', compute_type='int8')
    segs, _ = model.transcribe(x, word_timestamps=True, language='en')
    words = [{'w': w.word.strip(), 't': round(w.start, 3), 'e': round(w.end, 3)}
             for s in segs for w in s.words]
    json.dump(words, open(out_path, 'w'), indent=1)
    print(len(words), 'words ->', out_path)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
