# Template: "Insight Explainer" reel (27 Dec 2026)

Ek Instagram reel format dekha gaya (@aurreonn, "How Top Marketers Spot Winning Global
Ad Trends") jo kaafi achha scroll-stop pattern hai. Yahan sirf uska **structure/style**
likha hai (apne shabdon mein) — script/footage copy nahi, wo har brand/topic ke liye
naya likhna hai. Teeno brands (kundlirahasya, easymeds, theskills) ke liye use ho sakta
hai, jahan bhi "koi topic samjhao" ya "ek chhota gyan/insight reel" chahiye ho.

## Format ka structure (beats)

1. **Sticky hook title** (2 lines, bold, 1 keyword highlighted) — poori video ke
   upar-beech mein pinned rehta hai, jaisa ek chhota banner. Ye bata deta hai video
   kis baare mein hai, scroll karte hue bhi dikhta rahe.
2. **Talking-head open** (person camera ke saamne, podcast setup — mic + laptop)
   — ek line mein seedha core claim/thesis bolta hai. Caption bottom-third mein,
   word-by-word highlight (jo bola ja raha hai wahi keyword alag rang mein).
3. **Cutaway illustration cards** (2-4) — simple flat/line-art vector style (stock
   illustration jaisa, photo-realistic nahi), ek-ek sub-point ko metaphor se
   dikhate hain (jaise: rocket = shuruaat, pen = likhna/decide karna, log meeting
   mein = business conversation, bhaagti crowd = competition/bheed). Caption
   usi style mein continue hoti hai (same accent color).
4. **Talking-head wapas** — agla logical step/transition bolta hai.
5. **"Big idea" authority card** — ek black-and-white silhouette/statue/thinker
   jaisi visual, sabse important ek-liner insight ke saath. Ye video ka
   "gravity moment" hai — baaki sab normal pace mein hai, ye thoda zyada rukta hai.
6. **Talking-head close/wrap** — takeaway ya halka CTA push.
7. **Loop-friendly end** — aakhri frame ka mood/layout pehle hook jaisa rakho,
   taaki autoplay loop seamless lage.

## Visual identity (consistent poore video mein)

- Background: dark/black.
- Ek hi accent color (cyan/blue jaisa) — sirf highlighted keywords aur
  illustration ke key elements par, kahin aur nahi.
- Caption font: bold sans-serif, bottom-third, chhote-chhote phrase-by-phrase
  (poora sentence ek saath nahi, 2-4 words ek frame mein).
- Illustration cutaways **flat/line-art** style — photo-realistic stock nahi
  (alag dikhte hain talking-head se, isliye visual rhythm/pacing lagta hai).
- Talking-head hamesha same setup/angle — consistency se "series/show" wala feel.

## Humara repo isse kaise banayega

`vs.py` abhi illustration generate nahi karta (sirf existing clips/photos edit
karta hai — root `CLAUDE.md` dekho). Is format ke 2 parts hain:

- **Talking-head clips**: Mohit ki apni shoot (phone se bola hua).
- **Illustration cutaways + statue/thinker card**: stock (Pexels/Pixabay, free
  license) ya Canva se flat-style graphic bana ke PNG/short clip banao — AI se
  "generate" nahi (wo kaam Gemini "suresh" skill ka hai, is repo ka nahi).

Banane ka tareeka, `vs.py reel` se (clips = talking-head segments + cutaway
image-clips is order mein, jaisa structure upar hai):

```
python3 vs.py reel --clips th1.mp4 card1.mp4 card2.mp4 th2.mp4 bigidea.mp4 th3.mp4 \
  --captions script.txt --brand <kundlirahasya|easymeds|theskills> \
  --aspect 9:16 --hook "<2-line hook>" --cta site --grade cinema --fade
```

- `script.txt` → `python3 vs.py captions --script script.txt --seconds <duration>`
  se pehle `.srt` bana lo agar auto-timing manually adjust karni ho (phrase-by-phrase
  chhoti lines rakho, poora sentence ek line mein mat likho — caption ka natural
  break usi se aayega).
- Ek static illustration ko "clip" banane ke liye (chhota zoom/pan ke saath):
  `python3 vs.py slideshow --images bigidea.png --sec 3` jaisa ek chhota slideshow
  bana ke `reel` ke clips list mein daal do.
- Har brand ka apna accent color/font `brands/<naam>.json` se aata hai — reel ka
  accent color wahi rakho (is format ka "ek hi accent color" rule apne brand ke
  color ke saath follow hoga, naya cyan mat thoko agar brand ka apna rang kuch
  aur hai).
- Standing rules (logo, animated text, social icons, layout) root `CLAUDE.md`
  se same lagte hain — ye template sirf *content/story structure* add karta hai,
  overlay/branding rules nahi badalta.

## Kab use karo

Jab Mohit kahe "is format mein ek reel banao" ya kisi "insight/gyan/explainer"
topic ka reel maange (jaise: "EasyMeds reminder ka ek fact reel", "KundliRahasya
ka ek astrology myth-busting reel"), to ye 7-beat structure follow karo — topic
aur script naya likho, format/pacing yahi rakho.
