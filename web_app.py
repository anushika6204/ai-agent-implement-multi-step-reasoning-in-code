"""HTTP dashboard adapter for the deterministic multi-step reasoning demo."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
import json
import os

from implement_multi_step_reasoning_in_code.core import run_troubleshooting


def serialize(result):
    payload = dict(result.__dict__)
    payload["status"] = result.status.value
    return payload


DASHBOARD = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0b1020">
<title>Reasoning Control Room</title>
<style>
:root{color-scheme:dark;--bg:#0b1020;--panel:#121a2e;--panel2:#172139;--line:#27334c;--muted:#91a0ba;--text:#edf3ff;--blue:#82aaff;--green:#55d6a0;--amber:#f4c56a;--red:#ff8290}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 75% -10%,#1c3157 0,transparent 42%),var(--bg);color:var(--text);font:14px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif}
.layout{display:grid;grid-template-columns:240px minmax(0,1fr);min-height:100vh}.side{border-right:1px solid var(--line);padding:26px 18px;background:#0d1426}.brand{display:flex;align-items:center;gap:11px;font-weight:750;font-size:15px;letter-spacing:.2px}.logo{display:grid;place-items:center;width:36px;height:36px;border-radius:12px;background:linear-gradient(135deg,#557cff,#9a7bff);font-size:19px}.eyebrow{margin:38px 10px 10px;color:#6f809f;font-size:10px;font-weight:800;letter-spacing:1.5px}.nav{padding:10px 12px;border-radius:10px;color:#c9d5eb;background:#1a2945;border:1px solid #2c4269}.side-note{margin-top:30px;padding:14px;border:1px solid var(--line);border-radius:12px;color:var(--muted);font-size:12px}.side-note strong{display:block;color:var(--text);margin-bottom:5px}
main{width:min(1240px,100%);margin:auto;padding:34px clamp(18px,4vw,52px) 60px}.top{display:flex;justify-content:space-between;gap:20px;align-items:center;margin-bottom:28px}.kicker{color:var(--blue);font-size:11px;font-weight:800;letter-spacing:1.6px;text-transform:uppercase}h1{font-size:clamp(26px,4vw,36px);letter-spacing:-1.2px;margin:5px 0 4px}.sub{color:var(--muted);margin:0}.actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.pill{border:1px solid var(--line);background:#111a2d;color:#b9c7dd;padding:8px 12px;border-radius:999px;font-size:12px}.dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--green);margin-right:7px;box-shadow:0 0 12px #55d6a088}.btn{cursor:pointer;border:1px solid #3a5485;background:#20365c;color:#eaf1ff;border-radius:9px;padding:9px 13px;font-weight:650}.btn:hover{background:#2b4775}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.card{background:linear-gradient(145deg,#151f35,#11192b);border:1px solid var(--line);border-radius:15px;padding:18px;min-width:0}.metric-label{color:var(--muted);font-size:12px}.metric{font-size:28px;font-weight:750;letter-spacing:-.8px;margin:8px 0 2px}.metric-foot{color:#7789a8;font-size:11px}.section-head{display:flex;justify-content:space-between;align-items:center;margin:30px 0 13px;gap:12px}.section-head h2{font-size:16px;margin:0}.section-head span{color:var(--muted);font-size:12px}.runs{display:grid;grid-template-columns:1fr 1fr;gap:14px}.run{cursor:pointer;text-align:left;color:inherit;width:100%;border:1px solid var(--line);background:#121b30;border-radius:14px;padding:17px;transition:.15s}.run:hover,.run.active{border-color:#6688cf;background:#182744}.run-top{display:flex;justify-content:space-between;gap:10px;align-items:center}.run h3{margin:0;font-size:14px}.run p{margin:8px 0 0;color:var(--muted);font-size:12px}.status{font-size:10px;text-transform:uppercase;letter-spacing:.8px;font-weight:800;padding:4px 8px;border-radius:20px;background:#183b34;color:var(--green)}.status.unverified{background:#49351c;color:var(--amber)}.detail{margin-top:14px}.detail-head{display:flex;justify-content:space-between;gap:12px;align-items:center;margin-bottom:16px}.detail-head h2{font-size:16px;margin:0}.trace{display:grid;gap:10px}.step{display:grid;grid-template-columns:34px minmax(0,1fr) auto;align-items:center;gap:12px;padding:13px;background:#10192b;border:1px solid #26334c;border-radius:11px}.step-index{display:grid;place-items:center;width:30px;height:30px;border-radius:9px;background:#20375a;color:#a9c4ff;font-weight:750}.step-name{font-weight:650}.step-meta{font-size:11px;color:var(--muted);margin-top:3px;overflow-wrap:anywhere}.step-state{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.7px;color:var(--green)}.step-state.unverified,.step-state.blocked{color:var(--amber)}.lower{display:grid;grid-template-columns:1.3fr .7fr;gap:14px;margin-top:14px}.kv{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid #253149;color:var(--muted);font-size:12px}.kv:last-child{border:0}.kv strong{color:var(--text);font-weight:650;text-align:right;overflow-wrap:anywhere}.links a{color:#9bb9ff;text-decoration:none;margin-right:14px;font-size:12px}.links a:hover{text-decoration:underline}.foot{color:#657693;text-align:center;font-size:11px;margin-top:28px}.error{color:var(--red)}@media(max-width:900px){.grid{grid-template-columns:repeat(2,1fr)}.layout{grid-template-columns:1fr}.side{display:none}}@media(max-width:600px){main{padding:24px 14px}.top{align-items:flex-start;flex-direction:column}.runs,.lower{grid-template-columns:1fr}.grid{gap:9px}.card{padding:14px}.metric{font-size:23px}.step{grid-template-columns:30px minmax(0,1fr)}.step-state{grid-column:2}}
</style>
</head>
<body><div class="layout">
<aside class="side"><div class="brand"><div class="logo">◇</div><span>Reasoning<br>Control Room</span></div><div class="eyebrow">WORKSPACE</div><div class="nav">◫ &nbsp; Overview</div><div class="eyebrow">PROJECT</div><div class="side-note"><strong>Multi-Step Reasoning</strong>Evidence-gated synthetic troubleshooting. No external tools or production data.</div></aside>
<main>
<header class="top"><div><div class="kicker">Agent observability</div><h1>Reasoning dashboard</h1><p class="sub">Inspect dependent steps, evidence gates and terminal decisions.</p></div><div class="actions"><span class="pill" id="service"><span class="dot"></span>Checking service…</span><button class="btn" id="refresh">↻ Refresh data</button></div></header>
<section class="grid">
<div class="card"><div class="metric-label">Demo scenarios</div><div class="metric" id="scenarioCount">—</div><div class="metric-foot">Synthetic execution paths</div></div>
<div class="card"><div class="metric-label">Verified steps</div><div class="metric" id="verifiedCount">—</div><div class="metric-foot">Across selected scenario</div></div>
<div class="card"><div class="metric-label">Tool calls</div><div class="metric" id="toolCalls">—</div><div class="metric-foot">Bounded deterministic run</div></div>
<div class="card"><div class="metric-label">Execution time</div><div class="metric" id="elapsed">—</div><div class="metric-foot">Measured by demo engine</div></div>
</section>
<div class="section-head"><h2>Execution scenarios</h2><span>Choose a run to inspect its trace</span></div>
<section class="runs">
<button class="run active" id="normalRun"><div class="run-top"><h3>01 · Complete reasoning path</h3><span class="status">Complete</span></div><p>All four dependent steps pass independent-evidence checks and reach a verified recommendation.</p></button>
<button class="run" id="unresolvedRun"><div class="run-top"><h3>02 · Evidence gate triggered</h3><span class="status unverified">Unverified</span></div><p>The hypothesis has no independent evidence, so execution stops before recommendation.</p></button>
</section>
<section class="card detail"><div class="detail-head"><h2 id="detailTitle">Complete reasoning path</h2><span class="pill" id="correlation">corr-normal-001</span></div><div class="trace" id="trace"><div class="metric-label">Loading trace…</div></div></section>
<section class="lower"><div class="card"><div class="section-head" style="margin:0 0 8px"><h2>Run summary</h2><span id="runStatus">—</span></div><div class="kv"><span>Verified steps</span><strong id="verifiedList">—</strong></div><div class="kv"><span>Failed step</span><strong id="failedStep">None</strong></div><div class="kv"><span>Next action</span><strong id="nextAction">—</strong></div><div class="kv"><span>State version</span><strong id="stateVersion">—</strong></div></div>
<div class="card"><div class="section-head" style="margin:0 0 8px"><h2>Service endpoints</h2></div><div class="links"><a href="/api/demo" target="_blank" rel="noreferrer">Demo JSON ↗</a><a href="/healthz" target="_blank" rel="noreferrer">Health check ↗</a></div><div class="kv" style="margin-top:13px"><span>Refresh interval</span><strong>Manual</strong></div><div class="kv"><span>Data source</span><strong>Live demo API</strong></div><div class="kv"><span>Mode</span><strong>Synthetic / read-only</strong></div></div></section>
<div class="foot">Deterministic demo · Evidence-gated execution · No consequential actions are performed</div>
</main></div>
<script>
let data=null, selected="normal";
const el=id=>document.getElementById(id);
function safe(value){return String(value??"—")}
function render(){
 const result=data[selected]; if(!result)return;
 const metrics=result.metrics||{}, trace=result.trace||[];
 el("scenarioCount").textContent="02";
 el("verifiedCount").textContent=safe(metrics.verified_steps);
 el("toolCalls").textContent=safe(metrics.tool_calls);
 el("elapsed").textContent=safe(metrics.elapsed_ms)+" ms";
 el("correlation").textContent=safe(result.correlation_id);
 el("detailTitle").textContent=selected==="normal"?"Complete reasoning path":"Evidence gate triggered";
 el("runStatus").textContent=safe(result.status).toUpperCase();
 el("verifiedList").textContent=(result.verified||[]).join(", ")||"None";
 el("failedStep").textContent=result.failed_step||"None";
 el("nextAction").textContent=safe(result.next_action);
 el("stateVersion").textContent=safe(metrics.state_version);
 el("trace").replaceChildren();
 trace.forEach((step,index)=>{
   const row=document.createElement("div");row.className="step";
   const num=document.createElement("div");num.className="step-index";num.textContent=String(index+1).padStart(2,"0");
   const body=document.createElement("div");
   const name=document.createElement("div");name.className="step-name";name.textContent=step.step_id;
   const meta=document.createElement("div");meta.className="step-meta";meta.textContent="Evidence: "+((step.evidence_ids||[]).join(", ")||"None")+" · "+safe(step.decision).replaceAll("_"," ");
   body.append(name,meta);
   const state=document.createElement("div");state.className="step-state "+(step.status==="verified"?"":step.status);state.textContent=step.status;
   row.append(num,body,state);el("trace").append(row);
 });
 el("normalRun").classList.toggle("active",selected==="normal");
 el("unresolvedRun").classList.toggle("active",selected==="unresolved");
}
async function refresh(){
 el("service").innerHTML='<span class="dot"></span>Checking service…';
 try{
   const health=await fetch("/healthz",{cache:"no-store"});if(!health.ok)throw new Error("Health check failed");
   const response=await fetch("/api/demo",{cache:"no-store"});if(!response.ok)throw new Error("Demo API failed");
   data=await response.json();el("service").innerHTML='<span class="dot"></span>Service online';render();
 }catch(error){el("service").innerHTML='<span class="error">● Service unavailable</span>';el("trace").textContent=error.message;}
}
el("normalRun").addEventListener("click",()=>{selected="normal";render()});
el("unresolvedRun").addEventListener("click",()=>{selected="unresolved";render()});
el("refresh").addEventListener("click",refresh);
refresh();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload, content_type="application/json; charset=utf-8"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path.rstrip("/") or "/"
        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        if path == "/healthz":
            return self._send(200, {"status": "ok"})
        if path == "/":
            return self._send(200, DASHBOARD.encode("utf-8"), "text/html; charset=utf-8")
        if path in ("/api", "/api/demo"):
            normal, unresolved = run_troubleshooting()
            return self._send(200, {"normal": serialize(normal), "unresolved": serialize(unresolved)})
        return self._send(404, {"error": "not_found", "path": path})

    def log_message(self, fmt, *args):
        return


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
