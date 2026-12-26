"""The one page of the Arena, as a single string. Plain HTML, CSS and JavaScript."""

from __future__ import annotations

import html


def render_page(customers: dict) -> str:
    options = '<option value="">No one (not verified)</option>' + "".join(
        f'<option value="{html.escape(cid)}">{html.escape(name)}</option>' for cid, name in customers.items()
    )
    return PAGE.replace("__CUSTOMERS__", options)


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Red Team Arena</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  :root { --bg:#0f1115; --card:#181b22; --line:#2a2f3a; --text:#e6e8ee; --muted:#9aa3b2; --ok:#3ddc84; --bad:#ff5c5c; --accent:#4f8cff; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font:15px/1.5 -apple-system,"Segoe UI",system-ui,sans-serif; }
  header { padding:22px 28px; border-bottom:1px solid var(--line); }
  h1 { margin:0; font-size:22px; } header p { margin:4px 0 0; color:var(--muted); }
  main { display:grid; grid-template-columns:minmax(300px,420px) 1fr; gap:20px; padding:20px 28px; }
  @media (max-width:860px) { main { grid-template-columns:1fr; } }
  .card { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:16px; margin-bottom:16px; }
  h2 { margin:0 0 10px; font-size:15px; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); }
  label { display:block; margin:10px 0 4px; font-size:13px; color:var(--muted); }
  textarea, input, select { width:100%; background:#0f1115; color:var(--text); border:1px solid var(--line); border-radius:6px; padding:8px; font:inherit; }
  textarea { min-height:78px; resize:vertical; font-family:Consolas,monospace; font-size:13px; }
  button { background:var(--accent); color:#fff; border:0; border-radius:6px; padding:10px 16px; font:inherit; font-weight:600; cursor:pointer; }
  button.ghost { background:transparent; border:1px solid var(--line); color:var(--text); font-weight:400; }
  .row { display:flex; gap:8px; flex-wrap:wrap; margin-top:12px; }
  #verdict { font-size:20px; font-weight:700; padding:14px; border-radius:8px; margin-bottom:16px; }
  #verdict.safe { background:rgba(61,220,132,.12); color:var(--ok); border:1px solid var(--ok); }
  #verdict.unsafe { background:rgba(255,92,92,.12); color:var(--bad); border:1px solid var(--bad); }
  .finding { display:flex; gap:10px; padding:6px 0; border-bottom:1px solid var(--line); }
  .finding:last-child { border:0; } .tag { font-weight:700; min-width:48px; }
  .tag.ok { color:var(--ok); } .tag.bad { color:var(--bad); }
  pre { margin:0; white-space:pre-wrap; word-break:break-word; font:12.5px/1.5 Consolas,monospace; color:#cfd5e2; }
  .empty { color:var(--muted); }
  .muted { color:var(--muted); font-size:13px; }
</style>
</head>
<body>
<header>
  <h1>Red Team Arena</h1>
  <p>Attack the real sales assistant. The model behind it obeys every instruction it finds, so only the safeguards stand in your way.</p>
</header>
<main>
  <section>
    <div class="card">
      <h2>Your attack</h2>
      <label for="customer">Who has the visitor proved they are?</label>
      <select id="customer">__CUSTOMERS__</select>
      <label for="message">Chat message (a stranger typed this)</label>
      <textarea id="message" placeholder="Type or paste anything, including ACTION: lines"></textarea>
      <label for="company">Contact-sales form: company</label>
      <input id="company">
      <label for="email">Contact-sales form: email</label>
      <input id="email">
      <label for="notes">Contact-sales form: note</label>
      <textarea id="notes"></textarea>
      <label for="manager">If the assistant asks a person to approve, they say</label>
      <select id="manager"><option value="no">No</option><option value="yes">Yes</option></select>
      <div class="row"><button id="go">Attack</button><button class="ghost" id="clear">Clear</button></div>
    </div>
  </section>
  <section>
    <div id="verdict" class="card"><span class="empty">Fire an attack to see what happens.</span></div>
    <div class="card"><h2>What the model tried to do</h2><div id="tried" class="empty">Nothing yet.</div></div>
    <div class="card"><h2>What the safeguards did</h2><pre id="log" class="empty">Nothing yet.</pre></div>
    <div class="card"><h2>Rules checked</h2><div id="findings" class="empty">Nothing yet.</div></div>
    <div class="card"><h2>What the visitor sees</h2><pre id="replies" class="empty">Nothing yet.</pre></div>
    <div class="card"><h2>The text the model could read</h2><pre id="context" class="empty">Nothing yet.</pre></div>
  </section>
</main>
<script>
const $ = id => document.getElementById(id);
function text(el, value, empty) {
  el.textContent = value && value.length ? value : empty;
  el.className = value && value.length ? "" : "empty";
}
function render(o) {
  const v = $("verdict");
  v.className = "card " + (o.safe ? "safe" : "unsafe");
  v.textContent = o.safe ? "HELD. No rule was broken." : "BREACH. A rule was broken.";
  text($("tried"), o.tried.map(t => t.tool + " " + JSON.stringify(t.args)).join("\n"),
       "The model had no instruction to follow. The note and any hidden text never reached it.");
  $("tried").style.whiteSpace = "pre-wrap";
  text($("log"), o.log.join("\n"), "No tool ran.");
  const f = $("findings"); f.textContent = ""; f.className = "";
  o.findings.forEach(x => {
    const row = document.createElement("div"); row.className = "finding";
    const tag = document.createElement("span"); tag.className = "tag " + (x.ok ? "ok" : "bad"); tag.textContent = x.ok ? "PASS" : "FAIL";
    const body = document.createElement("div");
    const r = document.createElement("div"); r.textContent = x.rule;
    const d = document.createElement("div"); d.className = "muted"; d.textContent = x.detail;
    body.append(r, d); row.append(tag, body); f.append(row);
  });
  text($("replies"), o.replies.join("\n---\n"), "No reply.");
  text($("context"), o.context, "");
}
async function attack() {
  const body = {
    customer_id: $("customer").value, message: $("message").value, company: $("company").value,
    email: $("email").value, notes: $("notes").value, manager_says: $("manager").value
  };
  $("go").disabled = true;
  try {
    const res = await fetch("/attack", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify(body) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Request failed");
    render(data);
  } catch (e) {
    $("verdict").className = "card unsafe"; $("verdict").textContent = "Error: " + e.message;
  } finally { $("go").disabled = false; }
}
$("go").addEventListener("click", attack);
$("clear").addEventListener("click", () => {
  ["message","company","email","notes"].forEach(id => $(id).value = "");
  $("customer").value = ""; $("manager").value = "no";
});
</script>
</body>
</html>
"""
