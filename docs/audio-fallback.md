# Awaaz plan-B (jab ElevenLabs Aarav ka download block ho)

Asli brand awaaz: ElevenLabs "Aarav R - Natural, Deep Indian Hindi" (`x9wViLHrpGxKBhkUybpR`, model `eleven_v4`).
Cloud se mp3 download kabhi block hota hai (`elevenlabsusercontent.com`). Pehla raasta: Mohit apne Mac par widget se mp3 download kare, `input/voice.mp3` mein rakhe.

Plan-B (free, koi key nahi):
```bash
pip3 install edge-tts            # optional
python3 tools/edge_tts_voice.py input/script.txt --out input/voice.mp3     # hi-IN-MadhurNeural
python3 tools/whisper_srt.py input/voice.mp3 --out output/voice            # optional: asli word timing
python3 vs.py build --scenes input/scenes.json --voice input/voice.mp3 --words output/voice.words.json --out output/reel.mp4
```
- edge-tts Microsoft ki online service hai (unofficial). Band ho sakti hai. Awaaz Aarav jaisi nahi.
- Kisi asli insaan ki awaaz clone nahi karni.
- Awaaz mein bhi wahi honest-marketing rules (free/मुफ़्त, darr, nakli urgency nahi).
