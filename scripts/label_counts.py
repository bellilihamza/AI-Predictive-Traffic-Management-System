"""Label held-out counting windows in the browser, blind to the pipeline (docs/vision.md §6.8).

Usage:
    # label: open http://127.0.0.1:8765 afterwards (the page only runs on this machine)
    python scripts/label_counts.py serve --camera aicity21_cam_5 \
        --windows configs/heldout/aicity21_cam_5_windows.yaml --annotator A --out <outside-repo>/cam_5_heldout_A.csv
    # agreement between two annotators on the double-annotated windows
    python scripts/label_counts.py agreement <labels_A.csv> <labels_B.csv>

One row per four-wheel vehicle or truck at the frame it FULLY EXITS the ROI (the challenge's
event): pick the frame, click the vehicle, choose its movement (official screenshot arrows) and
class (car, or truck: buses count as trucks), set flags if unsure, add. Two-wheelers are logged
separately and never counted. Frames outside the window are shown for context only; nothing can
be added there. Labels are saved after every change, outside the repository. The tool never
reads pipeline output.
"""

from __future__ import annotations

import argparse
import json
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import load_config  # noqa: E402
from src.errors import ConfigurationError  # noqa: E402
from src.vision.aicity import load_roi  # noqa: E402
from src.vision.camera import load_camera  # noqa: E402
from src.vision.heldout import FLAGS, agreement, load_windows, read_labels  # noqa: E402
from src.vision.labelling import FrameStore, LabelSession, check_output_path  # noqa: E402

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Counting labeller</title>
<style>
 body{font:14px system-ui,sans-serif;margin:0;background:#f4f4f2;color:#1d1d1b}
 header{padding:8px 12px;background:#1d1d1b;color:#fff;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
 main{display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:12px;padding:12px}
 #view{position:relative;background:#000}
 canvas{width:100%;height:auto;display:block;cursor:crosshair}
 .bar{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:8px 0}
 button{font:inherit;padding:4px 9px;border:1px solid #888;background:#fff;border-radius:4px;cursor:pointer}
 button.on{background:#1d4ed8;color:#fff;border-color:#1d4ed8}
 #status{font-weight:600} .out{color:#b91c1c} .in{color:#15803d}
 table{border-collapse:collapse;width:100%;font-size:13px} td,th{padding:2px 4px;border-bottom:1px solid #ddd;text-align:left}
 aside{background:#fff;padding:10px;border-radius:6px;max-height:calc(100vh - 80px);overflow:auto}
 .grid{display:grid;grid-template-columns:repeat(6,1fr);gap:4px} #msg{min-height:1.4em;color:#b91c1c}
 #ref{max-width:100%;display:none;margin-top:8px}
 @media (max-width:900px){main{grid-template-columns:1fr}aside{max-height:none}}
</style></head><body>
<header><strong>Counting labeller</strong>
 <label>Window <select id="win"></select></label><button id="load">Load</button>
 <span id="who"></span><span id="status"></span></header>
<main><section>
 <div id="view"><canvas id="cv" width="1280" height="960"></canvas></div>
 <div class="bar">
  <button data-step="-50">−5 s</button><button data-step="-10">−10</button><button data-step="-1">−1</button>
  <button id="play">▶ play</button><button data-step="1">+1</button><button data-step="10">+10</button><button data-step="50">+5 s</button>
  <input id="slider" type="range" min="0" max="0" value="0" style="flex:1;min-width:200px">
 </div>
 <div class="bar"><span id="where"></span></div>
 <div class="bar"><label><input type="checkbox" id="roi" checked> ROI</label>
  <label><input type="checkbox" id="refbox"> reference screenshot</label>
  <span>Keys: ←/→ 1 frame, Shift 10, Space play, Enter add, c car, t truck, o / k / m flags</span></div>
 <img id="ref" src="/api/reference" alt="official screenshot with ROI and movements">
</section>
<aside>
 <div><b>1.</b> Go to the frame the vehicle has <u>fully left</u> the ROI. <b>2.</b> Click it. <b>3.</b> Movement, class, flags. <b>4.</b> Add.</div>
 <h4>Movement</h4><div class="grid" id="moves"></div>
 <h4>Class</h4><div class="bar"><button id="c1" class="on">car (c)</button><button id="c2">truck / bus (t)</button></div>
 <h4>Flags</h4><div class="bar" id="flags"></div>
 <div class="bar"><button id="add"><b>Add (Enter)</b></button><button id="tw">log two-wheeler (not counted)</button></div>
 <div id="msg"></div>
 <h4 id="count">Labels</h4>
 <table><thead><tr><th>uid</th><th>frame</th><th>mov</th><th>cls</th><th>flags</th><th></th></tr></thead><tbody id="rows"></tbody></table>
</aside></main>
<script>
const S={state:null,win:null,frame:0,first:0,last:0,click:null,move:null,cls:1,flags:new Set(),playing:null,img:new Image()};
const FLAGS=__FLAGS__, KEYS={o:"occluded",k:"class_uncertain",m:"movement_uncertain"};
const $=id=>document.getElementById(id), cv=$("cv"), ctx=cv.getContext("2d");
async function api(path,body){const r=await fetch(path,body?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:{});
 const j=await r.json(); if(!r.ok) throw new Error(j.error||r.statusText); return j;}
function msg(t){$("msg").textContent=t||""}
async function refresh(){S.state=await api("/api/state"); const st=S.state;
 $("who").textContent=`annotator ${st.annotator} · ${st.out}`;
 if(!$("win").options.length) for(const w of st.windows){const o=document.createElement("option");o.value=w.id;o.textContent=`${w.id} [${w.start}, ${w.end})`;$("win").appendChild(o)}
 const l=st.loaded; if(l){ $("status").textContent=l.done?(l.error?"error: "+l.error:`${l.window} loaded`):`loading ${l.window}… ${Math.round(l.progress*100)} %`;
  if(l.done&&!l.error&&S.win!==l.window){S.win=l.window;S.first=l.first;S.last=l.last;S.frame=l.start;$("slider").min=l.first;$("slider").max=l.last-1;show(S.frame)}
  if(!l.done) setTimeout(refresh,700);}
 rows();}
function win(){return S.state.windows.find(w=>w.id===S.win)}
function rows(){ if(!S.win) return; const list=S.state.labels[S.win]||[]; $("count").textContent=`Labels in ${S.win}: ${list.filter(r=>r.class_id>0).length} counted, ${list.filter(r=>r.class_id===0).length} two-wheelers`;
 $("rows").innerHTML=list.map(r=>`<tr><td>${r.uid}</td><td><a href="#" data-go="${r.frame}">${r.frame}</a></td><td>${r.movement||"–"}</td><td>${["2w","car","truck"][r.class_id]}</td><td>${r.flags.join(" ")}</td><td><button data-del="${r.uid}">✕</button></td></tr>`).join("");}
function show(f){ f=Math.max(S.first,Math.min(S.last-1,f)); S.frame=f; $("slider").value=f; const w=win(), inside=f>=w.start&&f<w.end;
 $("where").innerHTML=`frame <b>${f}</b> · t = ${(f/S.state.fps).toFixed(1)} s · `+(inside?`<span class="in">inside ${w.id} (countable)</span>`:`<span class="out">outside ${w.id}: context only</span>`);
 S.img.onload=draw; S.img.src=`/api/frame/${f}`;}
function draw(){ ctx.drawImage(S.img,0,0,cv.width,cv.height); const st=S.state;
 if($("roi").checked&&st.roi.length){ctx.strokeStyle="#22d3ee";ctx.lineWidth=3;ctx.beginPath();st.roi.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.stroke()}
 for(const r of (st.labels[S.win]||[])) if(Math.abs(r.frame-S.frame)<=15&&r.x!=null){ctx.fillStyle="rgba(250,204,21,.85)";ctx.beginPath();ctx.arc(r.x,r.y,9,0,7);ctx.fill();ctx.fillStyle="#000";ctx.font="bold 14px sans-serif";ctx.fillText(r.movement||"2w",r.x+11,r.y-8)}
 if(S.click){ctx.strokeStyle="#f43f5e";ctx.lineWidth=3;ctx.beginPath();ctx.arc(S.click[0],S.click[1],14,0,7);ctx.stroke()}}
cv.addEventListener("click",e=>{const b=cv.getBoundingClientRect();S.click=[(e.clientX-b.left)*cv.width/b.width,(e.clientY-b.top)*cv.height/b.height];draw()});
for(let m=1;m<=12;m++){const b=document.createElement("button");b.textContent=m;b.onclick=()=>{S.move=m;document.querySelectorAll("#moves button").forEach(x=>x.classList.toggle("on",+x.textContent===m))};$("moves").appendChild(b)}
for(const f of FLAGS){const b=document.createElement("button");b.textContent=f.replace("_"," ");b.dataset.flag=f;b.onclick=()=>toggle(f);$("flags").appendChild(b)}
function toggle(f){S.flags.has(f)?S.flags.delete(f):S.flags.add(f);document.querySelectorAll("#flags button").forEach(x=>x.classList.toggle("on",S.flags.has(x.dataset.flag)))}
function cls(c){S.cls=c;$("c1").classList.toggle("on",c===1);$("c2").classList.toggle("on",c===2)}
$("c1").onclick=()=>cls(1);$("c2").onclick=()=>cls(2);
async function add(classId){ try{ if(!S.win) throw new Error("load a window first");
  await api("/api/add",{window:S.win,frame:S.frame,movement:classId===0?0:(S.move||0),class_id:classId,flags:[...S.flags],x:S.click&&S.click[0],y:S.click&&S.click[1]});
  S.click=null;S.move=null;S.flags.clear();cls(1);document.querySelectorAll("#moves button,#flags button").forEach(x=>x.classList.remove("on"));msg("");await refresh();draw()}catch(e){msg(e.message)}}
$("add").onclick=()=>add(S.cls);$("tw").onclick=()=>add(0);
$("rows").addEventListener("click",async e=>{const go=e.target.dataset.go,del=e.target.dataset.del; if(go){e.preventDefault();show(+go)}
 if(del&&confirm("Delete "+del+"?")){await api("/api/delete",{uid:del});await refresh();draw()}});
document.querySelectorAll("[data-step]").forEach(b=>b.onclick=()=>show(S.frame+ +b.dataset.step));
$("slider").oninput=e=>show(+e.target.value);
$("play").onclick=()=>{if(S.playing){clearInterval(S.playing);S.playing=null;$("play").textContent="▶ play"}else{S.playing=setInterval(()=>{if(S.frame>=S.last-1)$("play").click();else show(S.frame+1)},1000/S.state.fps);$("play").textContent="❚❚ pause"}};
$("load").onclick=async()=>{try{S.win=null;await api("/api/window",{window:$("win").value});refresh()}catch(e){msg(e.message)}};
$("roi").onchange=draw;$("refbox").onchange=()=>$("ref").style.display=$("refbox").checked?"block":"none";
document.addEventListener("keydown",e=>{ if(e.target.tagName==="INPUT"&&e.target.type!=="checkbox"&&e.target.type!=="range") return;
 const step=e.shiftKey?10:1; if(e.key==="ArrowRight"){show(S.frame+step);e.preventDefault()} else if(e.key==="ArrowLeft"){show(S.frame-step);e.preventDefault()}
 else if(e.key===" "){$("play").click();e.preventDefault()} else if(e.key==="Enter"){add(S.cls);e.preventDefault()}
 else if(e.key==="c")cls(1); else if(e.key==="t")cls(2); else if(KEYS[e.key])toggle(KEYS[e.key]);});
refresh();
</script></body></html>
"""


class Labeller:
    """State shared by the request handlers."""

    def __init__(self, camera_name: str, windows_path: Path, annotator: str, out: Path, context: int) -> None:
        cfg = load_config()
        self.camera = load_camera(camera_name, cfg.vision)
        if not self.camera.aicity or self.camera.aicity.video_id is None:
            raise ConfigurationError(f"camera {self.camera.name} has no AI City video id")
        self.windowset = load_windows(windows_path)
        self.out = check_output_path(out)
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self.session = LabelSession(self.out, annotator, self.camera.aicity.video_id, list(self.windowset.windows))
        roi = self.camera.aicity.roi
        self.roi = load_roi(roi) if roi else []
        shot = roi.parent.parent / "screen_shot_with_roi_and_movement" / f"{roi.stem}.jpg" if roi else None
        self.reference = shot if shot and shot.is_file() else None
        self.context = context
        self.store: FrameStore | None = None
        self.window_id: str | None = None

    def load(self, window_id: str) -> None:
        w = self.session.windows.get(window_id)
        if w is None:
            raise ConfigurationError(f"unknown window {window_id!r}")
        first, last = max(0, w.start - self.context), min(self.windowset.frames, w.end + self.context)
        self.window_id, self.store = window_id, FrameStore(self.camera.video, first, last).start()

    def state(self) -> dict:
        s = self.store
        loaded = None
        if s is not None:
            w = self.session.windows[self.window_id]
            loaded = {"window": self.window_id, "first": s.first, "last": s.last, "start": w.start,
                      "progress": s.progress, "done": s.done.is_set(), "error": s.error}
        return {"annotator": self.session.annotator, "out": str(self.out), "fps": self.windowset.fps,
                "windows": [{"id": w.id, "start": w.start, "end": w.end} for w in self.windowset.windows],
                "roi": self.roi, "loaded": loaded,
                "labels": {w.id: self.session.as_dicts(w.id) for w in self.windowset.windows}}


def make_handler(app: Labeller):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:   # quiet
            pass

        def _send(self, status: int, body: bytes, kind: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, data: object, status: int = 200) -> None:
            self._send(status, json.dumps(data).encode(), "application/json")

        def do_GET(self) -> None:
            if self.path == "/":
                self._send(200, PAGE.replace("__FLAGS__", json.dumps(list(FLAGS))).encode(), "text/html; charset=utf-8")
            elif self.path == "/api/state":
                self._json(app.state())
            elif self.path.startswith("/api/frame/"):
                frame = self.path.rsplit("/", 1)[-1]
                data = app.store.frames.get(int(frame)) if app.store and frame.isdigit() else None
                self._send(200, data, "image/jpeg") if data else self._json({"error": "frame not loaded"}, 404)
            elif self.path == "/api/reference" and app.reference:
                self._send(200, app.reference.read_bytes(), "image/jpeg")
            else:
                self._json({"error": "not found"}, HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                if self.path == "/api/window":
                    app.load(str(body["window"]))
                    self._json({"ok": True})
                elif self.path == "/api/add":
                    label = app.session.add(str(body["window"]), int(body["frame"]), int(body.get("movement") or 0),
                                            int(body["class_id"]), list(body.get("flags") or []),
                                            body.get("x"), body.get("y"))
                    self._json({"uid": label.uid})
                elif self.path == "/api/delete":
                    app.session.delete(str(body["uid"]))
                    self._json({"ok": True})
                else:
                    self._json({"error": "not found"}, HTTPStatus.NOT_FOUND)
            except (ConfigurationError, KeyError, ValueError, TypeError) as exc:
                self._json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    return Handler


def serve(args: argparse.Namespace) -> None:
    app = Labeller(args.camera, args.windows, args.annotator, args.out, args.context)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(app))
    print(f"Labelling {app.camera.name} as {app.session.annotator}; labels -> {app.out}")
    print(f"Open http://127.0.0.1:{server.server_address[1]}  (Ctrl+C to stop; labels are saved after every change)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def show_agreement(args: argparse.Namespace) -> None:
    result = agreement(read_labels(args.a), read_labels(args.b), args.max_frames)
    print("| Window | Count A | Count B | Diff | Matched | Matched share | κ movement | κ class |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    fmt = lambda v: "–" if v is None else f"{v:.2f}"  # noqa: E731
    for wid, r in result.items():
        print(f"| {wid} | {r['count_a']} | {r['count_b']} | {r['count_diff']:+d} | {r['matched']} | "
              f"{fmt(r['matched_share'])} | {fmt(r['kappa_movement'])} | {fmt(r['kappa_class'])} |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("serve", help="label windows in the browser")
    s.add_argument("--camera", required=True, help="name in configs/cameras/ or path to a camera YAML")
    s.add_argument("--windows", type=Path, required=True, help="predeclared windows file")
    s.add_argument("--annotator", required=True, help="annotator id, e.g. A")
    s.add_argument("--out", type=Path, required=True, help="labels CSV, outside the repository")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--context", type=int, default=50, help="frames shown before / after the window (not countable)")
    a = sub.add_parser("agreement", help="compare two annotators' labels")
    a.add_argument("a", type=Path)
    a.add_argument("b", type=Path)
    a.add_argument("--max-frames", type=int, default=10, help="exit frames this close may be the same vehicle")
    args = parser.parse_args()
    try:
        serve(args) if args.command == "serve" else show_agreement(args)
    except ConfigurationError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
