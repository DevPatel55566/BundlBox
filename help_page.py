from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from utils import get_session

router = APIRouter()

HELP_CSS = """
html, body { height: 100%; background: #f3f4f6; color: #1f2937; font-family:'Space Grotesk',system-ui,sans-serif; font-size:15px; }
* { box-sizing: border-box; margin: 0; padding: 0; }
a { color:inherit; text-decoration:none; }
.topbar { display:flex; align-items:center; justify-content:space-between; gap:20px; padding:10px 20px; background:#ffffff; border-bottom:1px solid #e5e7eb; flex-shrink:0; }
.topbar-left { display:flex; align-items:center; gap:24px; }
.brand { display:flex; align-items:center; gap:10px; }
.brand-logo { width:32px; height:32px; border-radius:8px; background:#111827; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:12px; color:#ffffff; }
.brand-title { font-weight:600; font-size:16px; color:#111827; }
.top-nav { display:flex; gap:4px; }
.top-nav a { padding:8px 14px; font-size:14px; font-weight:500; color:#6b7280; border-radius:8px; transition:all .15s; }
.top-nav a:hover { color:#111827; }
.top-nav a.active { color:#111827; background:#f3f4f6; }
.user-select { padding:7px 12px; background:#f9fafb; border:1px solid #d1d5db; border-radius:10px; font-size:13.5px; color:#111827; }
.view { padding:28px 24px 48px; max-width:920px; margin:0 auto; }
h1 { font-size:26px; font-weight:800; color:#111827; margin-bottom:6px; }
.intro { color:#6b7280; font-size:15px; margin-bottom:24px; }
.card { background:#ffffff; border:1px solid #e5e7eb; border-radius:14px; padding:20px 22px; margin-bottom:16px; }
.card h2 { font-size:18px; font-weight:700; color:#111827; margin-bottom:10px; }
.card p, .card li { font-size:14.5px; line-height:1.6; color:#374151; }
.card ul { padding-left:20px; margin:8px 0; }
.card li { margin-bottom:8px; }
.card li b { color:#111827; }
.note { background:#eff6ff; border:1px solid #bfdbfe; border-radius:10px; padding:12px 14px; font-size:14px; color:#1e40af; margin-top:12px; line-height:1.6; }
"""

HELP_BODY = """
<header class="topbar">
  <div class="topbar-left">
    <div class="brand"><div class="brand-logo">BB</div><div class="brand-title">Bundl Box</div></div>
    <nav class="top-nav">
      <a href="/wallboard">Wallboard</a>
      <a href="/manager">Manager</a>
      __AGENT_LINK__
      <a href="/call-history">Call History</a>
      <a href="/sms">SMS</a>
      <a href="/help" class="active">Help</a>
    </nav>
  </div>
  <div style="display:flex; align-items:center; gap:20px;">
    <select class="user-select" onchange="if(this.value)location.href=this.value">
      <option>__ROLE__</option>
      <option value="/logout">Log out</option>
    </select>
  </div>
</header>
<main class="view">
  <h1>Help</h1>
  <p class="intro">This page explains, in plain language, how to use the Bundl Box wallboard: changing your status, pulling reports, and finding your way around.</p>

  <div class="card">
    <h2>Changing your own status (Agent View)</h2>
    <p>On the Agent View page, use the buttons at the top of your panel to change your status. Your status decides whether inbound calls can reach you. The buttons are:</p>
    <ul>
      <li><b>Clock In - Login / Available.</b> You are logged in and ready to take calls. You are in your queues (English, French, and Delivery), and inbound calls can reach you. Use this at the start of your shift, and to come back from a break.</li>
      <li><b>Start Break - Break / Lunch.</b> You are on a break. You leave all of your queues, so no inbound calls reach you. Your shift clock pauses while you are on break, and it starts again when you log back in.</li>
      <li><b>Log Back In - Login / Available.</b> Use this after a break to come back to taking calls. Your queues come back exactly as they were before your break.</li>
      <li><b>Wrap Up - Admin / Wrap Up.</b> You are doing admin or wrap-up work after a call. You leave all of your queues, so no inbound calls reach you. Your shift clock keeps counting, because this is still work time.</li>
      <li><b>Outbound - Outbound.</b> You are making outbound calls. You leave all of your queues, so no inbound calls reach you. Your shift clock keeps counting.</li>
      <li><b>Clock Out - Logout / Offline.</b> You are logged out for the day. You leave all of your queues.</li>
    </ul>
    <div class="note">When you are on Break / Lunch, Admin / Wrap Up, Outbound, or Logout / Offline, you are unavailable: you are out of every queue, so no inbound calls reach you. Only Login / Available puts you back in your queues.</div>
  </div>
  <div class="card">
    <h2>Changing an agent's status (Manager Desk)</h2>
    <p>On the Manager Desk page, find the agent in the Agents list and use the status dropdown beside their name. Choose the new status from the list. The same rules apply as above: Break / Lunch, Admin / Wrap Up, Outbound, and Logout / Offline all take the agent out of every queue, and only Login / Available puts them back in.</p>
  </div>

  <div class="card">
    <h2>Status report (Manager Desk)</h2>
    <p>Managers can see how long each agent spent in each status, for payroll and performance management.</p>
    <ul>
      <li>On the Manager Desk page, find the <b>Status report</b> section.</li>
      <li>Pick a start date and an end date, then click <b>Load report</b>.</li>
      <li>You will see a table for each agent, showing every status change: when the agent entered the status, when they left it, and how long they spent in it. A totals row shows the total time in each status.</li>
      <li>To save the report as a spreadsheet, click <b>Download CSV</b>. The file has one row per status segment, with the agent, status, entry time, exit time, and duration in seconds.</li>
    </ul>
  </div>

  <div class="card">
    <h2>Call reports (Manager Desk)</h2>
    <p>On the Manager Desk page, find the <b>Call Reports</b> section. Pick a start date and an end date, then load the report to see a table of calls per agent for that range.</p>
  </div>

  <div class="card">
    <h2>Finding your way around</h2>
    <ul>
      <li><b>Wallboard</b> - the live view of the queues: who is waiting and who is available.</li>
      <li><b>Manager</b> - the Manager Desk: agents, statuses, queues, reports, and hours.</li>
      <li><b>Agent View</b> - your own status, queues, and shift.</li>
      <li><b>Call History</b> - a list of past calls.</li>
      <li><b>SMS</b> - text messages.</li>
      <li><b>Help</b> - this page.</li>
    </ul>
  </div>
</main>
"""

@router.get("/help", response_class=HTMLResponse)
def page_help(request: Request):
    sess = get_session(request)
    if not sess:
        return RedirectResponse("/login", status_code=303)
    role = str(sess.get("role") or "Account").title()
    agent_link = '<a href="/agent-view">Agent View</a>' if sess.get("role") == "manager" else '<a href="/agent">Agent View</a>'
    body = HELP_BODY.replace("__ROLE__", role).replace("__AGENT_LINK__", agent_link)
    return HTMLResponse(
        "<!doctype html><html><head><meta charset='utf-8'><title>Help - Bundl Box</title>"
        f"<style>{HELP_CSS}</style></head><body>{body}</body></html>"
    )
