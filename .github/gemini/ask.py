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
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                             data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key})
try:
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.load(r)
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts).strip() or "(Gemini ne khaali jawab diya)"
except urllib.error.HTTPError as e:
    msg = e.read().decode(errors="replace")[:600].replace(key, "***")
    text = f"Gemini API error {e.code}: {msg}\n(429 = free quota khatam, thodi der baad dobara; 400 = pack bahut bada, chhote paths do)"
print(text)
