# # from fastapi import APIRouter, Request
# # from fastapi.responses import HTMLResponse, RedirectResponse
# # from utils import get_session, home_for_role
# # import json

# # router = APIRouter()

# # AGENT_CSS = """
# # @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');
# # * { box-sizing: border-box; margin: 0; padding: 0; }
# # html, body { height: 100%; background: #f3f4f6; color: #1f2937; font-family:'Space Grotesk',system-ui,sans-serif; font-size:15px; }
# # a { color:inherit; text-decoration:none; }
# # button { font-family:inherit; cursor:pointer; border:none; background:none; color:inherit; }
# # .mono { font-family:'JetBrains Mono',ui-monospace,monospace; }

# # .topbar { display:flex; align-items:center; justify-content:space-between; gap:20px; padding:10px 20px; background:#ffffff; border-bottom:1px solid #e5e7eb; flex-shrink:0; }
# # .topbar-left { display:flex; align-items:center; gap:18px; }
# # .brand { display:flex; align-items:center; gap:10px; }
# # .brand-logo { width:32px; height:32px; border-radius:8px; background:#111827; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px; color:#ffffff; }
# # .brand-title { font-weight:600; font-size:16px; color:#111827; }
# # .top-nav { display:flex; gap:2px; }
# # .top-nav a { padding:8px 14px; font-size:14px; font-weight:500; color:#6b7280; border-radius:8px; transition:all .15s; }
# # .top-nav a:hover { color:#111827; }
# # .top-nav a.active { color:#111827; background:#f3f4f6; }

# # .user-select { padding:7px 12px; background:#f9fafb; border:1px solid #d1d5db; border-radius:10px; font-size:13.5px; color:#111827; cursor:pointer; }
# # .clock-block { text-align:right; padding-left:10px; }
# # .clock { font-family:'JetBrains Mono',monospace; font-size:22px; font-weight:600; color:#111827; }
# # .clock-date { color:#6b7280; font-size:12px; font-family:'JetBrains Mono',monospace; }

# # .view { flex:1; overflow:auto; padding:22px 24px 28px; display: flex; flex-direction: column; align-items: center; justify-content: center; }
# # .agent-layout { width: 100%; max-width: 900px; display: flex; flex-direction: column; gap: 24px; }

# # /* Top Panel (Status + Actions) */
# # .top-panel { display: flex; gap: 24px; align-items: stretch; }
# # @media (max-width: 800px) { .top-panel { flex-direction: column; } }

# # .profile-card { flex: 1; background: #ffffff; border-radius: 12px; border: 1px solid #e5e7eb; padding: 24px; display: flex; flex-direction: column; justify-content: center; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
# # .agent-select { width: 100%; padding: 12px 16px; font-size: 16px; border-radius: 8px; border: 1px solid #d1d5db; background: #ffffff; color: #111827; font-family: inherit; outline: none; appearance: none; margin-bottom: 16px; background-image: url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 6'%3e%3cpath fill='%236b7280' d='M0 0l5 6 5-6H0z'/%3e%3c/svg%3e"); background-repeat: no-repeat; background-position: right 16px center; background-size: 12px 8px; cursor: pointer; transition: border-color 0.2s; }
# # .agent-select:focus { border-color: #111827; }
# # .agent-hello .name { font-size: 32px; font-weight: 700; color: #111827; text-align: center; }
# # .agent-hello .sub { font-size: 15px; color: #6b7280; font-family: 'JetBrains Mono', monospace; margin-top: 4px; text-align: center; }

# # .status-card { flex: 1.5; padding: 24px; text-align: center; border-radius: 12px; background: #ffffff; border: 2px solid #e5e7eb; position: relative; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: border-color 0.3s; display: flex; flex-direction: column; justify-content: center;}
# # .status-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 4px; background: #111827; }
# # .status-card.on-break { border-color: #ea580c; }
# # .status-card.on-break::before { background: #ea580c; }
# # .status-card.on-break .big { color: #ea580c; }
# # .status-card .lbl { font-size: 12px; color: #6b7280; text-transform: uppercase; letter-spacing: 0.15em; font-weight: 700; margin-bottom: 6px; }
# # .status-card .big { font-size: 32px; font-weight: 700; color: #111827; margin-bottom: 8px; }
# # .status-card .timers { display: flex; justify-content: center; gap: 40px; margin-top: 16px; border-top: 1px solid #e5e7eb; padding-top: 16px; }
# # .status-card .timer-item { display: flex; flex-direction: column; align-items: center; }
# # .status-card .timer-lbl { font-size: 12px; color: #6b7280; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 700; margin-bottom: 4px; }
# # .status-card .time { font-family: 'JetBrains Mono', monospace; font-size: 28px; font-weight: 700; color: #111827; line-height: 1; }
# # .status-card .time.orange { color: #ea580c; }

# # .actions-card { flex: 1.5; background: #ffffff; border-radius: 12px; border: 1px solid #e5e7eb; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); display: flex; flex-direction: column; gap: 12px; justify-content: center; }
# # .action-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
# # .action-btn { padding: 16px 12px; border-radius: 8px; font-size: 15px; font-weight: 700; border: 2px solid #e5e7eb; background: #ffffff; color: #111827; display: flex; align-items: center; justify-content: center; gap: 10px; transition: all 0.2s; box-shadow: 0 1px 3px rgba(0,0,0,0.05); width: 100%; }
# # .action-btn:hover:not([disabled]) { background: #f9fafb; border-color: #d1d5db; }
# # .action-btn:active:not([disabled]) { transform: scale(0.98); }
# # .action-btn[disabled] { opacity: 0.3; cursor: not-allowed; border-color: transparent; background: transparent; box-shadow: none; }
# # .btn-clockin { border-color: #10b981; color: #10b981; background: rgba(16,185,129,0.05); }
# # .btn-clockin:hover:not([disabled]) { background: rgba(16,185,129,0.1); border-color: #10b981; }
# # .btn-clockout { color: #6b7280; }
# # .btn-break { border-color: #ea580c; color: #ea580c; background: rgba(234,88,12,0.05); }
# # .btn-break:hover:not([disabled]) { background: rgba(234,88,12,0.1); border-color: #ea580c; }
# # .btn-login { border-color: #111827; color: #111827; background: rgba(17,24,39,0.05); }
# # .btn-login:hover:not([disabled]) { background: rgba(17,24,39,0.1); border-color: #111827; }

# # /* Overlay */
# # .alert-overlay { position: fixed; inset: 0; z-index: 9999; background: rgba(243,244,246,0.95); display: none; align-items: center; justify-content: center; padding: 24px; text-align: center; backdrop-filter: blur(4px); }
# # .alert-overlay.show { display: flex; }
# # .alert-overlay .inner { max-width: 480px; width: 100%; background: #ffffff; border: 2px solid #ea580c; border-radius: 24px; padding: 32px 24px; box-shadow: 0 20px 40px rgba(0,0,0,0.1); }
# # .alert-overlay .icon { font-size: 64px; line-height: 1; margin-bottom: 12px; }
# # .alert-overlay .title { font-size: 28px; font-weight: 800; color: #ea580c; margin-bottom: 12px; }
# # .alert-overlay .msg { font-size: 16px; color: #1f2937; line-height: 1.6; margin-bottom: 24px; }
# # .alert-overlay .btn-dismiss { background: #ea580c; color: #ffffff; padding: 18px 32px; border-radius: 12px; font-size: 18px; font-weight: 800; letter-spacing: .03em; width: 100%; border: none; cursor: pointer; }
# # .alert-overlay .btn-dismiss[disabled] { opacity: 0.6; cursor: wait; }
# # """

# # AGENT_BODY = """
# # <div class="agent-layout">
# #   <div class="top-panel">
# #     <!-- Profile -->
# #     <div class="profile-card">
# #       <select class="agent-select" id="agent-pick"></select>
# #       <div id="agent-hello" class="agent-hello"></div>
# #     </div>

# #     <!-- Status -->
# #     <div class="status-card" id="status-card">
# #       <div class="lbl">Current status</div>
# #       <div class="big">—</div>
# #       <div class="timers">
# #         <div class="timer-item">
# #           <div class="timer-lbl">Shift Time</div>
# #           <div class="time mono" id="shift-time">00:00:00</div>
# #         </div>
# #         <div class="timer-item">
# #           <div class="timer-lbl">Break Time</div>
# #           <div class="time mono orange" id="break-time">00:00:00</div>
# #         </div>
# #       </div>
# #     </div>

# #     <!-- Actions -->
# #     <div class="actions-card" id="agent-actions">
# #       <div class="action-grid">
# #         <button type="button" id="btn-clockin" class="action-btn btn-clockin" onclick="clockIn()">
# #           <span style="font-size: 18px;">🟢</span> Clock In
# #         </button>
# #         <button type="button" id="btn-clockout" class="action-btn btn-clockout" onclick="clockOut()">
# #           <span style="font-size: 18px;">🔴</span> Clock Out
# #         </button>
# #         <button type="button" id="btn-break" class="action-btn btn-break" onclick="startMyBreak()">
# #           <span style="font-size: 18px;">☕</span> Start Break
# #         </button>
# #         <button type="button" id="btn-login" class="action-btn btn-login" onclick="logBackIn()">
# #           <span style="font-size: 18px;">✓</span> Log Back In
# #         </button>
# #       </div>
# #     </div>
# #   </div>
# # </div>
# # """

# # AGENT_SCRIPT_TEMPLATE = r"""
# # const SESSION_AGENT_ID = {agent_id};
# # let myAgentId = SESSION_AGENT_ID || parseInt(localStorage.getItem('cc_agent_id') || '0', 10) || null;
# # let audioCtx = null;
# # let pendingStatus = null;
# # let overlayShownFor = null;

# # async function api(path, body, method='POST'){
# #   const r = await fetch(path, { method, credentials: 'include', headers: {'Content-Type':'application/json'},
# #     body: body?JSON.stringify(body):undefined });
# #   return r.json().catch(()=>null);
# # }
# # function beep(){
# #   try {
# #     audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
# #     if (audioCtx.state === 'suspended') audioCtx.resume();
# #     const o = audioCtx.createOscillator(); const g = audioCtx.createGain();
# #     o.connect(g); g.connect(audioCtx.destination); o.frequency.value = 880;
# #     g.gain.setValueAtTime(0.001, audioCtx.currentTime);
# #     g.gain.exponentialRampToValueAtTime(0.35, audioCtx.currentTime + 0.05);
# #     g.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.8);
# #     o.start(); o.stop(audioCtx.currentTime + 0.9);
# #   } catch(e) {}
# # }
# # function ensureOverlay(){
# #   let ov = document.getElementById('alert-overlay');
# #   if (ov) return ov;
# #   ov = document.createElement('div'); ov.id = 'alert-overlay'; ov.className = 'alert-overlay';
# #   ov.innerHTML = `
# #     <div class="inner"><div class="icon">⏰</div>
# #       <div class="title" id="alert-overlay-title">Break is over</div>
# #       <div class="msg" id="alert-overlay-msg">Your desk phone is ringing. Answer it, then tap OK below.</div>
# #       <button class="btn-dismiss" id="alert-overlay-btn" onclick="acknowledgeBreakOver()">OK — I'm back</button>
# #     </div>`;
# #   document.body.appendChild(ov); return ov;
# # }
# # function showBreakOverlay(){
# #   const ov = ensureOverlay(); ov.classList.add('show');
# #   if (navigator.vibrate) navigator.vibrate([500, 200, 500, 200, 500]);
# #   beep();
# #   if ('Notification' in window && Notification.permission === 'granted') {
# #     try {
# #       new Notification('Break is over', { body: 'Your desk phone is ringing. Answer it, then tap OK in the app.', tag: 'cc-break-over', requireInteraction: true });
# #     } catch (e) {}
# #   }
# # }
# # window.acknowledgeBreakOver = async () => {
# #   const btn = document.getElementById('alert-overlay-btn');
# #   if (btn) { btn.disabled = true; btn.textContent = 'Returning to Available…'; }
# #   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Login / Available'}); }
# #   catch (e) {}
# #   if (btn) { btn.disabled = false; btn.textContent = "OK — I'm back"; }
# #   const ov = document.getElementById('alert-overlay');
# #   if (ov) ov.classList.remove('show');
# #   overlayShownFor = null;
# #   render();
# # };
# # window.handleBreakExpired = (msg) => {
# #   if (msg.agent_id !== myAgentId) return;
# #   const key = String(msg.agent_id);
# #   if (overlayShownFor === key) return;
# #   overlayShownFor = key;
# #   showBreakOverlay();
# # };
# # document.addEventListener('visibilitychange', () => {
# #   if (document.hidden) return;
# #   const a = state.agents.find(x => x.id === myAgentId);
# #   if (a && a.status === 'Break / Lunch' && a.breakNotified && overlayShownFor !== String(a.id)) {
# #     overlayShownFor = String(a.id);
# #     showBreakOverlay();
# #   }
# # });
# # function renderNamePicker(){
# #   const sel = document.getElementById('agent-pick');
# #   if (!sel) return;
# #   if (SESSION_AGENT_ID) { sel.style.display = 'none'; return; }
# #   sel.innerHTML = '<option value="">— Select your name —</option>' +
# #     state.agents.map(a=>`<option value="${a.id}" ${a.id===myAgentId?'selected':''}>${a.name} (${a.phone||''})</option>`).join('');
# #   sel.onchange = () => {
# #     myAgentId = parseInt(sel.value, 10) || null;
# #     if (myAgentId) localStorage.setItem('cc_agent_id', myAgentId);
# #     else localStorage.removeItem('cc_agent_id');
# #     render();
# #   };
# # }
# # function me(){ return state.agents.find(a => a.id === myAgentId); }
# # function render(){
# #   renderNamePicker();
# #   const a = me();
  
