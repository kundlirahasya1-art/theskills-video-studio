"""vs_web: 'Mera Video Banao' — local web page (sirf Python standard library). `python3 vs.py web` phir browser mein
http://127.0.0.1:8765 kholo. Clips/awaaz drag-drop, template chuno, 'Banao' dabao; peeche `vs.py build` chalta hai."""
import json, mimetypes, os, re, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

HERE = Path(__file__).resolve().parent
UP = HERE / "input" / "web"
OUT = HERE / "output"
JOBS = {}


def safe(name):
    name = os.path.basename(unquote(name))
    name = re.sub(r"[^\w.\- ]", "_", name, flags=re.U).strip() or "file"
    return name


PAGE = r"""<!doctype html><html lang="hi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mera Video Banao</title>
<style>
body{font-family:system-ui,Arial;background:#1a0b3b;color:#fff;margin:0;padding:16px;max-width:880px;margin:auto}
h1{color:#ffd54a;margin:0 0 4px}small{color:#cbb8f0}
.card{background:#2b1055;border-radius:12px;padding:12px;margin:12px 0}
label{display:block;margin:8px 0 2px;color:#ffe9a8;font-size:14px}
input,select,textarea,button{font:inherit;border-radius:8px;border:1px solid #6b4bb0;background:#1a0b3b;color:#fff;padding:8px;box-sizing:border-box}
textarea{width:100%;min-height:48px}input[type=text],input[type=number],select{width:100%}
button{background:#ffd54a;color:#1a0b3b;border:0;font-weight:700;cursor:pointer;padding:10px 16px}
button.s{background:#4a2f8a;color:#fff;font-weight:400}
.sc{border:1px solid #6b4bb0;border-radius:10px;padding:8px;margin:8px 0}.row{display:flex;gap:8px;flex-wrap:wrap}.row>*{flex:1;min-width:140px}
pre{white-space:pre-wrap;background:#120728;padding:8px;border-radius:8px;max-height:220px;overflow:auto;font-size:12px}
video{width:100%;max-height:70vh;background:#000;border-radius:10px}.ok{color:#7dffa1}.bad{color:#ff8a8a}
</style>
<h1>Mera Video Banao</h1><small>Clips + awaaz daalo, "Banao" dabao. Sab kuch aapke computer par; paisa kharch nahi.</small>
<div class="card"><div class="row">
<div><label>Template</label><select id="tpl"><option value="">(khaali)</option></select></div>
<div><label>Brand</label><select id="brand"></select></div>
<div><label>Platform (end card)</label><select id="plat"><option value="youtube">YouTube (subscribe + follow + bell)</option><option value="instagram">Instagram (follow)</option><option value="none">Koi nahi</option></select></div>
<div><label>Size</label><select id="asp"><option value="9:16">9:16 (Reel/Shorts)</option><option value="16:9">16:9 (YouTube)</option><option value="1:1">1:1</option></select></div>
</div>
<div class="row"><div><label>Awaaz (voice mp3/wav/m4a)</label><input type="file" id="voice" accept="audio/*"><small id="vs"></small></div>
<div><label>Music (optional)</label><input type="file" id="music" accept="audio/*"><small id="ms"></small></div>
<div><label>Transition</label><select id="tr"><option>fade</option><option>dissolve</option><option>slideleft</option><option>wipeleft</option><option>circleopen</option><option>zoomin</option></select></div></div></div>
<div class="card"><b>Scenes</b> <button class="s" id="addsc">+ Scene</button> <label style="display:inline">saari clips ek saath (naam ke order mein):</label> <input type="file" id="bulk" multiple accept="video/*"><small id="bs"></small><div id="scs"></div></div>
<div class="card"><button id="go">Banao</button> <small id="st"></small><pre id="log" hidden></pre><div id="res"></div></div>
<script>
const $=id=>document.getElementById(id);let scenes=[];
async function up(file){const r=await fetch('/upload?name='+encodeURIComponent(file.name),{method:'PUT',body:file});const j=await r.json();return j.name}
function render(){const box=$('scs');box.innerHTML='';scenes.forEach((s,i)=>{const d=document.createElement('div');d.className='sc';d.innerHTML=`<b>#${i+1}</b> <button class="s" data-x="${i}">hatao</button>
<div class="row"><div><label>Clip ${s.clip?'<span class=ok>✓ '+s.clip+'</span>':'(nahi — rang wala background)'}</label><input type="file" accept="video/*" data-c="${i}"></div><div><label>Time (sec, khaali = clip jitna)</label><input type="number" step="0.5" value="${s.sec||''}" data-s="${i}"></div></div>
<label>Screen par animated text</label><input type="text" value="${(s.text||'').replace(/"/g,'&quot;')}" data-t="${i}">
<label>Bolne wala text (captions: shabd ek-ek chamakte hain)</label><textarea data-y="${i}">${s.say||''}</textarea>`;box.appendChild(d)});
box.querySelectorAll('[data-x]').forEach(b=>b.onclick=()=>{scenes.splice(+b.dataset.x,1);render()});
box.querySelectorAll('[data-c]').forEach(f=>f.onchange=async()=>{if(f.files[0]){scenes[+f.dataset.c].clip=await up(f.files[0]);render()}});
box.querySelectorAll('[data-s]').forEach(f=>f.oninput=()=>scenes[+f.dataset.s].sec=f.value?+f.value:'');
box.querySelectorAll('[data-t]').forEach(f=>f.oninput=()=>scenes[+f.dataset.t].text=f.value);
box.querySelectorAll('[data-y]').forEach(f=>f.oninput=()=>scenes[+f.dataset.y].say=f.value)}
$('addsc').onclick=()=>{scenes.push({clip:'',text:'',say:''});render()};
$('bulk').onchange=async e=>{const fs=[...e.target.files].sort((a,b)=>a.name.localeCompare(b.name,undefined,{numeric:true}));$('bs').textContent='upload ho raha...';
for(let i=0;i<fs.length;i++){if(!scenes[i])scenes.push({clip:'',text:'',say:''});scenes[i].clip=await up(fs[i]);$('bs').textContent=(i+1)+'/'+fs.length}render()};
let voice='',music='';
$('voice').onchange=async e=>{voice=await up(e.target.files[0]);$('vs').textContent='✓ '+voice};
$('music').onchange=async e=>{music=await up(e.target.files[0]);$('ms').textContent='✓ '+music};
fetch('/meta').then(r=>r.json()).then(m=>{m.brands.forEach(b=>$('brand').add(new Option(b,b)));m.templates.forEach(t=>$('tpl').add(new Option(t.title,t.file)))});
$('tpl').onchange=async()=>{if(!$('tpl').value)return;const t=await (await fetch('/template?f='+encodeURIComponent($('tpl').value))).json();scenes=t.scenes.map(s=>({clip:s.clip||'',text:s.text||'',say:s.say||'',sec:s.sec||''}));if(t.platform)$('plat').value=t.platform;if(t.aspect)$('asp').value=t.aspect;render()};
$('go').onclick=async()=>{$('st').textContent='shuru...';$('log').hidden=false;$('res').innerHTML='';
const body={scenes,brand:$('brand').value,platform:$('plat').value,aspect:$('asp').value,voice,music,transition:$('tr').value};
const r=await fetch('/build',{method:'POST',body:JSON.stringify(body)});const j=await r.json();if(j.error){$('st').innerHTML='<span class=bad>'+j.error+'</span>';return}
const poll=async()=>{const s=await (await fetch('/status?id='+j.id)).json();$('log').textContent=s.log;
if(s.state=='running'){$('st').textContent='ban raha hai...';setTimeout(poll,1500)}
else if(s.state=='done'){$('st').innerHTML='<span class=ok>ho gaya ✓</span>';$('res').innerHTML=`<video controls src="/output/${s.file}"></video><p><a style="color:#ffd54a" href="/output/${s.file}" download>Download</a> · frame check: ${s.frames.map(f=>`<a style="color:#ffd54a" target=_blank href="/output/${f}">${f.split('/').pop()}</a>`).join(' ')}</p>`}
else{$('st').innerHTML='<span class=bad>galti — neeche log dekho</span>'}};poll()};
render();
</script></html>"""


