# Photo → talking-head animation (lip-sync + head motion) — plan (29 Dec 2026, Mohit voice call)

Mohit ne maanga: ek insaan ki photo + awaaz do, to uska lip movement aur thoda natural head-motion
animate ho jaye — "kuch to chale, perfection dheere-dheere aayegi", M1 Mac pe chalna chahiye, zyada
koshish/setup mat karo.

## Ye `vs.py` (Verma Studio Editor) ka kaam nahi hai

Verma Studio Editor sirf FFmpeg se existing clips/photos ko **edit** karta hai (cut, zoom, caption,
overlay) — naya content **generate** nahi karta. Photo se talking-head banana generative AI ka kaam
hai, isiliye ye ek alag, chhota side-tool hoga (apna Python environment, model-weights download
karega) — `vs.py` ki "sirf standard library, koi pip install nahi" wali philosophy isse touch nahi
hogi, ye bilkul separate rahega.

## Chosen tool: SadTalker

- GitHub: `OpenTalker/SadTalker`, Apache 2.0 license, free.
- Input: ek photo + ek audio file (awaaz) → output: talking-head video jisme mouth audio ke saath
  sync hota hai, aur sir/palkein/expression thoda naturally hilte hain (sirf lips nahi).
- Ye Wav2Lip se isliye behtar fit hai: Wav2Lip ko **existing video** chahiye hota hai (sirf lips
  replace karta hai); SadTalker seedha **ek photo se poora performance invent** karta hai — wahi
  chahiye yahan.
- Trade-off jo maan ke chalna hai (Mohit ne already accept kiya hai): lip-sync Wav2Lip jitna sharp
  nahi hota, tez bolne pe thoda timing drift ho sakta hai, aur processing dheemi hai. Theek hai —
  "dheere dheere behtar karte rahenge."

## Setup — jo asli hua (29 Dec 2026, Mac par live test ke baad)

**Important correction:** Mac ke device-bridge wala shell (`device_bash`) asal mein native macOS nahi
hai — ye ek Linux (Ubuntu, arm64) VM hai jo Mac se juda hua hai. Matlab koi Apple MPS/Metal
acceleration nahi milta — sab CPU par chalta hai, chahe Mac M-series hi kyun na ho. Isliye upar
likha "Illegal Hardware Error" wala M1 gotcha yahan apply nahi hota — wo tab relevant hoga jab
Mohit khud apne Mac ke terminal se (device-bridge ke bina) seedha chalaye.

Asli working setup (is VM ke andar, torch cp310 Python ke liye):

```bash
git clone https://github.com/OpenTalker/SadTalker.git
cd SadTalker
python3 -m venv venv && source venv/bin/activate
# download.pytorch.org allow-list me nahi hai is VM se — seedha PyPI se wheels lo:
pip install torch==2.2.2 torchvision==0.17.2   # cp310, CPU-only, python 3.10 compatible
pip install wheel setuptools
pip install -r requirements.txt   # (basicsr/gfpgan excluded, neeche dekho)
pip install --no-build-isolation basicsr gfpgan   # ZAROORI: bina isske pip fresh CUDA torch khinch
                                                    # ke poora local disk bhar deta hai
bash scripts/download_models.sh   # ya zaroori checkpoints manually curl karo (neeche)
python3 inference.py --driven_audio <voice.wav> --source_image <photo.jpg> \
  --result_dir output/ --size 256 --still --preprocess crop --batch_size 1
```

**Zaroori checkpoints** (safetensors mode, `checkpoints/` folder mein):
`mapping_00109-model.pth.tar`, `mapping_00229-model.pth.tar` (dono mapping files chahiye — kaunsa
kab chahiye `--preprocess` mode par depend karta hai), `SadTalker_V0.0.2_256.safetensors`. Plus
pehla `inference.py` run khud `gfpgan/weights/alignment_WFLW_4HG.pth` aur
`detection_Resnet50_Final.pth` download kar lega (face detection ke liye zaroori, enhancer na bhi
use karo tab bhi).

**`--preprocess crop --batch_size 1` use karo, `--preprocess full` NAHI** — is VM mein sirf ~3.9GB
RAM hai; `full` mode poori image process karta hai aur OOM-kill ho jaata hai (frame 1 se pehle hi).
`crop` (face ke paas tight crop) stable chalta hai, kam memory.

**Speed (confirmed, CPU-only, is VM par):** ~21-29 second/frame (256px, crop mode). 25fps video
ke hisaab se matlab ~1 second final video ≈ 10-12 minute render time. 3-second clip ≈ 30+ minute.
**Isiliye lambi clips yahan (chat session ke andar) nahi bantin** — ek chhota proof-of-concept
(0.2 second, 5 frames) end-to-end successfully complete hua (`test_output/tiny_test.mp4` — mouth
movement clearly dikh raha hai frame-to-frame). Lamba render Mohit khud apne Mac par background
mein chhod kar chala sakte hain (ye setup already poora hai, bas inference.py chalana hai), ya
agle session mein multiple chhote calls mein tod ke continue kiya ja sakta hai (process cross-call
persist nahi karta, isliye restart-from-scratch hi tareeka hai — bas setup/downloads dobara nahi
karne padenge).

## Kya is version mein NAHI milega (hone deke rakha hai)

- **Hand/gesture movement** abhi iss tarah ke light tools mein nahi aata — wo full-body motion
  generate karta hai (jaise AnimateAnyone/MimicMotion), jisko ek driving-video + bada GPU chahiye,
  M1 par practical nahi hai "5-10 minute" ke hisaab se. Abhi sirf face/head/lips tak rakha hai;
  hands baad mein, agar chaho to cloud GPU kiraye pe lekar try karenge.
- Agar baad mein aur sharp/fast chahiye ho: **LivePortrait** behtar quality deta hai aur M1 Pro par
  confirm hua hai ki MPS se chal jaata hai (~1 second/frame), par usko ek "driving video" chahiye
  (kisi ka bolte hue chehra) jisko photo par retarget karta hai — seedha audio-only nahi, isliye
  abhi SadTalker se shuru karna simpler hai.

## Next step

Mac is session se connect nahi hai abhi (bridge offline tha jab ye likha gaya) — connect hote hi
yahi steps Mac par chalaunga aur ek chhoti test video bana ke dikhaunga.