# #   if (!a) {
# #     document.getElementById('agent-hello').innerHTML = '<div class="name">Pick your name</div><div class="sub">This phone will remember it</div>';
# #     document.querySelector('.status-card').style.opacity = '0.3';
# #     document.querySelector('.actions-card').style.opacity = '0.3';
# #     return;
# #   }
  
# #   document.querySelector('.status-card').style.opacity = '1';
# #   document.querySelector('.actions-card').style.opacity = '1';
  
# #   document.getElementById('agent-hello').innerHTML = `<div class="name">${a.name}</div><div class="sub">ext ${a.phone||'—'}</div>`;
# #   const sc = document.getElementById('status-card');
# #   sc.querySelector('.big').textContent = a.status;
# #   sc.querySelector('.big').className = 'big ' + (STATUS_CLASS[a.status]||'');
  
# #   const elapsed = (Date.now() - (state.lastUpdate || Date.now())) / 1000;
# #   let shiftSecs = a.shiftDurationSeconds || 0;
# #   let breakSecs = a.totalBreakSeconds || 0;
  
# #   if (a.status !== 'Logout / Offline' && a.status !== 'Break / Lunch') shiftSecs += elapsed;
# #   if (a.status === 'Break / Lunch') breakSecs += elapsed;
  
# #   sc.querySelector('#shift-time').textContent = fmtHMS(shiftSecs);
# #   sc.querySelector('#break-time').textContent = fmtHMS(breakSecs);
  
# #   const onBreak = (a.status === 'Break / Lunch');
# #   const isOffline = (a.status === 'Logout / Offline');
# #   sc.classList.toggle('on-break', onBreak);
  
# #   document.getElementById('btn-clockin').disabled = !isOffline || (pendingStatus !== null);
# #   document.getElementById('btn-clockout').disabled = isOffline || (pendingStatus !== null);
# #   document.getElementById('btn-break').disabled = onBreak || isOffline || (pendingStatus !== null);
# #   document.getElementById('btn-login').disabled = !onBreak || (pendingStatus !== null);
  
# #   if (onBreak && a.breakNotified && overlayShownFor !== String(a.id)) {
# #     overlayShownFor = String(a.id);
# #     showBreakOverlay();
# #   }
# # }
# # window.startMyBreak = async () => {
# #   if (!myAgentId || pendingStatus !== null) return;
# #   pendingStatus = 'Break / Lunch'; render();
# #   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Break / Lunch'}); } catch (e) {}
# #   finally { pendingStatus = null; }
# #   render();
# # };
# # window.logBackIn = async () => {
# #   if (!myAgentId || pendingStatus !== null) return;
# #   await window.acknowledgeBreakOver();
# # };
# # window.clockIn = async () => {
# #   if (!myAgentId || pendingStatus !== null) return;
# #   pendingStatus = 'Login / Available'; render();
# #   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Login / Available'}); } catch (e) {}
# #   finally { pendingStatus = null; }
# #   render();
# # };
# # window.clockOut = async () => {
# #   if (!myAgentId || pendingStatus !== null) return;
# #   pendingStatus = 'Logout / Offline'; render();
# #   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Logout / Offline'}); } catch (e) {}
# #   finally { pendingStatus = null; }
# #   render();
# # };

# # onUpdate(render);
# # setInterval(render, 1000);
# # document.addEventListener('DOMContentLoaded', render);
# # """

# # @router.get("/agent", response_class=HTMLResponse)
# # def page_agent(request: Request):
# #     sess = get_session(request)
# #     if not sess: return RedirectResponse("/login", status_code=302)
    
# #     # LOCKED: Only agents can access this page
# #     if sess["role"] != "agent": 
# #         return RedirectResponse(home_for_role(sess["role"]), status_code=302)
    
# #     agent_id = sess.get("agent_id")
# #     script = AGENT_SCRIPT_TEMPLATE.replace("{agent_id}", str(agent_id) if agent_id else "null")
    
# #     return f"""<!doctype html>
# # <html lang="en"><head>
# # <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
# # <title>Agent · Bundl Box</title>
# # <style>{AGENT_CSS}</style>
# # </head><body style="display:flex;flex-direction:column;min-height:100vh;">
# # <header class="topbar">
# #   <div class="topbar-left">
# #     <div class="brand"><div class="brand-logo">BB</div><div class="brand-title">Bundl Box</div></div>
# #     <nav class="top-nav">
# #       <a href="/agent" class="active">My Status</a>
# #     </nav>
# #   </div>
# #   <div style="display:flex; align-items:center; gap:20px;">
# #     <select class="user-select" onchange="if(this.value)location.href=this.value">
# #       <option>Agent</option>
# #       <option value="/logout">Log out</option>
# #     </select>
# #     <div class="clock-block">
# #       <div class="clock" id="clock">--:--:--</div>
# #       <div class="clock-date" id="clock-date">—</div>
# #     </div>
# #   </div>
# # </header>
# # <main class="view">
# # {AGENT_BODY}
# # </main>
# # <script>
# # const STATUSES = {json.dumps(STATUSES) if 'STATUSES' in globals() else '[]'}; const QUEUES = {json.dumps(QUEUES) if 'QUEUES' in globals() else '[]'};
# # const STATUS_CLASS = {{ 'Login / Available':'st-available','Logout / Offline':'st-offline','Admin / Wrap Up':'st-admin','Break / Lunch':'st-break','Outbound':'st-outbound' }};
# # const state = {{ agents: [], metrics: [], telicoConfigured: false, breakLimitSeconds: 1800, lastSync: null, lastUpdate: Date.now(), schedule: null, recentCalls: [] }};
# # const listeners = [];
# # function onUpdate(fn){{ listeners.push(fn); }}
# # function notify(){{ for (const fn of listeners) fn(state); }}
# # function startClock(){{ const t = document.getElementById('clock'); const d = document.getElementById('clock-date'); if (!t) return; const tick = () => {{ const n=new Date(); t.textContent=n.toLocaleTimeString('en-GB'); d.textContent=n.toLocaleDateString('en-GB',{{weekday:'long',day:'numeric',month:'short',year:'numeric'}}); }}; tick(); setInterval(tick,1000); }}
# # function fmtHMS(sec){{ sec = Math.max(0, Math.floor(Number(sec) || 0)); const h = Math.floor(sec / 3600); const m = Math.floor((sec % 3600) / 60); const s = sec % 60; return String(h).padStart(2,'0') + ':' + String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0'); }}
# # (function connectWS(){{ const proto = location.protocol === 'https:' ? 'wss' : 'ws'; const ws = new WebSocket(proto+'://'+location.host+'/ws'); ws.onclose = () => {{ setTimeout(connectWS, 2000); }}; ws.onmessage = (e) => {{ const msg = JSON.parse(e.data); if (msg.type === 'snapshot') {{ state.agents = msg.data.agents; state.metrics = msg.data.metrics; state.telicoConfigured = !!msg.data.telicoConfigured; state.lastSync = msg.data.lastSync || null; state.schedule = msg.data.schedule || null; state.recentCalls = msg.data.recentCalls || []; state.lastUpdate = Date.now(); notify(); }} else if (msg.type === 'break_expired') {{ if (typeof window.handleBreakExpired === 'function') window.handleBreakExpired(msg); }} }}; }})();
# # startClock();
# # {script}
# # </script></body></html>"""

# from fastapi import APIRouter, Request
# from fastapi.responses import HTMLResponse, RedirectResponse
# from utils import get_session, home_for_role
# import json

# router = APIRouter()

# AGENT_CSS = """
# @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');
# * { box-sizing: border-box; margin: 0; padding: 0; }
# html, body { height: 100%; background: #0b1120; color: #f1f5f9; font-family:'Space Grotesk',system-ui,sans-serif; font-size:15px; overflow: hidden; }
# a { color:inherit; text-decoration:none; }
# button { font-family:inherit; cursor:pointer; border:none; background:none; color:inherit; }
# .mono { font-family:'JetBrains Mono',ui-monospace,monospace; }

# /* HUD Background Grid */
# body { position: relative; background: radial-gradient(circle at center, #1e293b 0%, #0b1120 100%); }
# body::before { content: ''; position: fixed; inset: 0; background-image: linear-gradient(#1e293b 1px, transparent 1px), linear-gradient(90deg, #1e293b 1px, transparent 1px); background-size: 40px 40px; opacity: 0.15; pointer-events: none; z-index: 0; }

# /* Topbar */
# .topbar { position: relative; z-index: 10; display:flex; align-items:center; justify-content:space-between; gap:20px; padding:12px 24px; background:#0f172a; border-bottom:1px solid #1e293b; flex-shrink:0; }
# .topbar-left { display:flex; align-items:center; gap:18px; }
# .brand { display:flex; align-items:center; gap:10px; }
# .brand-logo { width:32px; height:32px; border-radius:8px; background:#3b82f6; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px; color:#ffffff; box-shadow: 0 0 15px rgba(59,130,246,0.5); }
# .brand-title { font-weight:700; font-size:16px; color:#ffffff; letter-spacing: -0.02em; }
# .top-nav { display:flex; gap:2px; }
# .top-nav a { padding:8px 14px; font-size:14px; font-weight:600; color:#94a3b8; border-radius:8px; transition:all .15s; }
# .top-nav a:hover { color:#ffffff; }
# .top-nav a.active { color:#ffffff; background:#1e293b; }

# .user-select { padding:8px 12px; background:#0b1120; border:1px solid #1e293b; border-radius:10px; font-size:13.5px; color:#f1f5f9; font-weight:600; cursor:pointer; outline: none; }
# .clock-block { text-align:right; padding-left:10px; }
# .clock { font-family:'JetBrains Mono',monospace; font-size:22px; font-weight:700; color:#ffffff; letter-spacing: -0.05em; text-shadow: 0 0 10px rgba(255,255,255,0.2); }
# .clock-date { color:#94a3b8; font-size:12px; font-family:'JetBrains Mono',monospace; font-weight:600; }

# /* Main View */
# .view { position: relative; z-index: 1; flex:1; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 20px; width: 100%; height: 100%; overflow: hidden; }

# /* Flex Container for the Octagon */
# .octagon-container { position: relative; width: 100%; height: 100%; max-width: 1600px; max-height: 900px; margin: 0 auto; }

# /* SVG Connecting Lines */
# .hud-lines { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; }
# .hud-lines polygon { fill: none; stroke: #334155; stroke-width: 3; stroke-dasharray: 10 10; transition: stroke 0.5s, filter 0.5s; animation: march 30s linear infinite; vector-effect: non-scaling-stroke; }
# .state-online .hud-lines polygon { stroke: #10b981; filter: drop-shadow(0 0 12px rgba(16,185,129,0.6)); }
# .state-break .hud-lines polygon { stroke: #f59e0b; filter: drop-shadow(0 0 12px rgba(245,158,11,0.6)); }
# @keyframes march { to { stroke-dashoffset: -1000; } }

