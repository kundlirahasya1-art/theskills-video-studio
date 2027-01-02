# Photo → talking-head animation (lip-sync + head motion) — plan (29 Dec 2026, Mohit voice call)

Mohit asked: given a person's photo + a voice, animate the lip movement and a little natural head
motion — "kuch to chale, perfection dheere-dheere aayegi" (something should work; perfection will come
slowly), it should run on the M1 Mac, and no heavy effort/set-up.

## This is not a job for `vs.py` (Verma Studio Editor)

Verma Studio Editor only **edits** existing clips/photos with FFmpeg (cut, zoom, caption,
overlay) — it does not **generate** new content. Making a talking head from a photo is a job for
generative AI, so this will be a separate small side tool (its own Python environment, downloading
model weights) — `vs.py`'s "standard library only, no pip install" philosophy will not be touched by
it; it stays completely separate.

## Chosen tool: SadTalker

- GitHub: `OpenTalker/SadTalker`, Apache 2.0 licence, free.
- Input: one photo + one audio file (voice) → output: a talking-head video in which the mouth is in
  sync with the audio, and the head/eyelids/expression move a little naturally (not only the lips).
- It fits better than Wav2Lip because Wav2Lip needs an **existing video** (it only replaces the lips);
  SadTalker **invents the whole performance from a single photo** — which is what is needed here.
- Trade-off to accept (Mohit has already accepted it): the lip-sync is not as sharp as Wav2Lip,
  timing can drift a little with fast speech, and processing is slow. That is fine —
  "dheere dheere behtar karte rahenge" (we will keep improving it gradually).

## Set-up — what actually happened (29 Dec 2026, after a live test on the Mac)

**Important correction:** the Mac device-bridge shell (`device_bash`) is not actually native macOS —
it is a Linux (Ubuntu, arm64) VM attached to the Mac. That means no Apple MPS/Metal
acceleration — everything runs on the CPU, even though the Mac is M-series. So the M1
"Illegal Hardware Error" gotcha mentioned above does not apply here — it matters only when
Mohit runs it himself directly from his Mac's terminal (without the device bridge).

The real working set-up (inside this VM, for the torch cp310 Python):

```bash
git clone https://github.com/OpenTalker/SadTalker.git
cd SadTalker
python3 -m venv venv && source venv/bin/activate
# download.pytorch.org is not on the allow-list from this VM — take the wheels straight from PyPI:
pip install torch==2.2.2 torchvision==0.17.2   # cp310, CPU-only, python 3.10 compatible
pip install wheel setuptools
pip install -r requirements.txt   # (basicsr/gfpgan excluded, see below)
pip install --no-build-isolation basicsr gfpgan   # ESSENTIAL: without this, pip pulls a fresh CUDA torch
                                                    # and fills up the whole local disk
bash scripts/download_models.sh   # or curl the essential checkpoints by hand (below)
python3 inference.py --driven_audio <voice.wav> --source_image <photo.jpg> \
  --result_dir output/ --size 256 --still --preprocess crop --batch_size 1
```

**Essential checkpoints** (safetensors mode, in the `checkpoints/` folder):
`mapping_00109-model.pth.tar`, `mapping_00229-model.pth.tar` (both mapping files are needed — which
one is used depends on the `--preprocess` mode), `SadTalker_V0.0.2_256.safetensors`. In addition,
the first `inference.py` run downloads `gfpgan/weights/alignment_WFLW_4HG.pth` and
`detection_Resnet50_Final.pth` itself (needed for face detection, even if you do not use the enhancer).

**Use `--preprocess crop --batch_size 1`, NOT `--preprocess full`** — this VM has only ~3.9GB of
RAM; `full` mode processes the whole image and gets OOM-killed (before even frame 1).
`crop` (a tight crop around the face) runs stably with less memory.

**Speed (confirmed, CPU-only, on this VM):** ~21-29 seconds/frame (256px, crop mode). At 25fps
that means ~1 second of final video ≈ 10-12 minutes of render time. A 3-second clip ≈ 30+ minutes.
**That is why long clips are not made here (inside a chat session)** — a small proof of concept
(0.2 seconds, 5 frames) completed end to end successfully (`test_output/tiny_test.mp4` — the mouth
movement is clearly visible frame to frame). A long render Mohit can run himself on his Mac, left in
the background (this set-up is already complete; he just has to run inference.py), or it can be
continued in the next session split into several short calls (the process does not persist across
calls, so restarting from scratch is the only way — but the set-up/downloads do not have to be
done again).

## What this version will NOT give (left out on purpose)

- **Hand/gesture movement** does not come with light tools like this yet — that needs full-body motion
  generation (such as AnimateAnyone/MimicMotion), which needs a driving video + a big GPU and is not
  practical on an M1 in "5-10 minutes". For now it stops at face/head/lips;
  hands later, if wanted, by renting a cloud GPU.
- If something sharper/faster is needed later: **LivePortrait** gives better quality and is confirmed
  to run with MPS on an M1 Pro (~1 second/frame), but it needs a "driving video"
  (someone's talking face) which it retargets onto the photo — not audio-only directly, so
  starting with SadTalker is simpler for now.

## Next step

The Mac is not connected to this session right now (the bridge was offline when this was written) —
as soon as it connects, I will run these same steps on the Mac and make a small test video to show.
