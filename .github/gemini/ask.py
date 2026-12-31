#!/usr/bin/env python3
"""Ask Gemini about this repo and print the answer (used by .github/workflows/gemini.yml).
Env: GEMINI_API_KEY, QUESTION, PACK (path to code pack), CONTEXT (optional extra text, e.g. a PR diff).
Only Python standard library. Never prints the key."""
import json, os, sys, urllib.request, urllib.error

key = os.environ.get("GEMINI_API_KEY", "").strip()
if not key:
    print("GEMINI_BRIDGE_KEY secret nahi mila. Repo Settings > Secrets and variables > Actions mein GEMINI_BRIDGE_KEY (free AI Studio key) daalo."); sys.exit(0)
model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
question = os.environ.get("QUESTION", "").strip() or "Is code ko review karo."
code = open(os.environ["PACK"], encoding="utf-8").read() if os.environ.get("PACK") else ""
extra = os.environ.get("CONTEXT", "")
rules = ("You are Gemini, a second-opinion code reviewer for Mohit Verma's projects. Another AI (Claude) also works on "
         "this code. Answer in simple Hinglish (Roman script), short, with file paths and line hints. If you suggest a "
         "change, show the smallest patch. Never invent files that are not in the pack. Say clearly when unsure.")
prompt = f"{rules}\n\nQUESTION:\n{question}\n\n{('EXTRA CONTEXT:' + chr(10) + extra) if extra else ''}\n\nCODE PACK:\n{code}"
body = json.dumps({"contents": [{"role": "user", "parts": [{"text": prompt}]}]}).encode()
def call(m):
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                                 data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=150) as r:
        data = json.load(r)
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip() or "(Gemini ne khaali jawab diya)"

import time
text = None
# busy model (503) or quota (429): wait and retry, then try a lighter model
for i, m in enumerate([model, model, os.environ.get("GEMINI_FALLBACK", "gemini-flash-lite-latest")]):
    try:
        text = call(m) + (f"\n\n_(model: {m})_" if m != model else ""); break
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:600].replace(key, "***")
        text = f"Gemini API error {e.code}: {msg}\n(429 = free quota khatam, 503 = Gemini busy: thodi der baad dobara; 400 = pack bahut bada, chhote paths do)"
        if e.code not in (429, 500, 503): break
    except Exception as e:
        text = f"Gemini se jawab nahi aaya: {type(e).__name__}"
    time.sleep(20 * (i + 1))
print(text)