# /* Glassmorphism Outer Nodes */
# .node { position: absolute; background: rgba(15, 23, 42, 0.7); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 20px; padding: 20px; backdrop-filter: blur(16px); box-shadow: 0 10px 30px rgba(0,0,0,0.5); z-index: 2; display: flex; flex-direction: column; align-items: center; justify-content: center; transition: all 0.3s; }
# .node:hover { border-color: rgba(255, 255, 255, 0.3); transform: scale(1.05) translate(-50%, -50%) !important; z-index: 10; }

# /* Perfect Stretched Octagon Coordinates */
# .node-1 { top: 12%; left: 50%; transform: translate(-50%, -50%); width: 280px; } /* Top: Profile */
# .node-2 { top: 22%; left: 76%; transform: translate(-50%, -50%); width: 180px; } /* Top Right: Shift Time */
# .node-3 { top: 50%; left: 88%; transform: translate(-50%, -50%); width: 160px; } /* Right: Answered */
# .node-4 { top: 78%; left: 76%; transform: translate(-50%, -50%); width: 200px; } /* Bottom Right: Actions */
# .node-5 { top: 88%; left: 50%; transform: translate(-50%, -50%); width: 240px; } /* Bottom: Break Actions */
# .node-6 { top: 78%; left: 24%; transform: translate(-50%, -50%); width: 160px; } /* Bottom Left: Made */
# .node-7 { top: 50%; left: 12%; transform: translate(-50%, -50%); width: 200px; } /* Left: Queues */
# .node-8 { top: 22%; left: 24%; transform: translate(-50%, -50%); width: 180px; } /* Top Left: Status Icon */

# /* Center Node (The Dark Glass Box) */
# .node-center { 
#     position: absolute; 
#     top: 50%; 
#     left: 50%; 
#     transform: translate(-50%, -50%); 
#     width: 400px; 
#     background: #0f172a; 
#     border: 1px solid #334155; 
#     border-radius: 20px; 
#     padding: 32px; 
#     text-align: center; 
#     box-shadow: 0 10px 40px rgba(0,0,0,0.6); 
#     backdrop-filter: blur(16px);
#     z-index: 5; 
#     transition: all 0.3s;
# }

# .node-center .lbl { font-size: 12px; font-weight: 700; color: #94a3b8; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 12px; }
# .node-center .status-val { font-size: 24px; font-weight: 700; color: #ffffff; margin-bottom: 20px; transition: color 0.3s; }
# .state-online .node-center .status-val { color: #10b981; }
# .state-break .node-center .status-val { color: #f59e0b; }
# .node-center .divider { height: 1px; background: #334155; margin: 20px 0; }
# .node-center .timers-row { display: flex; justify-content: space-around; }
# .node-center .timer-box { text-align: center; }
# .node-center .timer-lbl { font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 8px; }
# .node-center .timer-val { font-size: 32px; font-family: 'JetBrains Mono', monospace; font-weight: 700; line-height: 1; letter-spacing: -0.05em; }
# .node-center .timer-val.shift { color: #f1f5f9; }
# .node-center .timer-val.break { color: #f59e0b; }

# /* Node Content */
# .avatar { width: 60px; height: 60px; border-radius: 50%; background: #0b1120; border: 2px solid #334155; display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: 800; color: #94a3b8; margin-bottom: 12px; transition: all 0.3s; }
# .state-online .avatar { border-color: #10b981; color: #10b981; box-shadow: 0 0 15px rgba(16,185,129,0.3); }
# .state-break .avatar { border-color: #f59e0b; color: #f59e0b; box-shadow: 0 0 15px rgba(245,158,11,0.3); }

# .emp-name { font-size: 22px; font-weight: 800; color: #ffffff; text-align: center; line-height: 1.2; }
# .emp-ext { font-size: 12px; color: #94a3b8; font-family: 'JetBrains Mono', monospace; margin-top: 4px; }

# /* Stats */
# .stat-num { font-size: 36px; font-weight: 800; color: #ffffff; font-family: 'JetBrains Mono', monospace; line-height: 1; }
# .stat-lbl { font-size: 11px; color: #94a3b8; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 6px; }

# /* Queues */
# .queue-row { display: flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 700; margin-bottom: 6px; color: #64748b; transition: color 0.3s; }
# .queue-row:last-child { margin-bottom: 0; }
# .queue-dot { width: 8px; height: 8px; border-radius: 50%; background: #334155; transition: background 0.3s, box-shadow 0.3s; }

# .queue-row.active { color: #10b981; }
# .queue-row.active .queue-dot { background: #10b981; box-shadow: 0 0 8px #10b981; }
# .queue-row.away { color: #f59e0b; }
# .queue-row.away .queue-dot { background: #f59e0b; box-shadow: 0 0 8px #f59e0b; }
# .queue-row.break { color: #ef4444; }
# .queue-row.break .queue-dot { background: #ef4444; box-shadow: 0 0 8px #ef4444; }

# /* Buttons */
# .btn { width: 100%; padding: 12px; border-radius: 10px; font-size: 13px; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 6px; transition: all 0.2s; border: 1px solid transparent; margin-top: 8px; }
# .btn:active:not([disabled]) { transform: scale(0.96); }
# .btn[disabled] { opacity: 0.3; cursor: not-allowed; background: #0b1120 !important; color: #475569 !important; border-color: #1e293b !important; box-shadow: none !important; }

# .btn-in { background: rgba(16,185,129,0.1); color: #10b981; border-color: #10b981; }
# .btn-in:hover:not([disabled]) { background: #10b981; color: #0b1120; box-shadow: 0 0 15px rgba(16,185,129,0.4); }

# .btn-out { background: rgba(239,68,68,0.1); color: #ef4444; border-color: #ef4444; }
# .btn-out:hover:not([disabled]) { background: #ef4444; color: #ffffff; box-shadow: 0 0 15px rgba(239,68,68,0.4); }

# .btn-break { background: rgba(245,158,11,0.1); color: #f59e0b; border-color: #f59e0b; }
# .btn-break:hover:not([disabled]) { background: #f59e0b; color: #0b1120; box-shadow: 0 0 15px rgba(245,158,11,0.4); }

# .status-badge { padding: 6px 12px; border-radius: 999px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; background: #0b1120; color: #94a3b8; border: 1px solid #334155; margin-bottom: 12px; text-align: center; width: 100%; }
# .state-online .status-badge { background: rgba(16,185,129,0.1); color: #10b981; border-color: #10b981; }
# .state-break .status-badge { background: rgba(245,158,11,0.1); color: #f59e0b; border-color: #f59e0b; }

# .picker-select { width: 100%; padding: 10px; border-radius: 8px; background: #0b1120; border: 1px dashed #475569; color: #f1f5f9; font-size: 14px; outline: none; text-align: center; cursor: pointer; margin-bottom: 12px; }

# /* Mobile fallback */
# @media (max-width: 1100px) {
#   .octagon-container { width: 100%; height: auto; display: flex; flex-direction: column; gap: 16px; padding: 20px; }
#   .hud-lines { display: none; }
#   .node, .node-center { position: static; width: 100% !important; transform: none !important; margin: 0 auto; }
#   .node:hover { transform: none !important; }
#   .node-center { order: -1; margin-bottom: 20px; }
# }
# """

# AGENT_BODY = """
# <div class="octagon-container state-offline" id="hud">

#   <!-- SVG Octagon Connections -->
#   <svg class="hud-lines" viewBox="0 0 100 100" preserveAspectRatio="none">
#     <polygon points="50,12 76,22 88,50 76,78 50,88 24,78 12,50 24,22" />
#   </svg>

#   <!-- CENTER NODE: The Dark Status & Timer Box -->
#   <div class="node-center">
#     <div class="lbl">CURRENT STATUS</div>
#     <div class="status-val" id="status-val">—</div>
    
#     <div class="divider"></div>
    
#     <div class="timers-row">
#       <div class="timer-box">
#         <div class="timer-lbl">SHIFT TIME</div>
#         <div class="timer-val shift" id="shift-time">00:00:00</div>
#       </div>
#       <div class="timer-box">
#         <div class="timer-lbl">BREAK TIME</div>
#         <div class="timer-val break" id="break-time">00:00:00</div>
#       </div>
#     </div>
#   </div>

#   <!-- Node 1: Profile (Top) -->
#   <div class="node node-1">
#     <div id="picker-wrap" style="width:100%; display:none;">
#       <select id="agent-pick" class="picker-select"></select>
#     </div>
#     <div class="avatar" id="avatar">?</div>
#     <div class="emp-name" id="emp-name">—</div>
#     <div class="emp-ext" id="emp-ext">EXT —</div>
#   </div>

#   <!-- Node 2: Shift Stats (Top Right) -->
#   <div class="node node-2">
#     <div class="timer-lbl">SHIFT TIME</div>
#     <div class="timer-val" id="shift-time-top" style="color:#f1f5f9; font-size:26px;">00:00:00</div>
#   </div>

#   <!-- Node 3: Answered Stats (Right) -->
#   <div class="node node-3">
#     <div class="stat-num" id="calls-answered">0</div>
#     <div class="stat-lbl">Answered</div>
#   </div>

#   <!-- Node 4: Clock Actions (Bottom Right) -->
#   <div class="node node-4">
#     <div class="status-badge" id="status-badge">OFFLINE</div>
#     <button type="button" id="btn-clockin" class="btn btn-in" onclick="clockIn()">Clock In</button>
#     <button type="button" id="btn-clockout" class="btn btn-out" onclick="clockOut()">Clock Out</button>
#   </div>

#   <!-- Node 5: Break Actions (Bottom) -->
#   <div class="node node-5">
#     <div class="timer-lbl">BREAK TIME</div>
#     <div class="timer-val break" id="break-time-bottom" style="margin-bottom:8px; font-size:26px;">00:00:00</div>
#     <div style="display:flex; gap:8px; width:100%;">
#       <button type="button" id="btn-break" class="btn btn-break" onclick="startMyBreak()">Break</button>
#       <button type="button" id="btn-login" class="btn btn-in" onclick="logBackIn()">Log In</button>
#     </div>
#   </div>

#   <!-- Node 6: Made Stats (Bottom Left) -->
#   <div class="node node-6">
#     <div class="stat-num" id="calls-made">0</div>
#     <div class="stat-lbl">Made</div>
#   </div>

#   <!-- Node 7: My Queues (Left) -->
#   <div class="node node-7">
#     <div class="timer-lbl" style="margin-bottom:8px;">My Queues</div>
#     <div class="queue-row" id="q-french"><div class="queue-dot"></div> FRENCH</div>
#     <div class="queue-row" id="q-english"><div class="queue-dot"></div> ENGLISH</div>
#     <div class="queue-row" id="q-delivery"><div class="queue-dot"></div> DELIVERY</div>
#   </div>

#   <!-- Node 8: System Status (Top Left) -->
#   <div class="node node-8" style="border-color: transparent; background: transparent; box-shadow: none; backdrop-filter: none;">
#     <div style="font-size: 48px; filter: drop-shadow(0 0 15px rgba(255,255,255,0.2));" id="status-icon">🌙</div>
#     <div style="font-size: 13px; font-weight: 700; color: #94a3b8; margin-top:8px; text-align:center;" id="status-text">System Offline</div>
#   </div>

# </div>
# """

# AGENT_SCRIPT_TEMPLATE = r"""
# const SESSION_AGENT_ID = {agent_id};
# let myAgentId = SESSION_AGENT_ID || parseInt(localStorage.getItem('cc_agent_id') || '0', 10) || null;
# let pendingStatus = null;
# let overlayShownFor = null;