def run_job(jid, cmd, outfile):
    j = JOBS[jid]
    p = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        j["log"] += line
    p.wait()
    if p.returncode == 0 and outfile.exists():
        d = outfile.with_suffix("")
        chk = Path(str(d) + "_check")
        j["frames"] = sorted(f"{chk.name}/{x.name}" for x in chk.glob("*.png")) if chk.exists() else []
        j["file"] = outfile.name
        j["state"] = "done"
    else:
        j["state"] = "error"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/":
            return self.send(200, PAGE, "text/html; charset=utf-8")
        if u.path == "/meta":
            brands = sorted(p.stem for p in (HERE / "brands").glob("*.json"))
            tpls = []
            for p in sorted((HERE / "templates").glob("*.json")):
                try:
                    tpls.append({"file": p.name, "title": json.loads(p.read_text(encoding="utf-8")).get("title", p.stem)})
                except Exception:
                    pass
            return self.send(200, {"brands": brands, "templates": tpls})
        if u.path == "/template":
            p = HERE / "templates" / safe(q.get("f", [""])[0])
            return self.send(200, p.read_text(encoding="utf-8")) if p.exists() else self.send(404, {"error": "nahi mila"})
        if u.path == "/status":
            j = JOBS.get(q.get("id", [""])[0])
            if not j:
                return self.send(404, {"error": "job nahi mila"})
            return self.send(200, {"state": j["state"], "log": j["log"][-3000:], "file": j.get("file"), "frames": j.get("frames", [])})
        if u.path.startswith("/output/"):
            rel = Path(unquote(u.path[len("/output/"):]))
            p = (OUT / rel).resolve()
            if OUT.resolve() not in p.parents or not p.is_file():
                return self.send(404, {"error": "nahi mila"})
            data = p.read_bytes(); size = len(data)
            ct = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            rng = self.headers.get("Range")
            if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
                a = int(m.group(1) or 0); b = int(m.group(2)) if m.group(2) else size - 1
                self.send_response(206); self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
                chunk = data[a:b + 1]
            else:
                self.send_response(200); chunk = data
            self.send_header("Content-Type", ct); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(len(chunk)))
            self.end_headers(); return self.wfile.write(chunk)
        self.send(404, {"error": "nahi mila"})

    def do_PUT(self):
        u = urlparse(self.path)
        if u.path != "/upload":
            return self.send(404, {"error": "nahi"})
        name = safe(parse_qs(u.query).get("name", ["file"])[0]); UP.mkdir(parents=True, exist_ok=True)
        n = int(self.headers.get("Content-Length", 0)); left = n
        with open(UP / name, "wb") as f:
            while left > 0:
                buf = self.rfile.read(min(1 << 20, left))
                if not buf:
                    break
                f.write(buf); left -= len(buf)
        self.send(200, {"name": name})

    def do_POST(self):
        if urlparse(self.path).path != "/build":
            return self.send(404, {"error": "nahi"})
        d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        sc = d.get("scenes") or []
        if not sc:
            return self.send(200, {"error": "Kam se kam ek scene chahiye."})
        jid = str(int(time.time() * 1000))
        sj = UP / f"job_{jid}.json"; UP.mkdir(parents=True, exist_ok=True)
        clean = [{k: v for k, v in {"clip": safe(s["clip"]) if s.get("clip") else "", "text": s.get("text", ""),
                                    "say": s.get("say", ""), "sec": s.get("sec") or None}.items() if v not in ("", None)} for s in sc]
        sj.write_text(json.dumps({"scenes": clean}, ensure_ascii=False), encoding="utf-8")
        out = OUT / f"web_{jid}.mp4"
        cmd = [sys.executable, str(HERE / "vs.py"), "build", "--scenes", str(sj), "--brand", safe(d.get("brand", "kundlirahasya")),
               "--platform", d.get("platform", "youtube"), "--aspect", d.get("aspect", "9:16"),
               "--transition", re.sub(r"[^a-z]", "", d.get("transition", "fade")) or "fade", "--out", str(out)]
        if d.get("voice"):
            cmd += ["--voice", str(UP / safe(d["voice"]))]
        if d.get("music"):
            cmd += ["--music", str(UP / safe(d["music"]))]
        JOBS[jid] = {"state": "running", "log": ""}
        threading.Thread(target=run_job, args=(jid, cmd, out), daemon=True).start()
        self.send(200, {"id": jid})


def serve(port=8765):
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    print(f"Mera Video Banao chal raha hai: http://127.0.0.1:{port}   (band karne ke liye Ctrl+C)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def add_parser(sp):
    s = sp.add_parser("web", help="'Mera Video Banao' web page (localhost)")
    s.add_argument("--port", type=int, default=8765)
    s.set_defaults(f=lambda a: serve(a.port))