# async function api(path, body, method='POST'){
#   const r = await fetch(path, { method, credentials: 'include', headers: {'Content-Type':'application/json'},
#     body: body?JSON.stringify(body):undefined });
#   return r.json().catch(()=>null);
# }
# function ensureOverlay(){
#   let ov = document.getElementById('alert-overlay');
#   if (ov) return ov;
#   ov = document.createElement('div'); ov.id = 'alert-overlay'; ov.className = 'alert-overlay';
#   ov.innerHTML = `
#     <div class="inner"><div class="icon">⏰</div>
#       <div class="title" id="alert-overlay-title">Break is over</div>
#       <div class="msg" id="alert-overlay-msg">Your desk phone is ringing. Answer it, then tap OK below.</div>
#       <button class="btn-dismiss" id="alert-overlay-btn" onclick="acknowledgeBreakOver()">OK — I'm back</button>
#     </div>`;
#   document.body.appendChild(ov); return ov;
# }
# function showBreakOverlay(){
#   const ov = ensureOverlay(); ov.classList.add('show');
#   if (navigator.vibrate) navigator.vibrate([500, 200, 500, 200, 500]);
# }
# window.acknowledgeBreakOver = async () => {
#   const btn = document.getElementById('alert-overlay-btn');
#   if (btn) { btn.disabled = true; btn.textContent = 'Returning…'; }
#   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Login / Available'}); } catch (e) {}
#   if (btn) { btn.disabled = false; btn.textContent = "OK — I'm back"; }
#   const ov = document.getElementById('alert-overlay');
#   if (ov) ov.classList.remove('show');
#   overlayShownFor = null;
#   render();
# };
# window.handleBreakExpired = (msg) => {
#   if (msg.agent_id !== myAgentId) return;
#   if (overlayShownFor === String(msg.agent_id)) return;
#   overlayShownFor = String(msg.agent_id);
#   showBreakOverlay();
# };
# function me(){ return state.agents.find(a => a.id === myAgentId); }

# function renderNamePicker(){
#   const sel = document.getElementById('agent-pick');
#   const wrap = document.getElementById('picker-wrap');
#   if (SESSION_AGENT_ID) { wrap.style.display = 'none'; return; }
#   wrap.style.display = 'flex';
#   sel.innerHTML = '<option value="">— Select your name —</option>' +
#     state.agents.map(a=>`<option value="${a.id}" ${a.id===myAgentId?'selected':''}>${a.name} (${a.phone||''})</option>`).join('');
#   sel.onchange = () => {
#     myAgentId = parseInt(sel.value, 10) || null;
#     if (myAgentId) localStorage.setItem('cc_agent_id', myAgentId);
#     else localStorage.removeItem('cc_agent_id');
#     render();
#   };
# }

# function getInitials(name) {
#     if (!name) return '?';
#     const parts = name.replace(/[0-9]/g, '').replace(/"/g, '').trim().split(/\s+/);
#     if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
#     return parts[0] ? parts[0][0].toUpperCase() : '?';
# }

# function render(){
#   renderNamePicker();
#   const a = me();
#   const hud = document.getElementById('hud');
  
#   if (!a) {
#     document.getElementById('emp-name').textContent = "NO AGENT";
#     document.getElementById('emp-ext').textContent = "Select above";
#     document.getElementById('avatar').textContent = "?";
#     document.getElementById('status-val').textContent = "—";
#     document.getElementById('shift-time').textContent = "00:00:00";
#     document.getElementById('shift-time-top').textContent = "00:00:00";
#     document.getElementById('break-time').textContent = "00:00:00";
#     document.getElementById('break-time-bottom').textContent = "00:00:00";
#     hud.className = "octagon-container state-offline";
#     return;
#   }

#   const cleanName = a.name.replace(/^[0-9]+\s+/, '').replace(/"/g, '');
#   document.getElementById('emp-name').textContent = cleanName;
#   document.getElementById('emp-ext').textContent = `EXT ${a.phone||'—'}`;
#   document.getElementById('avatar').textContent = getInitials(cleanName);
  
#   const elapsed = (Date.now() - (state.lastUpdate || Date.now())) / 1000;
#   const isOffline = (a.status === 'Logout / Offline');
#   const onBreak = (a.status === 'Break / Lunch');
  
#   hud.className = 'octagon-container ' + (isOffline ? 'state-offline' : onBreak ? 'state-break' : 'state-online');
  
#   // --- FIX: Always show the saved accumulated time ---
#   let shiftSecs = a.shiftDurationSeconds || 0;
#   let breakSecs = a.totalBreakSeconds || 0;
  
#   // Only add elapsed time if they are actively working or on break
#   if (!isOffline && !onBreak) shiftSecs += elapsed;
#   if (onBreak) breakSecs += elapsed;
  
#   const sTime = fmtHMS(shiftSecs);
#   const bTime = fmtHMS(breakSecs);
  
#   document.getElementById('shift-time').textContent = sTime;
#   document.getElementById('shift-time-top').textContent = sTime;
#   document.getElementById('break-time').textContent = bTime;
#   document.getElementById('break-time-bottom').textContent = bTime;

#   // Status text logic
#   if (isOffline) {
#     document.getElementById('status-val').textContent = "—";
#     document.getElementById('status-badge').textContent = "OFFLINE";
#     document.getElementById('status-icon').textContent = "🌙";
#     document.getElementById('status-text').textContent = "System Offline";
#   } else {
#     document.getElementById('status-val').textContent = a.status;
#     document.getElementById('status-badge').textContent = a.status;
    
#     if (onBreak) {
#       document.getElementById('status-icon').textContent = "☕";
#       document.getElementById('status-text').textContent = "Currently on Break";
#     } else {
#       document.getElementById('status-icon').textContent = "⚡";
#       document.getElementById('status-text').textContent = "Actively on Duty";
#     }
#   }

#   // Render Queue Statuses
#   const qFrench = document.getElementById('q-french');
#   const qEnglish = document.getElementById('q-english');
#   const qDelivery = document.getElementById('q-delivery');

#   if (isOffline || onBreak) {
#     qFrench.className = 'queue-row break';
#     qEnglish.className = 'queue-row break';
#     qDelivery.className = 'queue-row break';
#   } else {
#     qFrench.className = `queue-row ${a.queues['French'] ? 'active' : 'away'}`;
#     qEnglish.className = `queue-row ${a.queues['English'] ? 'active' : 'away'}`;
#     qDelivery.className = `queue-row ${a.queues['Delivery Line'] ? 'active' : 'away'}`;
#   }

#   // Calculate Stats (Answered vs Made)
#   let answered = 0;
#   let made = 0;
#   (state.recentCalls || []).forEach(c => {
#     const dest = (c.destination || '').toLowerCase();
#     const src = (c.source || '').toLowerCase();
#     const nameLower = cleanName.toLowerCase();
#     const ext = a.phone;

#     if (c.direction === 'Inbound' && c.status === 'Answer') {
#       if (dest.includes(nameLower) || dest.includes(ext)) answered++;
#     } else if (c.direction === 'Outbound') {
#       if (src.includes(nameLower) || src.includes(ext)) made++;
#     }
#   });
#   document.getElementById('calls-answered').textContent = answered;
#   document.getElementById('calls-made').textContent = made;

#   // Button Logic
#   const btnIn = document.getElementById('btn-clockin');
#   const btnOut = document.getElementById('btn-clockout');
#   const btnBreak = document.getElementById('btn-break');
#   const btnLogin = document.getElementById('btn-login');
  
#   if (pendingStatus !== null) {
#     btnIn.disabled = true; btnOut.disabled = true; btnBreak.disabled = true; btnLogin.disabled = true;
#   } else {
#     btnIn.disabled = !isOffline;
#     btnOut.disabled = isOffline;
#     btnBreak.disabled = onBreak || isOffline;
#     btnLogin.disabled = !onBreak;
#   }

#   if (onBreak && a.breakNotified && overlayShownFor !== String(a.id)) {
#     overlayShownFor = String(a.id);
#     showBreakOverlay();
#   }
# }

# window.startMyBreak = async () => {
#   if (!myAgentId || pendingStatus !== null) return;
#   pendingStatus = 'Break / Lunch'; render();
#   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Break / Lunch'}); } catch (e) {}
#   finally { pendingStatus = null; }
#   render();
# };
# window.logBackIn = async () => {
#   if (!myAgentId || pendingStatus !== null) return;
#   await window.acknowledgeBreakOver();
# };
# window.clockIn = async () => {
#   if (!myAgentId || pendingStatus !== null) return;
#   pendingStatus = 'Login / Available'; render();
#   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Login / Available'}); } catch (e) {}
#   finally { pendingStatus = null; }
#   render();
# };
# window.clockOut = async () => {
#   if (!myAgentId || pendingStatus !== null) return;
#   pendingStatus = 'Logout / Offline'; render();
#   try { await api(`/api/agents/${myAgentId}/status`, {status: 'Logout / Offline'}); } catch (e) {}
#   finally { pendingStatus = null; }
#   render();
# };

# onUpdate(render);
# setInterval(render, 1000);
# document.addEventListener('DOMContentLoaded', render);
# """

# @router.get("/agent", response_class=HTMLResponse)
# def page_agent(request: Request):
#     sess = get_session(request)
#     if not sess: return RedirectResponse("/login", status_code=302)
    
#     if sess["role"] != "agent": 
#         return RedirectResponse(home_for_role(sess["role"]), status_code=302)
    
#     agent_id = sess.get("agent_id")
#     script = AGENT_SCRIPT_TEMPLATE.replace("{agent_id}", str(agent_id) if agent_id else "null")
    
#     return f"""<!doctype html>
# <html lang="en"><head>
# <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
# <title>Time Clock · Bundl Box</title>
# <style>{AGENT_CSS}</style>
# </head><body style="display:flex;flex-direction:column;min-height:100vh;">
# <header class="topbar">
#   <div class="topbar-left">
#     <div class="brand"><div class="brand-logo">BB</div><div class="brand-title">Bundl Box</div></div>
#     <nav class="top-nav">
#       <a href="/agent" class="active">Time Clock</a>
#     </nav>
#   </div>
#   <div style="display:flex; align-items:center; gap:20px;">
#     <select class="user-select" onchange="if(this.value)location.href=this.value">
#       <option>Agent</option>
#       <option value="/logout">Log out</option>
#     </select>
#     <div class="clock-block">
#       <div class="clock" id="clock">--:--:--</div>
#       <div class="clock-date" id="clock-date">—</div>
#     </div>
#   </div>
# </header>
# <main class="view">
# {AGENT_BODY}
# </main>
# <script>
# const STATUSES = {json.dumps(globals().get('STATUSES', []))}; const QUEUES = {json.dumps(globals().get('QUEUES', []))};
# const state = {{ agents: [], metrics: [], telicoConfigured: false, breakLimitSeconds: 1800, lastSync: null, lastUpdate: Date.now(), schedule: null, recentCalls: [] }};
# const listeners = [];
# function onUpdate(fn){{ listeners.push(fn); }}
# function notify(){{ for (const fn of listeners) fn(state); }}
# function startClock(){{ const t = document.getElementById('clock'); const d = document.getElementById('clock-date'); if (!t) return; const tick = () => {{ const n=new Date(); t.textContent=n.toLocaleTimeString('en-GB'); d.textContent=n.toLocaleDateString('en-GB',{{weekday:'long',day:'numeric',month:'short',year:'numeric'}}); }}; tick(); setInterval(tick,1000); }}
# function fmtHMS(sec){{ sec = Math.max(0, Math.floor(Number(sec) || 0)); const h = Math.floor(sec / 3600); const m = Math.floor((sec % 3600) / 60); const s = sec % 60; return String(h).padStart(2,'0') + ':' + String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0'); }}
# (function connectWS(){{ const proto = location.protocol === 'https:' ? 'wss' : 'ws'; const ws = new WebSocket(proto+'://'+location.host+'/ws'); ws.onclose = () => {{ setTimeout(connectWS, 2000); }}; ws.onmessage = (e) => {{ const msg = JSON.parse(e.data); if (msg.type === 'snapshot') {{ state.agents = msg.data.agents; state.metrics = msg.data.metrics; state.telicoConfigured = !!msg.data.telicoConfigured; state.lastSync = msg.data.lastSync || null; state.schedule = msg.data.schedule || null; state.recentCalls = msg.data.recentCalls || []; state.lastUpdate = Date.now(); notify(); }} else if (msg.type === 'break_expired') {{ if (typeof window.handleBreakExpired === 'function') window.handleBreakExpired(msg); }} }}; }})();
# startClock();
# {script}
# </script></body></html>"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from utils import get_session, home_for_role, ensure_data_fresh
from database import connect
import json
import re

router = APIRouter()

AGENT_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; background: #f3f4f6; color: #1f2937; font-family:'Space Grotesk',system-ui,sans-serif; font-size:14px; overflow: hidden; }
a { color:inherit; text-decoration:none; }
button { font-family:inherit; cursor:pointer; border:none; background:none; color:inherit; }
.mono { font-family:'JetBrains Mono',ui-monospace,monospace; }

/* HUD Background Grid */
body { position: relative; background: #f3f4f6; }
body::before { content: ''; position: fixed; inset: 0; background-image: linear-gradient(rgba(0,0,0,0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(0,0,0,0.04) 1px, transparent 1px); background-size: 40px 40px; pointer-events: none; z-index: 0; }

/* Topbar */
.topbar { position: relative; z-index: 10; display:flex; align-items:center; justify-content:space-between; gap:20px; padding:12px 24px; background:#ffffff; border-bottom:1px solid #e5e7eb; flex-shrink:0; }
.topbar-left { display:flex; align-items:center; gap:18px; }
.brand { display:flex; align-items:center; gap:10px; }
.brand-logo { width:32px; height:32px; border-radius:8px; background:#0891b2; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px; color:#ffffff; box-shadow: 0 0 15px rgba(6,182,212,0.5); }
.brand-title { font-weight:700; font-size:16px; color:#111827; letter-spacing: -0.02em; }
.top-nav { display:flex; gap:2px; }
.top-nav a { padding:8px 14px; font-size:14px; font-weight:600; color:#6b7280; border-radius:8px; transition:all .15s; }
.top-nav a:hover { color:#111827; }
.top-nav a.active { color:#111827; background:#e5e7eb; }

.user-select { padding:8px 12px; background:#f9fafb; border:1px solid #e5e7eb; border-radius:10px; font-size:13.5px; color:#111827; font-weight:600; cursor:pointer; outline: none; }
.clock-block { text-align:right; padding-left:10px; }
.clock { font-family:'JetBrains Mono',monospace; font-size:22px; font-weight:700; color:#111827; letter-spacing: -0.05em; text-shadow: none; }
.clock-date { color:#6b7280; font-size:12px; font-family:'JetBrains Mono',monospace; font-weight:600; }

/* Main Cockpit Layout */
.view { position: relative; z-index: 1; height: calc(100vh - 57px); overflow:auto; padding:24px; display: flex; justify-content: center; }
.cockpit-grid { width: 100%; max-width: 1500px; display: grid; grid-template-columns: 320px 1fr 320px; gap: 20px; align-items: start; }
@media (max-width: 1200px) { .cockpit-grid { grid-template-columns: 1fr; max-width: 600px; } .view { height: auto; overflow: visible; } }

/* Glass Panels */
.panel { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 20px; backdrop-filter: blur(12px); box-shadow: 0 8px 32px rgba(0,0,0,0.08); margin-bottom: 20px; position: relative; }
.panel-title { font-size: 11px; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 16px; display: flex; align-items: center; gap: 8px; }
.panel-title::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: #0891b2; box-shadow: 0 0 8px #0891b2; }

/* Left Column */
.stat-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(0,0,0,0.06); font-size: 13px; }
.stat-row:last-child { border-bottom: none; padding-bottom: 0; }
.stat-label { color: #6b7280; font-weight: 500; }
.stat-value { font-weight: 600; color: #111827; font-family: 'JetBrains Mono', monospace; }
.stat-value.green { color: #10b981; }
.stat-value.orange { color: #f59e0b; }
.stat-value.red { color: #ef4444; }
.stat-value.cyan { color: #0891b2; }

.queue-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(0,0,0,0.06); }
.queue-item:last-child { border-bottom: none; }
.q-left { display: flex; align-items: center; gap: 10px; }
.q-dot { width: 8px; height: 8px; border-radius: 50%; background: #d1d5db; }
.q-dot.active { background: #10b981; box-shadow: 0 0 8px #10b981; }
.q-name { font-weight: 600; font-size: 13px; color: #111827; }
.q-badge { padding: 2px 8px; border-radius: 4px; font-size: 10px; font-weight: 700; background: #e5e7eb; color: #6b7280; }
.q-badge.active { background: rgba(16,185,129,0.1); color: #10b981; }

/* Center Column */
.agent-profile { display: flex; align-items: center; gap: 16px; }
.avatar { width: 48px; height: 48px; border-radius: 12px; background: #ffffff; border: 1px solid #d1d5db; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 18px; color: #0891b2; }
.profile-info h2 { font-size: 18px; font-weight: 700; color: #111827; line-height: 1.2; }
.profile-info p { font-size: 12px; color: #6b7280; font-family: 'JetBrains Mono', monospace; margin-top: 2px; }

/* Central Big Action Button */
.center-action { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 40px 20px; min-height: 380px; }
.big-btn-wrap { position: relative; width: 220px; height: 220px; border-radius: 50%; display: flex; align-items: center; justify-content: center; cursor: pointer; transition: all 0.4s; }
.big-btn-svg { position: absolute; inset: 0; width: 100%; height: 100%; transform: rotate(-90deg); }
.big-btn-svg circle { fill: none; stroke-width: 6; stroke-linecap: round; }
.big-btn-svg .bg-circle { stroke: #e5e7eb; }
.big-btn-svg .progress-circle { stroke-dasharray: 691; stroke-dashoffset: 0; transition: stroke-dashoffset 1s linear, stroke 0.4s; }

.big-btn-inner { display: flex; flex-direction: column; align-items: center; gap: 12px; z-index: 2; }
.big-btn-icon { width: 48px; height: 48px; transition: all 0.3s; }
.big-btn-text { font-size: 18px; font-weight: 800; letter-spacing: 0.05em; color: #111827; text-transform: uppercase; }
.big-btn-sub { font-size: 11px; font-weight: 600; color: #6b7280; text-transform: uppercase; letter-spacing: 0.1em; }

.state-available .progress-circle { stroke: #10b981; filter: drop-shadow(0 0 10px rgba(16,185,129,0.5)); }
.state-available .big-btn-icon { color: #10b981; filter: drop-shadow(0 0 10px rgba(16,185,129,0.5)); }
.state-available .big-btn-text { color: #10b981; }

.state-break .progress-circle { stroke: #f59e0b; filter: drop-shadow(0 0 10px rgba(245,158,11,0.5)); }
.state-break .big-btn-icon { color: #f59e0b; filter: drop-shadow(0 0 10px rgba(245,158,11,0.5)); }
.state-break .big-btn-text { color: #f59e0b; }

.state-offline .progress-circle { stroke: #ef4444; filter: drop-shadow(0 0 10px rgba(239,68,68,0.5)); }
.state-offline .big-btn-icon { color: #ef4444; filter: drop-shadow(0 0 10px rgba(239,68,68,0.5)); }
.state-offline .big-btn-text { color: #ef4444; }

/* Status Pills */
.status-pills { display: flex; gap: 8px; margin-top: 32px; }
.pill-btn { padding: 8px 16px; border-radius: 20px; font-size: 12px; font-weight: 700; border: 1px solid #e5e7eb; background: #ffffff; color: #6b7280; transition: all 0.2s; }
.pill-btn:hover:not([disabled]) { border-color: #0891b2; color: #0891b2; }
.pill-btn[disabled] { opacity: 0.5; cursor: not-allowed; }
.pill-btn.active { background: rgba(8,145,178,0.08); border-color: #0891b2; color: #0891b2; }

/* Right Column */
.shift-clock { display: flex; align-items: center; gap: 20px; }
.shift-ring { width: 64px; height: 64px; border-radius: 50%; display: flex; align-items: center; justify-content: center; position: relative; }
.shift-ring svg { position: absolute; inset: 0; width: 100%; height: 100%; transform: rotate(-90deg); }
.shift-ring svg circle { fill: none; stroke-width: 4; stroke-linecap: round; }
.shift-ring .bg { stroke: #e5e7eb; }
.shift-ring .bar { stroke: #0891b2; stroke-dasharray: 188; stroke-dashoffset: 50; transition: stroke-dashoffset 1s linear; }
.shift-time-big { font-size: 28px; font-weight: 700; font-family: 'JetBrains Mono', monospace; color: #111827; line-height: 1; letter-spacing: -0.05em; }
.shift-label { font-size: 11px; color: #6b7280; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; margin-top: 4px; }

/* Progress Bars */
.progress-container { width: 100%; height: 6px; background: #e5e7eb; border-radius: 3px; overflow: hidden; margin-top: 12px; }
.progress-bar { height: 100%; border-radius: 3px; transition: width 0.3s; }
.progress-bar.break { background: #f59e0b; box-shadow: 0 0 10px rgba(245,158,11,0.5); }

/* Action Buttons Grid */
.action-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.btn-action { padding: 12px; border-radius: 8px; font-size: 12px; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 8px; border: 1px solid transparent; transition: all 0.2s; text-transform: uppercase; letter-spacing: 0.05em; }
.btn-action:active:not([disabled]) { transform: scale(0.97); }
.btn-action[disabled] { opacity: 0.3; cursor: not-allowed; border-color: #e5e7eb; background: transparent; color: #9ca3af; }

.btn-in { background: rgba(16,185,129,0.1); color: #10b981; border-color: #10b981; }
.btn-in:hover:not([disabled]) { background: #10b981; color: #060b13; box-shadow: 0 0 15px rgba(16,185,129,0.4); }

.btn-break { background: rgba(245,158,11,0.1); color: #f59e0b; border-color: #f59e0b; }
.btn-break:hover:not([disabled]) { background: #f59e0b; color: #060b13; box-shadow: 0 0 15px rgba(245,158,11,0.4); }

.btn-out { background: rgba(239,68,68,0.1); color: #ef4444; border-color: #ef4444; grid-column: span 2; }
.btn-out:hover:not([disabled]) { background: #ef4444; color: #ffffff; box-shadow: 0 0 15px rgba(239,68,68,0.4); }
.btn-admin { background: rgba(234,179,8,0.1); color: #eab308; border-color: #eab308; }
.btn-admin:hover:not([disabled]) { background: #eab308; color: #060b13; box-shadow: 0 0 15px rgba(234,179,8,0.4); }
.btn-outbound { background: rgba(168,85,247,0.1); color: #a855f7; border-color: #a855f7; }
.btn-outbound:hover:not([disabled]) { background: #a855f7; color: #ffffff; box-shadow: 0 0 15px rgba(168,85,247,0.4); }

/* Overlay */
.alert-overlay { position: fixed; inset: 0; z-index: 9999; background: rgba(243,244,246,0.92); display: none; align-items: center; justify-content: center; padding: 24px; text-align: center; backdrop-filter: blur(8px); }
.alert-overlay.show { display: flex; }
.alert-overlay .inner { max-width: 400px; width: 100%; background: #ffffff; border: 1px solid #f59e0b; border-radius: 20px; padding: 32px 24px; box-shadow: 0 0 50px rgba(245,158,11,0.2); }
.alert-overlay .icon { font-size: 48px; margin-bottom: 16px; }
.alert-overlay .title { font-size: 24px; font-weight: 800; color: #f59e0b; margin-bottom: 8px; }
.alert-overlay .msg { font-size: 14px; color: #6b7280; line-height: 1.5; margin-bottom: 24px; }
.alert-overlay .btn-dismiss { background: #f59e0b; color: #060b13; padding: 14px; border-radius: 8px; font-size: 16px; font-weight: 800; width: 100%; border: none; cursor: pointer; transition: all 0.2s; }
.alert-overlay .btn-dismiss:hover { background: #fbbf24; }

@media (prefers-color-scheme: dark) {
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { height: 100%; background: #060b13; color: #f1f5f9; font-family:'Space Grotesk',system-ui,sans-serif; font-size:14px; overflow: hidden; }
    a { color:inherit; text-decoration:none; }
    button { font-family:inherit; cursor:pointer; border:none; background:none; color:inherit; }
    .mono { font-family:'JetBrains Mono',ui-monospace,monospace; }

    /* HUD Background Grid */
    body { position: relative; background: radial-gradient(circle at 50% 0%, #0f172a 0%, #060b13 100%); }
    body::before { content: ''; position: fixed; inset: 0; background-image: linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px); background-size: 40px 40px; pointer-events: none; z-index: 0; }

    /* Topbar */
    .topbar { position: relative; z-index: 10; display:flex; align-items:center; justify-content:space-between; gap:20px; padding:12px 24px; background:#0b1120; border-bottom:1px solid #1e293b; flex-shrink:0; }
    .topbar-left { display:flex; align-items:center; gap:18px; }
    .brand { display:flex; align-items:center; gap:10px; }
    .brand-logo { width:32px; height:32px; border-radius:8px; background:#06b6d4; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px; color:#ffffff; box-shadow: 0 0 15px rgba(6,182,212,0.5); }
    .brand-title { font-weight:700; font-size:16px; color:#ffffff; letter-spacing: -0.02em; }
    .top-nav { display:flex; gap:2px; }
    .top-nav a { padding:8px 14px; font-size:14px; font-weight:600; color:#94a3b8; border-radius:8px; transition:all .15s; }
    .top-nav a:hover { color:#ffffff; }
    .top-nav a.active { color:#ffffff; background:#1e293b; }

    .user-select { padding:8px 12px; background:#060b13; border:1px solid #1e293b; border-radius:10px; font-size:13.5px; color:#f1f5f9; font-weight:600; cursor:pointer; outline: none; }
    .clock-block { text-align:right; padding-left:10px; }
    .clock { font-family:'JetBrains Mono',monospace; font-size:22px; font-weight:700; color:#ffffff; letter-spacing: -0.05em; text-shadow: 0 0 10px rgba(255,255,255,0.2); }
    .clock-date { color:#94a3b8; font-size:12px; font-family:'JetBrains Mono',monospace; font-weight:600; }

    /* Main Cockpit Layout */
    .view { position: relative; z-index: 1; height: calc(100vh - 57px); overflow:auto; padding:24px; display: flex; justify-content: center; }
    .cockpit-grid { width: 100%; max-width: 1500px; display: grid; grid-template-columns: 320px 1fr 320px; gap: 20px; align-items: start; }
    @media (max-width: 1200px) { .cockpit-grid { grid-template-columns: 1fr; max-width: 600px; } .view { height: auto; overflow: visible; } }

    /* Glass Panels */
    .panel { background: rgba(15, 23, 42, 0.6); border: 1px solid #1e293b; border-radius: 12px; padding: 20px; backdrop-filter: blur(12px); box-shadow: 0 8px 32px rgba(0,0,0,0.3); margin-bottom: 20px; position: relative; }
    .panel-title { font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 16px; display: flex; align-items: center; gap: 8px; }
    .panel-title::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: #06b6d4; box-shadow: 0 0 8px #06b6d4; }

    /* Left Column */
    .stat-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 13px; }
    .stat-row:last-child { border-bottom: none; padding-bottom: 0; }
    .stat-label { color: #94a3b8; font-weight: 500; }
    .stat-value { font-weight: 600; color: #f1f5f9; font-family: 'JetBrains Mono', monospace; }
    .stat-value.green { color: #10b981; text-shadow: 0 0 8px rgba(16,185,129,0.3); }
    .stat-value.orange { color: #f59e0b; }
    .stat-value.red { color: #ef4444; }
    .stat-value.cyan { color: #06b6d4; }

    .queue-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }
    .queue-item:last-child { border-bottom: none; }
    .q-left { display: flex; align-items: center; gap: 10px; }
    .q-dot { width: 8px; height: 8px; border-radius: 50%; background: #334155; }
    .q-dot.active { background: #10b981; box-shadow: 0 0 8px #10b981; }
    .q-name { font-weight: 600; font-size: 13px; color: #f1f5f9; }
    .q-badge { padding: 2px 8px; border-radius: 4px; font-size: 10px; font-weight: 700; background: #1e293b; color: #94a3b8; }
    .q-badge.active { background: rgba(16,185,129,0.1); color: #10b981; }

    /* Center Column */
    .agent-profile { display: flex; align-items: center; gap: 16px; }
    .avatar { width: 48px; height: 48px; border-radius: 12px; background: #0f172a; border: 1px solid #334155; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 18px; color: #06b6d4; }
    .profile-info h2 { font-size: 18px; font-weight: 700; color: #ffffff; line-height: 1.2; }
    .profile-info p { font-size: 12px; color: #94a3b8; font-family: 'JetBrains Mono', monospace; margin-top: 2px; }

    /* Central Big Action Button */
    .center-action { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 40px 20px; min-height: 380px; }
    .big-btn-wrap { position: relative; width: 220px; height: 220px; border-radius: 50%; display: flex; align-items: center; justify-content: center; cursor: pointer; transition: all 0.4s; }
    .big-btn-svg { position: absolute; inset: 0; width: 100%; height: 100%; transform: rotate(-90deg); }
    .big-btn-svg circle { fill: none; stroke-width: 6; stroke-linecap: round; }
    .big-btn-svg .bg-circle { stroke: #1e293b; }
    .big-btn-svg .progress-circle { stroke-dasharray: 691; stroke-dashoffset: 0; transition: stroke-dashoffset 1s linear, stroke 0.4s; }

    .big-btn-inner { display: flex; flex-direction: column; align-items: center; gap: 12px; z-index: 2; }
    .big-btn-icon { width: 48px; height: 48px; transition: all 0.3s; }
    .big-btn-text { font-size: 18px; font-weight: 800; letter-spacing: 0.05em; color: #ffffff; text-transform: uppercase; }
    .big-btn-sub { font-size: 11px; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.1em; }

    .state-available .progress-circle { stroke: #10b981; filter: drop-shadow(0 0 10px rgba(16,185,129,0.5)); }
    .state-available .big-btn-icon { color: #10b981; filter: drop-shadow(0 0 10px rgba(16,185,129,0.5)); }
    .state-available .big-btn-text { color: #10b981; }

    .state-break .progress-circle { stroke: #f59e0b; filter: drop-shadow(0 0 10px rgba(245,158,11,0.5)); }
    .state-break .big-btn-icon { color: #f59e0b; filter: drop-shadow(0 0 10px rgba(245,158,11,0.5)); }
    .state-break .big-btn-text { color: #f59e0b; }

    .state-offline .progress-circle { stroke: #ef4444; filter: drop-shadow(0 0 10px rgba(239,68,68,0.5)); }
    .state-offline .big-btn-icon { color: #ef4444; filter: drop-shadow(0 0 10px rgba(239,68,68,0.5)); }
    .state-offline .big-btn-text { color: #ef4444; }

    /* Status Pills */
    .status-pills { display: flex; gap: 8px; margin-top: 32px; }
    .pill-btn { padding: 8px 16px; border-radius: 20px; font-size: 12px; font-weight: 700; border: 1px solid #1e293b; background: #0b1120; color: #94a3b8; transition: all 0.2s; }
    .pill-btn:hover:not([disabled]) { border-color: #06b6d4; color: #06b6d4; }
    .pill-btn[disabled] { opacity: 0.5; cursor: not-allowed; }
    .pill-btn.active { background: rgba(6,182,212,0.1); border-color: #06b6d4; color: #06b6d4; }

    /* Right Column */
    .shift-clock { display: flex; align-items: center; gap: 20px; }
    .shift-ring { width: 64px; height: 64px; border-radius: 50%; display: flex; align-items: center; justify-content: center; position: relative; }
    .shift-ring svg { position: absolute; inset: 0; width: 100%; height: 100%; transform: rotate(-90deg); }
    .shift-ring svg circle { fill: none; stroke-width: 4; stroke-linecap: round; }
    .shift-ring .bg { stroke: #1e293b; }
    .shift-ring .bar { stroke: #06b6d4; stroke-dasharray: 188; stroke-dashoffset: 50; transition: stroke-dashoffset 1s linear; }
    .shift-time-big { font-size: 28px; font-weight: 700; font-family: 'JetBrains Mono', monospace; color: #ffffff; line-height: 1; letter-spacing: -0.05em; }
    .shift-label { font-size: 11px; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; margin-top: 4px; }

    /* Progress Bars */
    .progress-container { width: 100%; height: 6px; background: #1e293b; border-radius: 3px; overflow: hidden; margin-top: 12px; }
    .progress-bar { height: 100%; border-radius: 3px; transition: width 0.3s; }
    .progress-bar.break { background: #f59e0b; box-shadow: 0 0 10px rgba(245,158,11,0.5); }

    /* Action Buttons Grid */
    .action-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .btn-action { padding: 12px; border-radius: 8px; font-size: 12px; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 8px; border: 1px solid transparent; transition: all 0.2s; text-transform: uppercase; letter-spacing: 0.05em; }
    .btn-action:active:not([disabled]) { transform: scale(0.97); }
    .btn-action[disabled] { opacity: 0.3; cursor: not-allowed; border-color: #1e293b; background: transparent; color: #475569; }

    .btn-in { background: rgba(16,185,129,0.1); color: #10b981; border-color: #10b981; }
    .btn-in:hover:not([disabled]) { background: #10b981; color: #060b13; box-shadow: 0 0 15px rgba(16,185,129,0.4); }

    .btn-break { background: rgba(245,158,11,0.1); color: #f59e0b; border-color: #f59e0b; }
    .btn-break:hover:not([disabled]) { background: #f59e0b; color: #060b13; box-shadow: 0 0 15px rgba(245,158,11,0.4); }

    .btn-out { background: rgba(239,68,68,0.1); color: #ef4444; border-color: #ef4444; grid-column: span 2; }
    .btn-out:hover:not([disabled]) { background: #ef4444; color: #ffffff; box-shadow: 0 0 15px rgba(239,68,68,0.4); }
    .btn-admin { background: rgba(234,179,8,0.1); color: #eab308; border-color: #eab308; }
    .btn-admin:hover:not([disabled]) { background: #eab308; color: #060b13; box-shadow: 0 0 15px rgba(234,179,8,0.4); }
    .btn-outbound { background: rgba(168,85,247,0.1); color: #a855f7; border-color: #a855f7; }
    .btn-outbound:hover:not([disabled]) { background: #a855f7; color: #ffffff; box-shadow: 0 0 15px rgba(168,85,247,0.4); }

    /* Overlay */
    .alert-overlay { position: fixed; inset: 0; z-index: 9999; background: rgba(6, 11, 19, 0.9); display: none; align-items: center; justify-content: center; padding: 24px; text-align: center; backdrop-filter: blur(8px); }
    .alert-overlay.show { display: flex; }
    .alert-overlay .inner { max-width: 400px; width: 100%; background: #0f172a; border: 1px solid #f59e0b; border-radius: 20px; padding: 32px 24px; box-shadow: 0 0 50px rgba(245,158,11,0.2); }
    .alert-overlay .icon { font-size: 48px; margin-bottom: 16px; }
    .alert-overlay .title { font-size: 24px; font-weight: 800; color: #f59e0b; margin-bottom: 8px; }
    .alert-overlay .msg { font-size: 14px; color: #94a3b8; line-height: 1.5; margin-bottom: 24px; }
    .alert-overlay .btn-dismiss { background: #f59e0b; color: #060b13; padding: 14px; border-radius: 8px; font-size: 16px; font-weight: 800; width: 100%; border: none; cursor: pointer; transition: all 0.2s; }
    .alert-overlay .btn-dismiss:hover { background: #fbbf24; }
}
"""

AGENT_BODY = """
<div class="cockpit-grid">
  
  <!-- LEFT COLUMN -->
  <div class="col-left">
    
    <div class="panel">
      <div class="panel-title">System Health</div>
      <div class="stat-row">
        <span class="stat-label">Telico API</span>
        <span class="stat-value" id="sys-telico">Checking...</span>
      </div>
      <div class="stat-row">
        <span class="stat-label">Last Sync</span>
        <span class="stat-value" id="sys-sync">Waiting...</span>
      </div>
      <div class="stat-row">
        <span class="stat-label">Live Connection</span>
        <span class="stat-value" id="sys-ws">Disconnected</span>
      </div>
    </div>

    <div class="panel">
      <div class="panel-title">My Queues</div>
      <div class="queue-item">
        <div class="q-left"><div class="q-dot" id="q-dot-french"></div> <span class="q-name">French</span></div>
        <div class="q-badge" id="q-badge-french">INACTIVE</div>
      </div>
      <div class="queue-item">
        <div class="q-left"><div class="q-dot" id="q-dot-english"></div> <span class="q-name">English</span></div>
        <div class="q-badge" id="q-badge-english">INACTIVE</div>
      </div>
      <div class="queue-item">
        <div class="q-left"><div class="q-dot" id="q-dot-delivery"></div> <span class="q-name">Delivery</span></div>
        <div class="q-badge" id="q-badge-delivery">INACTIVE</div>
      </div>
    </div>

    <div class="panel">
      <div class="panel-title">Call Activity</div>
      <div class="stat-row">
        <span class="stat-label">Answered Today</span>
        <span class="stat-value cyan" id="stat-answered">0</span>
      </div>
      <div class="stat-row">
        <span class="stat-label">Made Today</span>
        <span class="stat-value cyan" id="stat-made">0</span>
      </div>
    </div>

  </div>

  <!-- CENTER COLUMN -->
  <div class="col-center">
    
    <div class="panel" style="padding: 16px 20px;">
      <div class="agent-profile">
        <div class="avatar" id="avatar">?</div>
        <div class="profile-info">
          <h2 id="emp-name">—</h2>
          <p id="emp-ext">EXT —</p>
        </div>
        <div style="margin-left: auto;">
          <select id="agent-pick" style="display:none; padding: 8px; border-radius: 6px; background: #0b1120; border: 1px solid #334155; color: white; outline: none;"></select>
        </div>
      </div>
    </div>

    <div class="panel center-action">
      
      <!-- The Progress Ring & Big Button -->
      <div class="big-btn-wrap state-offline" id="big-btn" onclick="handleBigClick()">
        <svg class="big-btn-svg" viewBox="0 0 240 240">
          <circle class="bg-circle" cx="120" cy="120" r="110"></circle>
          <circle class="progress-circle" cx="120" cy="120" r="110" id="big-ring"></circle>
        </svg>
        <div class="big-btn-inner">
          <svg class="big-btn-icon" id="big-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
             <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>
          </svg>
          <div class="big-btn-text" id="big-text">OFFLINE</div>
          <div class="big-btn-sub" id="big-sub">Not ready</div>
        </div>
      </div>

      <div class="status-pills">
        <button class="pill-btn" id="pill-available" onclick="setStatus('Login / Available')" disabled>Available</button>
        <button class="pill-btn" id="pill-break" onclick="setStatus('Break / Lunch')" disabled>15m Break</button>
        <button class="pill-btn" id="pill-admin" onclick="setStatus('Admin / Wrap Up')" disabled>Wrap-up</button>
      </div>
    </div>

    <div class="panel">
      <div class="panel-title">Break Tracker</div>
      <div style="display:flex; justify-content:space-between; align-items:flex-end; margin-bottom:4px;">
        <div class="shift-time-big" style="color:#f59e0b;" id="break-time-side">00:00:00</div>
        <div style="font-size:11px; color:#94a3b8; font-weight:600;" id="break-limit-text">used of 30m allowance</div>
      </div>
      <div class="progress-container">
        <div class="progress-bar break" id="break-progress" style="width: 0%;"></div>
      </div>
    </div>

  </div>

  <!-- RIGHT COLUMN -->
  <div class="col-right">
    
    <div class="panel">
      <div class="panel-title">Shift Clock</div>
      <div class="shift-clock">
        <div class="shift-ring">
          <svg viewBox="0 0 64 64">
            <circle class="bg" cx="32" cy="32" r="28"></circle>
            <circle class="bar" cx="32" cy="32" r="28" id="shift-ring-bar"></circle>
          </svg>
        </div>
        <div>
          <div class="shift-time-big" id="shift-time-side">00:00:00</div>
          <div class="shift-label">Total Today</div>
        </div>
      </div>
    </div>

    <div class="panel">
      <div class="panel-title">Attendance</div>
      <div class="action-grid">
        <button type="button" id="btn-clockin" class="btn-action btn-in" onclick="clockIn()" style="grid-column: span 2;">Clock In</button>
        <button type="button" id="btn-break" class="btn-action btn-break" onclick="startMyBreak()">Start Break</button>
        <button type="button" id="btn-login" class="btn-action btn-in" onclick="logBackIn()">Log In</button>
        <button type="button" id="btn-wrapup" class="btn-action btn-admin" onclick="setStatus('Admin / Wrap Up')">Wrap Up</button>
        <button type="button" id="btn-clockout" class="btn-action btn-out" onclick="clockOut()">Clock Out</button>
      </div>
    </div>

  </div>

</div>
"""

AGENT_SCRIPT_TEMPLATE = r"""
const SESSION_AGENT_ID = {agent_id};
let myAgentId = SESSION_AGENT_ID || parseInt(localStorage.getItem('cc_agent_id') || '0', 10) || null;
let pendingStatus = null;
let overlayShownFor = null;

async function api(path, body, method='POST'){
  const r = await fetch(path, { method, credentials: 'include', headers: {'Content-Type':'application/json'},
    body: body?JSON.stringify(body):undefined });
  return r.json().catch(()=>null);
}
function ensureOverlay(){
  let ov = document.getElementById('alert-overlay');
  if (ov) return ov;
  ov = document.createElement('div'); ov.id = 'alert-overlay'; ov.className = 'alert-overlay';
  ov.innerHTML = `
    <div class="inner"><div class="icon">⏰</div>
      <div class="title" id="alert-overlay-title">Break is over</div>
      <div class="msg" id="alert-overlay-msg">Your desk phone is ringing. Answer it, then tap OK below.</div>
      <button class="btn-dismiss" id="alert-overlay-btn" onclick="acknowledgeBreakOver()">OK — I'm back</button>
    </div>`;
  document.body.appendChild(ov); return ov;
}
function showBreakOverlay(){
  const ov = ensureOverlay(); ov.classList.add('show');
  if (navigator.vibrate) navigator.vibrate([500, 200, 500, 200, 500]);
  if ('Notification' in window && Notification.permission === 'granted') {
    try {
      new Notification('Break is over', { body: 'Your desk phone is ringing. Answer it, then tap OK in the app.', tag: 'cc-break-over', requireInteraction: true });
    } catch (e) {{}}
  }
}
window.acknowledgeBreakOver = async () => {
  const btn = document.getElementById('alert-overlay-btn');
  if (btn) { btn.disabled = true; btn.textContent = 'Returning…'; }
  try { await api(`/api/agents/${myAgentId}/status`, {status: 'Login / Available'}); } catch (e) {}
  if (btn) { btn.disabled = false; btn.textContent = "OK — I'm back"; }
  const ov = document.getElementById('alert-overlay');
  if (ov) ov.classList.remove('show');
  overlayShownFor = null;
  render();
};
window.handleBreakExpired = (msg) => {
  if (msg.agent_id !== myAgentId) return;
  if (overlayShownFor === String(msg.agent_id)) return;
  overlayShownFor = String(msg.agent_id);
  showBreakOverlay();
};
function me(){ return state.agents.find(a => a.id === myAgentId); }

function renderNamePicker(){
  const sel = document.getElementById('agent-pick');
  if (SESSION_AGENT_ID) { sel.style.display = 'none'; return; }
  sel.style.display = 'block';
  sel.innerHTML = '<option value="">— Select —</option>' +
    state.agents.map(a=>`<option value="${a.id}" ${a.id===myAgentId?'selected':''}>${a.name.split('"')[1] || a.name}</option>`).join('');
  sel.onchange = () => {
    myAgentId = parseInt(sel.value, 10) || null;
    if (myAgentId) localStorage.setItem('cc_agent_id', myAgentId);
    else localStorage.removeItem('cc_agent_id');
    render();
  };
}

function getInitials(name) {
    if (!name) return '?';
    const parts = name.replace(/[0-9]/g, '').replace(/"/g, '').trim().split(/\s+/);
    if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
    return parts[0] ? parts[0][0].toUpperCase() : '?';
}

function render(){
  renderNamePicker();
  const a = me();
  
  // --- REAL SYSTEM HEALTH TELEMETRY ---
  
  // 1. Telico API
  const telicoEl = document.getElementById('sys-telico');
  if (state.telicoConfigured) {
    telicoEl.textContent = "Online";
    telicoEl.className = 'stat-value green';
  } else {
    telicoEl.textContent = "Offline";
    telicoEl.className = 'stat-value red';
  }

  // 2. Last Sync
  const syncEl = document.getElementById('sys-sync');
  if (state.lastSync && state.lastSync.at) {
    const d = new Date(state.lastSync.at);
    syncEl.textContent = d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    syncEl.className = 'stat-value ' + (state.lastSync.ok ? 'green' : 'orange');
  } else {
    syncEl.textContent = "Pending...";
    syncEl.className = 'stat-value orange';
  }

  // 3. WebSocket Live Connection
  const wsEl = document.getElementById('sys-ws');
  const isLive = (Date.now() - state.lastUpdate) < 15000; // If updated in last 15 secs
  if (isLive) {
    wsEl.textContent = "Connected";
    wsEl.className = 'stat-value green';
  } else {
    wsEl.textContent = "Disconnected";
    wsEl.className = 'stat-value red';
  }

  if (!a) {
    // Keep the name/extension the server rendered into the page, so the
    // header stays correct even when the live snapshot has no matching
    // agent yet (Vercel cold start / re-synced agent ids).
    if (typeof SESSION_AGENT_NAME !== 'undefined' && SESSION_AGENT_NAME) {
      document.getElementById('emp-name').textContent = SESSION_AGENT_NAME;
      document.getElementById('emp-ext').textContent = 'EXT ' + (SESSION_AGENT_PHONE || '—');
      document.getElementById('avatar').textContent = SESSION_AGENT_INITIALS;
      return;
    }
    document.getElementById('emp-name').textContent = "NO AGENT";
    document.getElementById('emp-ext').textContent = "Select above";
    document.getElementById('avatar').textContent = "?";
    return;
  }

  const cleanName = a.name.replace(/^[0-9]+\s+/, '').replace(/"/g, '').trim();
  document.getElementById('emp-name').textContent = cleanName;
  document.getElementById('emp-ext').textContent = `EXT ${a.phone||'—'}`;
  document.getElementById('avatar').textContent = getInitials(cleanName);
  
  const elapsed = (Date.now() - (state.lastUpdate || Date.now())) / 1000;
  const isOffline = (a.status === 'Logout / Offline');
  const onBreak = (a.status === 'Break / Lunch');
  
  // Timers
  let shiftSecs = a.shiftDurationSeconds || 0;
  let breakSecs = a.totalBreakSeconds || 0;
  
  if (!isOffline && !onBreak) shiftSecs += elapsed;
  if (onBreak) breakSecs += elapsed;
  
  document.getElementById('shift-time-side').textContent = fmtHMS(shiftSecs);
  document.getElementById('break-time-side').textContent = fmtHMS(breakSecs);
  
  // Shift Progress Ring (Assuming 8 hour shift = 28800s)
  const shiftPct = Math.min(1, shiftSecs / 28800);
  const shiftCircumference = 2 * Math.PI * 28; // r=28
  document.getElementById('shift-ring-bar').style.strokeDashoffset = shiftCircumference - (shiftPct * shiftCircumference);

  // Break Progress Bar
  const limit = state.breakLimitSeconds || 1800;
  const pct = Math.min(100, (breakSecs / limit) * 100);
  document.getElementById('break-progress').style.width = pct + '%';
  document.getElementById('break-limit-text').textContent = `used of ${Math.floor(limit/60)}m allowance`;

  // Big Button Logic
  const bigBtn = document.getElementById('big-btn');
  const bigIcon = document.getElementById('big-icon');
  const bigText = document.getElementById('big-text');
  const bigSub = document.getElementById('big-sub');
  
  bigBtn.className = 'big-btn-wrap ' + (isOffline ? 'state-offline' : onBreak ? 'state-break' : 'state-available');
  
  if (isOffline) {
    bigIcon.innerHTML = `<path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm0 18a8 8 0 1 1 8-8 8 8 0 0 1-8 8z"/><path d="M12 6a6 6 0 1 0 6 6 6 6 0 0 0-6-6z" opacity="0.5"/>`;
    bigText.textContent = "OFFLINE";
    bigSub.textContent = "Not ready";
  } else if (onBreak) {
    bigIcon.innerHTML = `<path d="M18 8h1a4 4 0 0 1 0 8h-1"></path><path d="M2 8h16v9a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V8z"></path><line x1="6" y1="1" x2="6" y2="4"></line><line x1="10" y1="1" x2="10" y2="4"></line><line x1="14" y1="1" x2="14" y2="4"></line>`;
    bigText.textContent = "ON BREAK";
    bigSub.textContent = "Away from desk";
  } else {
    bigIcon.innerHTML = `<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>`;
    bigText.textContent = "READY";
    bigSub.textContent = "Available for calls";
  }

  // Queues
  ['French', 'English', 'Delivery'].forEach(q => {
    const key = q === 'Delivery' ? 'Delivery Line' : q;
    const isActive = a.queues[key];
    document.getElementById(`q-dot-${q.toLowerCase()}`).className = 'q-dot ' + (isActive ? 'active' : '');
    const badge = document.getElementById(`q-badge-${q.toLowerCase()}`);
    badge.className = 'q-badge ' + (isActive ? 'active' : '');
    badge.textContent = isActive ? 'ACTIVE' : 'INACTIVE';
  });

  // Stats
  let answered = 0;
  let made = 0;
  const extStr = String(a.phone || '');
  const nameLower = cleanName.toLowerCase();
  const codeMatch = a.name.match(/^(\d+)\s+/);
  const codeStr = codeMatch ? codeMatch[1] : '';
  const isMine = (v) => {
    const s = (v || '').toLowerCase();
    if (!s) return false;
    if (extStr && s.includes(extStr)) return true;
    if (nameLower && s.includes(nameLower)) return true;
    if (codeStr && (s.startsWith(codeStr + ' ') || s.includes(' ' + codeStr + ' ') || s.startsWith(codeStr + '"'))) return true;
    return false;
  };
  (state.recentCalls || []).forEach(c => {
    const dir = String(c.direction || '').toLowerCase();
    const st = String(c.status || '').toLowerCase();
    if (dir === 'inbound' && st === 'answer' && (isMine(c.destination) || isMine(c.source))) answered++;
    if (dir === 'outbound' && (isMine(c.source) || isMine(c.destination))) made++;
  });
  document.getElementById('stat-answered').textContent = answered;
  document.getElementById('stat-made').textContent = made;

  // Buttons
  const btnIn = document.getElementById('btn-clockin');
  const btnOut = document.getElementById('btn-clockout');
  const btnBreak = document.getElementById('btn-break');
  const btnLogin = document.getElementById('btn-login');
  
  // Pills
  const pillAvail = document.getElementById('pill-available');
  const pillBreak = document.getElementById('pill-break');
  const pillAdmin = document.getElementById('pill-admin');
  const btnWrapup = document.getElementById('btn-wrapup');

  if (pendingStatus !== null) {
    [btnIn, btnOut, btnBreak, btnLogin, pillAvail, pillBreak, pillAdmin, btnWrapup].forEach(b => b.disabled = true);
  } else {
    btnIn.disabled = !isOffline;
    btnOut.disabled = isOffline;
    btnBreak.disabled = onBreak || isOffline;
    btnLogin.disabled = !onBreak;
    btnWrapup.disabled = isOffline || a.status === 'Admin / Wrap Up';
    
    // Pills logic
    pillAvail.disabled = isOffline || (!onBreak && a.status === 'Login / Available');
    pillBreak.disabled = isOffline || onBreak;
    pillAdmin.disabled = isOffline || a.status === 'Admin / Wrap Up';
    
    pillAvail.className = 'pill-btn ' + (a.status === 'Login / Available' ? 'active' : '');
    pillBreak.className = 'pill-btn ' + (onBreak ? 'active' : '');
    pillAdmin.className = 'pill-btn ' + (a.status === 'Admin / Wrap Up' ? 'active' : '');
  }

  if (onBreak && a.breakNotified && overlayShownFor !== String(a.id)) {
    overlayShownFor = String(a.id);
    showBreakOverlay();
  }
}

// UI Handlers
window.handleBigClick = () => {
  const a = me();
  if (!a) return;
  if (a.status === 'Logout / Offline') clockIn();
  else if (a.status === 'Break / Lunch') logBackIn();
  else clockOut(); // Prompt to end shift
};
window.startMyBreak = async () => {
  if (!myAgentId || pendingStatus !== null) return;
  pendingStatus = 'Break / Lunch'; render();
  try { await api(`/api/agents/${myAgentId}/status`, {status: 'Break / Lunch'}); } catch (e) {{}}
  finally { pendingStatus = null; }
  render();
};

window.setStatus = async (status) => {
  if (!myAgentId || pendingStatus !== null) return;
  pendingStatus = status; render();
  try { await api(`/api/agents/${myAgentId}/status`, {status: status}); } catch (e) {}
  finally { pendingStatus = null; }
  render();
};
window.logBackIn = async () => {
  if (!myAgentId || pendingStatus !== null) return;
  await window.acknowledgeBreakOver();
};
window.clockIn = async () => {
  if (!myAgentId || pendingStatus !== null) return;
  pendingStatus = 'Login / Available'; render();
  try { await api(`/api/agents/${myAgentId}/status`, {status: 'Login / Available'}); } catch (e) {{}}
  finally { pendingStatus = null; }
  render();
};
window.clockOut = async () => {
  if (!myAgentId || pendingStatus !== null) return;
  pendingStatus = 'Logout / Offline'; render();
  try { await api(`/api/agents/${myAgentId}/status`, {status: 'Logout / Offline'}); } catch (e) {{}}
  finally { pendingStatus = null; }
  render();
};
window.startMyBreak = () => setStatus('Break / Lunch');
window.logBackIn = () => setStatus('Login / Available');
window.clockIn = () => setStatus('Login / Available');
window.clockOut = () => setStatus('Logout / Offline');

onUpdate(render);
setInterval(render, 1000);
document.addEventListener('DOMContentLoaded', render);
"""

@router.get("/agent", response_class=HTMLResponse)
def page_agent(request: Request):
    sess = get_session(request)
    if not sess: return RedirectResponse("/login", status_code=302)
    
    if sess["role"] != "agent": 
        return RedirectResponse(home_for_role(sess["role"]), status_code=302)
    
    agent_id = sess.get("agent_id")
    # Server-render the agent's name + extension into the page, so the
    # cockpit shows them immediately instead of waiting for the live
    # snapshot (which can be slow or fail on a Vercel cold start).
    agent_name = ""
    agent_phone = ""
    if agent_id:
        try:
            ensure_data_fresh()
            c = connect()
            row = c.execute("SELECT name, phone FROM agents WHERE id=?", (agent_id,)).fetchone()
            if row:
                agent_name = re.sub(r"^[0-9]+\s+", "", row["name"] or "").replace('"', "").strip()
                agent_phone = row["phone"] or ""
        except Exception:
            agent_name = ""
            agent_phone = ""
    agent_initials = "?"
    if agent_name:
        _parts = re.sub(r"[0-9]", "", agent_name).replace('"', "").strip().split()
        if len(_parts) >= 2:
            agent_initials = (_parts[0][0] + _parts[1][0]).upper()
        elif _parts:
            agent_initials = _parts[0][0].upper()
    body = AGENT_BODY
    if agent_name:
        body = body.replace('<div class="avatar" id="avatar">?</div>', '<div class="avatar" id="avatar">' + agent_initials + '</div>', 1)
        body = body.replace('<h2 id="emp-name">—</h2>', '<h2 id="emp-name">' + agent_name + '</h2>', 1)
        body = body.replace('<p id="emp-ext">EXT —</p>', '<p id="emp-ext">EXT ' + (agent_phone or "—") + '</p>', 1)
    script = AGENT_SCRIPT_TEMPLATE.replace("{agent_id}", str(agent_id) if agent_id else "null")
    script = script.replace(
        "const SESSION_AGENT_ID = " + (str(agent_id) if agent_id else "null") + ";",
        "const SESSION_AGENT_ID = " + (str(agent_id) if agent_id else "null") + ";\n"
        "const SESSION_AGENT_NAME = " + json.dumps(agent_name) + ";\n"
        "const SESSION_AGENT_PHONE = " + json.dumps(agent_phone) + ";\n"
        "const SESSION_AGENT_INITIALS = " + json.dumps(agent_initials) + ";",
        1,
    )
    
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Agent Cockpit · Bundl Box</title>
<style>{AGENT_CSS}</style>
</head><body style="display:flex;flex-direction:column;min-height:100vh;">
<header class="topbar">
  <div class="topbar-left">
    <div class="brand"><div class="brand-logo">BB</div><div class="brand-title">Bundl Box</div></div>
    <nav class="top-nav">
      <a href="/agent" class="active">Agent Cockpit</a>
      <a href="/help">Help</a>
    </nav>
  </div>
  <div style="display:flex; align-items:center; gap:20px;">
    <select class="user-select" onchange="if(this.value)location.href=this.value">
      <option>Agent</option>
      <option value="/logout">Log out</option>
    </select>
    <div class="clock-block">
      <div class="clock" id="clock">--:--:--</div>
      <div class="clock-date" id="clock-date">—</div>
    </div>
  </div>
</header>
<main class="view">
{body}
</main>
<script>
const STATUSES = {json.dumps(globals().get('STATUSES', []))}; const QUEUES = {json.dumps(globals().get('QUEUES', []))};
const state = {{ agents: [], metrics: [], telicoConfigured: false, breakLimitSeconds: 1800, lastSync: null, lastUpdate: Date.now(), schedule: null, recentCalls: [] }};
const listeners = [];
function onUpdate(fn){{ listeners.push(fn); }}
function notify(){{ for (const fn of listeners) fn(state); }}
function startClock(){{ const t = document.getElementById('clock'); const d = document.getElementById('clock-date'); if (!t) return; const tick = () => {{ const n=new Date(); t.textContent=n.toLocaleTimeString('en-GB'); d.textContent=n.toLocaleDateString('en-GB',{{weekday:'long',day:'numeric',month:'short',year:'numeric'}}); }}; tick(); setInterval(tick,1000); }}
function fmtHMS(sec){{ sec = Math.max(0, Math.floor(Number(sec) || 0)); const h = Math.floor(sec / 3600); const m = Math.floor((sec % 3600) / 60); const s = sec % 60; return String(h).padStart(2,'0') + ':' + String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0'); }}
function fmtHHMM(iso){{ if (!iso) return '--:--'; const d = new Date(iso); return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'); }}
(function connectWS(){{ const proto = location.protocol === 'https:' ? 'wss' : 'ws'; const ws = new WebSocket(proto+'://'+location.host+'/ws'); ws.onclose = () => {{ setTimeout(connectWS, 2000); }}; ws.onmessage = (e) => {{ const msg = JSON.parse(e.data); if (msg.type === 'snapshot') {{ state.agents = msg.data.agents; state.metrics = msg.data.metrics; state.telicoConfigured = !!msg.data.telicoConfigured; state.lastSync = msg.data.lastSync || null; state.schedule = msg.data.schedule || null; state.recentCalls = msg.data.recentCalls || []; state.breakLimitSeconds = msg.data.breakLimitSeconds || 1800; state.lastUpdate = Date.now(); notify(); }} else if (msg.type === 'break_expired') {{ if (typeof window.handleBreakExpired === 'function') window.handleBreakExpired(msg); }} }}; }})();
// Vercel: serverless cannot hold a WebSocket, so poll /api/snapshot too.
setInterval(async () => {{ try {{ const r = await fetch('/api/snapshot', {{credentials:'include'}}); if (!r.ok) return; const d = await r.json(); state.agents = d.agents; state.metrics = d.metrics; state.telicoConfigured = !!d.telicoConfigured; state.lastSync = d.lastSync || null; state.schedule = d.schedule || null; state.recentCalls = d.recentCalls || []; state.lastUpdate = Date.now(); notify(); }} catch (e) {{}} }}, 5000);

startClock();
{script}
</script></body></html>"""
