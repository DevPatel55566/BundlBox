# import asyncio
# import json
# import secrets
# import time
# import os
# from datetime import datetime, timedelta
# from fastapi import Request, WebSocket
# from pydantic import BaseModel
# import telico_client
# from database import connect, now_local, now_iso, today_str, TZ

# QUEUES = ["French", "English", "Delivery Line"]
# QUEUE_COL = {"French": "french", "English": "english", "Delivery Line": "delivery"}
# STATUSES = ["Login / Available", "Logout / Offline", "Admin / Wrap Up", "Break / Lunch", "Outbound"]

# BREAK_LIMIT_SECONDS = 30 * 60
# ANSWER_WATCH_SECONDS = int(os.getenv("ANSWER_WATCH_SECONDS", "20"))
# ANSWER_POLL_INTERVAL = float(os.getenv("ANSWER_POLL_INTERVAL", "0.25"))
# ANSWER_FALLBACK_ACK = os.getenv("ANSWER_FALLBACK_ACK", "0") == "1"
# CALL_ON_BREAK_EXPIRY = os.getenv("CALL_ON_BREAK_EXPIRY", "1") == "1"

# _sessions: dict[str, dict] = {}
# SESSION_TTL = 12 * 3600
# _pending_toggles: dict[tuple[int, str], float] = {}
# _last_sync: dict = {"at": None, "ok": False, "queues": {}, "phones": [], "recent_calls": []}

# class Hub:
#     def __init__(self):
#         self.clients: set[WebSocket] = set()
#         self.lock = asyncio.Lock()
#     async def join(self, ws):
#         async with self.lock: self.clients.add(ws)
#     async def leave(self, ws):
#         async with self.lock: self.clients.discard(ws)
#     async def broadcast(self, msg):
#         text = json.dumps(msg)
#         async with self.lock:
#             dead = []
#             for ws in self.clients:
#                 try: await ws.send_text(text)
#                 except Exception: dead.append(ws)
#             for ws in dead: self.clients.discard(ws)

# hub = Hub()

# class StatusBody(BaseModel): status: str
# class QueueBody(BaseModel): on: bool
# class MassBody(BaseModel): queues: list[str]; on: bool
# class ScheduleBody(BaseModel): data: dict

# def make_session(role, agent_id=None):
#     tok = secrets.token_urlsafe(32)
#     _sessions[tok] = {"role": role, "agent_id": agent_id, "created": time.time()}
#     return tok

# def get_session(request: Request):
#     tok = request.cookies.get("cc_session")
#     if not tok: return None
#     s = _sessions.get(tok)
#     if not s: return None
#     if time.time() - s["created"] > SESSION_TTL:
#         _sessions.pop(tok, None); return None
#     return s

# def drop_session(request: Request):
#     tok = request.cookies.get("cc_session")
#     if tok: _sessions.pop(tok, None)

# def home_for_role(role):
#     if role == "manager": return "/manager"
#     if role == "wallboard": return "/wallboard"
#     if role == "agent": return "/agent"
#     return "/login"

# def _set_queue_flag(agent_id: int, queue: str, on: bool):
#     c = connect()
#     col = QUEUE_COL[queue]
#     row = c.execute(f"SELECT {col} FROM agents WHERE id=?", (agent_id,)).fetchone()
#     old = bool(row[col]) if row else False
#     new = bool(on)
#     if old == new: return
#     c.execute(f"UPDATE agents SET {col}=? WHERE id=?", (int(new), agent_id))
#     c.execute("INSERT INTO queue_events (agent_id, queue, joined, at) VALUES (?,?,?,?)", (agent_id, queue, int(new), now_iso()))
#     c.commit()

# def _is_pending(agent_id: int, queue: str) -> bool:
#     key = (agent_id, queue)
#     ts = _pending_toggles.get(key)
#     if ts is None: return False
#     if time.time() - ts > 30:
#         _pending_toggles.pop(key, None); return False
#     return True

# def _queue_seconds(agent_id: int) -> dict:
#     c = connect()
#     out = {q: 0 for q in QUEUES}
#     open_ts: dict[str, datetime] = {}
#     for r in c.execute("SELECT queue, joined, at FROM queue_events WHERE agent_id=? ORDER BY id", (agent_id,)):
#         q = r["queue"]
#         if q not in QUEUES: continue
#         at = datetime.fromisoformat(r["at"])
#         if r["joined"] == 1:
#             open_ts.setdefault(q, at)
#         else:
#             if q in open_ts:
#                 out[q] += int((at - open_ts[q]).total_seconds())
#                 del open_ts[q]
#     now = now_local()
#     for q, ts in open_ts.items():
#         out[q] += int((now - ts).total_seconds())
#     return out

# def _calls_answered_today(queue: str) -> dict:
#     c = connect()
#     row = c.execute("SELECT * FROM calls_answered WHERE date=? AND queue=?", (today_str(), queue)).fetchone()
#     if not row: return {"count": 0, "missed": 0, "attempts": 0, "outbound_answered": 0, "outbound_attempts": 0, "talk_secs": 0, "hold_secs": 0, "outbound_talk_secs": 0}
#     return dict(row)

# def _status_seconds(agent_id):
#     c = connect()
#     start_today = now_local().replace(hour=0, minute=0, second=0, microsecond=0)
#     end_today = start_today + timedelta(days=1)
#     out = {}
#     for r in c.execute("SELECT status,started_at,ended_at FROM status_events WHERE agent_id=?", (agent_id,)):
#         start = datetime.fromisoformat(r["started_at"])
#         end = datetime.fromisoformat(r["ended_at"]) if r["ended_at"] else now_local()
#         start = max(start, start_today)
#         end = min(end, end_today)
#         if start >= end: continue
#         dur = int((end - start).total_seconds())
#         out[r["status"]] = out.get(r["status"], 0) + dur
#     return out

# def _get_login_logout_times(agent_id: int):
#     c = connect()
#     start_today = now_local().replace(hour=0, minute=0, second=0, microsecond=0)
#     end_today = start_today + timedelta(days=1)
    
#     status_row = c.execute("SELECT status, shift_start FROM agents WHERE id=?", (agent_id,)).fetchone()
#     current_status = status_row["status"] if status_row else "Logout / Offline"
#     shift_start = status_row["shift_start"] if status_row else None
    
#     login_time = "—"
#     if shift_start:
#         dt = datetime.fromisoformat(shift_start)
#         if dt >= start_today:
#             login_time = dt.strftime("%I:%M %p").lstrip("0")

#     logout_time = "—"
#     if current_status == "Logout / Offline":
#         logout_row = c.execute(
#             "SELECT started_at FROM status_events WHERE agent_id=? AND status='Logout / Offline' AND started_at >= ? AND started_at < ? ORDER BY started_at DESC LIMIT 1",
#             (agent_id, start_today.isoformat(), end_today.isoformat())
#         ).fetchone()
#         if logout_row:
#             dt = datetime.fromisoformat(logout_row["started_at"])
#             logout_time = dt.strftime("%I:%M %p").lstrip("0")
    
#     return login_time, logout_time

# def agent_dict(row):
#     try: phone = row["phone"] or ""
#     except: phone = ""
#     try: saved = row["break_saved_queues"] or ""
#     except: saved = ""
#     try: notified = int(row["break_notified"] or 0)
#     except: notified = 0

#     status = row["status"]
#     shift_start = row["shift_start"]
    
#     # FIX: Calculate shift duration up to the moment they log out or go on break
#     if not shift_start:
#         shift_duration = 0
#     else:
#         start = datetime.fromisoformat(shift_start)
#         if status == "Logout / Offline" or status == "Break / Lunch":
#             end_time = datetime.fromisoformat(row["status_since"])
#         else:
#             end_time = now_local()
            
#         today_midnight = end_time.replace(hour=0, minute=0, second=0, microsecond=0)
#         if start < today_midnight: start = today_midnight
#         if start < end_time: shift_duration = int((end_time - start).total_seconds())
#         else: shift_duration = 0

#     total_break_seconds = _status_seconds(row["id"]).get("Break / Lunch", 0)
#     login_time, logout_time = _get_login_logout_times(row["id"])

#     return {
#         "id": row["id"], "name": row["name"], "phone": phone,
#         "status": status, 
#         "statusSince": row["status_since"],
#         "shiftStart": shift_start,
#         "shiftDurationSeconds": shift_duration, # <--- ADDED THIS LINE BACK
#         "totalBreakSeconds": total_break_seconds,
#         "onBreak": status == "Break / Lunch",
#         "breakNotified": bool(notified),
#         "breakSavedQueues": [q for q in saved.split(",") if q in QUEUES],
#         "loginTime": login_time,
#         "logoutTime": logout_time,
#         "queues": {
#             "French": bool(row["french"]),
#             "English": bool(row["english"]),
#             "Delivery Line": bool(row["delivery"]),
#         },
#     }

# def metric_dict(row):
#     stats = _calls_answered_today(row["queue"])
#     stats["queue"] = row["queue"]
#     stats["waiting"] = row["waiting"]
#     stats["longestWaitSeconds"] = row["longest_wait_seconds"]
#     stats["queue_id"] = telico_client.QUEUE_IDS.get(row["queue"], 0)
#     return stats

# def snapshot_full():
#     c = connect()
#     sched_row = c.execute("SELECT data FROM schedule WHERE id=1").fetchone()
#     sched_data = json.loads(sched_row["data"]) if sched_row else {}
    
#     ls_rows = c.execute("SELECT * FROM line_stats WHERE date=?", (today_str(),)).fetchall()
#     line_stats = {r["line"]: {"attempts": r["attempts"], "answered": r["answered"], "talk": r["talk_secs"]} for r in ls_rows}
    
#     return {
#         "agents": [agent_dict(r) for r in c.execute("SELECT * FROM agents ORDER BY name")],
#         "metrics": [metric_dict(r) for r in c.execute("SELECT * FROM queue_metrics")],
#         "telicoConfigured": telico_client.is_configured(),
#         "breakLimitSeconds": BREAK_LIMIT_SECONDS,
#         "lastSync": _last_sync,
#         "schedule": sched_data,
#         "lineStats": line_stats,
#         "recentCalls": _last_sync.get("recent_calls", [])
#     }

# def apply_status(agent_id, new_status):
#     c = connect()
#     row = c.execute("SELECT status, shift_start FROM agents WHERE id=?", (agent_id,)).fetchone()
#     if not row: return
#     old_status = row["status"]
#     ts = now_iso()
#     c.execute("UPDATE status_events SET ended_at=? WHERE agent_id=? AND ended_at IS NULL", (ts, agent_id))
#     c.execute("INSERT INTO status_events (agent_id, status, started_at) VALUES (?,?,?)", (agent_id, new_status, ts))
    
#     if old_status == "Logout / Offline" and new_status != "Logout / Offline":
#         # Update shift_start so the new login time overrides the old one
#         c.execute("UPDATE agents SET status=?, status_since=?, shift_start=? WHERE id=?", (new_status, ts, ts, agent_id))
#     else:
#         c.execute("UPDATE agents SET status=?, status_since=? WHERE id=?", (new_status, ts, agent_id))
#     c.commit()

# async def _update_agent_status(agent_id: int, new: str, actor: str = "System"):
#     c = connect()
#     row = c.execute("SELECT * FROM agents WHERE id=?", (agent_id,)).fetchone()
#     if not row: return {"ok": False, "reason": "agent not found"}
    
#     prev = row["status"]
#     if prev == new: return {"ok": True}

#     if new == "Break / Lunch" and prev != "Break / Lunch":
#         current = [q for q in QUEUES if row[QUEUE_COL[q]]]
#         c.execute("UPDATE agents SET break_saved_queues=?, break_notified=0 WHERE id=?", (",".join(current), agent_id))
#         c.commit()
#         apply_status(agent_id, "Break / Lunch")
#         for q_name in current:
#             _pending_toggles[(agent_id, q_name)] = time.time()
#             _set_queue_flag(agent_id, q_name, False)
#             asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], False))
#         c.commit()
#         return {"ok": True}

#     if prev == "Break / Lunch" and new != "Break / Lunch":
#         break_start = datetime.fromisoformat(row["status_since"])
#         now = now_local()
#         break_duration = now - break_start
#         old_shift_start = datetime.fromisoformat(row["shift_start"])
#         new_shift_start = old_shift_start + break_duration
#         c.execute("UPDATE agents SET shift_start=? WHERE id=?", (new_shift_start.isoformat(), agent_id))
#         c.commit()

#         try: saved_str = row["break_saved_queues"] or ""
#         except: saved_str = ""
        
#         c.execute("UPDATE agents SET break_saved_queues='', break_notified=0 WHERE id=?", (agent_id,))
#         c.commit()

#         if new == "Logout / Offline":
#             apply_status(agent_id, "Logout / Offline")
#             for q_name in QUEUES:
#                 if row[QUEUE_COL[q_name]]:
#                     _pending_toggles[(agent_id, q_name)] = time.time()
#                     _set_queue_flag(agent_id, q_name, False)
#                     asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], False))
#             c.commit()
#         else:
#             to_restore = [q for q in saved_str.split(",") if q in QUEUES]
#             for q_name in to_restore:
#                 _pending_toggles[(agent_id, q_name)] = time.time()
#                 _set_queue_flag(agent_id, q_name, True)
#                 asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], True))
#             apply_status(agent_id, new)
#         return {"ok": True}

#     if new == "Logout / Offline" and prev != "Logout / Offline":
#         for q_name in QUEUES:
#             if row[QUEUE_COL[q_name]]:
#                 _pending_toggles[(agent_id, q_name)] = time.time()
#                 _set_queue_flag(agent_id, q_name, False)
#                 asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], False))
#         c.commit()

#     if new == "Login / Available" and prev == "Logout / Offline":
#         for q_name in QUEUES:
#             if not row[QUEUE_COL[q_name]]:
#                 _pending_toggles[(agent_id, q_name)] = time.time()
#                 _set_queue_flag(agent_id, q_name, True)
#                 asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], True))
#         c.commit()

#     apply_status(agent_id, new)
#     return {"ok": True}

# async def _fire_call(phone: str, name: str, agent_id: int | None = None):
#     try:
#         r = await asyncio.to_thread(telico_client.call_extension, phone)
#     except Exception as e: pass

#     if agent_id is None: return
#     asyncio.create_task(_watch_for_answer(agent_id, name, phone))

# async def _watch_for_answer(agent_id: int, agent_name: str, phone: str):
#     deadline = time.time() + ANSWER_WATCH_SECONDS
#     while time.time() < deadline:
#         await asyncio.sleep(ANSWER_POLL_INTERVAL)
#         c = connect()
#         row = c.execute("SELECT status FROM agents WHERE id=?", (agent_id,)).fetchone()
#         if not row or row["status"] != "Break / Lunch": return
#         try:
#             info = await asyncio.to_thread(telico_client.fetch_lines_activity, phone)
#             if info.get("answered") is True:
#                 await _update_agent_status(agent_id, "Login / Available", actor="Auto (call answered)")
#                 await hub.broadcast({"type": "snapshot", "data": snapshot_full()})
#                 return
#         except Exception: continue

#     if ANSWER_FALLBACK_ACK:
#         await _update_agent_status(agent_id, "Login / Available", actor="Auto (fallback timeout)")
#         await hub.broadcast({"type": "snapshot", "data": snapshot_full()})

# def _apply_telico_snapshot(snap):
#     global _last_sync
#     if not snap.get("ok"):
#         _last_sync = {"at": now_iso(), "ok": False, "queues": {}, "phones": [], "recent_calls": []}
#         return
#     c = connect()
#     now = now_local()
    
#     for p in snap.get("phones", []):
#         row = c.execute("SELECT * FROM agents WHERE phone=?", (p["extension"],)).fetchone()
#         if row is None:
#             c.execute("INSERT INTO agents (name, phone, status, status_since, shift_start, french, english, delivery) VALUES (?,?,?,?,?,0,0,0)", (p["name"], p["extension"], "Logout / Offline", now.isoformat(), (now - timedelta(hours=1)).isoformat()))
#             c.execute("INSERT INTO status_events (agent_id, status, started_at) SELECT id, ?, ? FROM agents WHERE phone=?", ("Logout / Offline", now.isoformat(), p["extension"]))
#         elif row["name"] != p["name"]:
#             c.execute("UPDATE agents SET name=? WHERE phone=?", (p["name"], p["extension"]))

#     on_break_ids = {r["id"] for r in c.execute("SELECT id FROM agents WHERE status='Break / Lunch'")}

#     queue_log = {}
#     for q_name, q_data in snap.get("queues", {}).items():
#         telico_members = {m["extension"]: m["available"] for m in q_data.get("members", [])}
        
#         for r in c.execute("SELECT id, phone FROM agents WHERE phone != ''"):
#             arow_id = r["id"]
#             arow_phone = r["phone"]
            
#             if arow_id in on_break_ids: continue
#             if _is_pending(arow_id, q_name): continue

#             if arow_phone in telico_members:
#                 is_avail = telico_members[arow_phone]
#                 _set_queue_flag(arow_id, q_name, is_avail)
#             else:
#                 _set_queue_flag(arow_id, q_name, False)

#         db_available = []
#         for r in c.execute("SELECT * FROM agents WHERE phone != ''"):
#             if r[QUEUE_COL[q_name]] and r["id"] not in on_break_ids:
#                 db_available.append({"extension": r["phone"], "name": r["name"]})

#         w = q_data["waiting"]; lw = q_data["longest_wait_seconds"]
#         c.execute("UPDATE queue_metrics SET waiting=?, longest_wait_seconds=? WHERE queue=?", (w, lw, q_name))
#         queue_log[q_name] = {
#             "waiting": w, "members": len(q_data.get("members", [])),
#             "available_count": len(db_available),
#             "available_names": [a["name"] for a in db_available],
#             "available_agents": db_available,
#             "member_names": [m["name"] for m in q_data.get("members", [])],
#         }
        
#     cdr = snap.get("cdr", {})
#     for q_name, q_stats in cdr.items():
#         c.execute(
#             "INSERT INTO calls_answered (date, queue, count, missed, attempts, outbound_answered, outbound_attempts, talk_secs, hold_secs, outbound_talk_secs) "
#             "VALUES (?,?,?,?,?,?,?,?,?,?) "
#             "ON CONFLICT(date, queue) DO UPDATE SET count=?, missed=?, attempts=?, outbound_answered=?, outbound_attempts=?, talk_secs=?, hold_secs=?, outbound_talk_secs=?",
#             (today_str(), q_name, q_stats["answered"], q_stats["missed"], q_stats["attempts"], q_stats["outbound_answered"], q_stats["outbound_attempts"], q_stats["talk_secs"], q_stats["hold_secs"], q_stats["outbound_talk_secs"],
#              q_stats["answered"], q_stats["missed"], q_stats["attempts"], q_stats["outbound_answered"], q_stats["outbound_attempts"], q_stats["talk_secs"], q_stats["hold_secs"], q_stats["outbound_talk_secs"])
#         )
        
#     line_stats = snap.get("line_stats", {})
#     for line, stats in line_stats.items():
#         c.execute(
#             "INSERT INTO line_stats (date, line, attempts, answered, talk_secs) VALUES (?,?,?,?,?) "
#             "ON CONFLICT(date, line) DO UPDATE SET attempts=?, answered=?, talk_secs=?",
#             (today_str(), line, stats["attempts"], stats["answered"], stats["talk"],
#              stats["attempts"], stats["answered"], stats["talk"])
#         )
        
#     recent_calls = snap.get("recent_calls", [])
        
#     c.commit()
#     _last_sync = {"at": now_iso(), "ok": True, "queues": queue_log, "phones": len(snap.get("phones", [])), "recent_calls": recent_calls}

# async def telico_sync_loop():
#     while True:
#         await asyncio.sleep(15)
#         if not telico_client.is_configured(): continue
#         try:
#             snap = await asyncio.to_thread(telico_client.fetch_all)
#             _apply_telico_snapshot(snap)
#             await hub.broadcast({"type": "snapshot", "data": snapshot_full()})
#         except Exception as e:
#             pass

# async def break_expiry_loop():
#     while True:
#         await asyncio.sleep(10)
#         now = now_local()
#         c = connect()
#         try: rows = c.execute("SELECT * FROM agents WHERE status='Break / Lunch' AND break_notified=0").fetchall()
#         except: continue
        
#         for row in rows:
#             try: since = datetime.fromisoformat(row["status_since"])
#             except: continue
#             if (now - since).total_seconds() < BREAK_LIMIT_SECONDS: continue
#             cur = c.execute("UPDATE agents SET break_notified=1 WHERE id=? AND break_notified=0 AND status='Break / Lunch'", (row["id"],))
#             if cur.rowcount == 0: continue
#             c.commit()
#             if CALL_ON_BREAK_EXPIRY and row["phone"]:
#                 asyncio.create_task(_fire_call(row["phone"], row["name"], row["id"]))
#             await hub.broadcast({"type": "break_expired", "agent_id": row["id"], "agent_name": row["name"]})
#             await hub.broadcast({"type": "snapshot", "data": snapshot_full()})

import asyncio
import base64
import hashlib
import hmac
import json
import logging
import secrets
import threading
import time
import os
from datetime import datetime, timedelta
from fastapi import Request, WebSocket
from pydantic import BaseModel
import telico_client
from database import connect, now_local, now_iso, today_str, TZ

QUEUES = ["French", "English", "Delivery Line"]
QUEUE_COL = {"French": "french", "English": "english", "Delivery Line": "delivery"}
STATUSES = ["Login / Available", "Logout / Offline", "Admin / Wrap Up", "Break / Lunch", "Outbound"]

# Statuses in which an agent must not receive inbound calls. Entering one
# of these takes the agent out of every queue (local flags + Telico) and
# saves their queues; returning to Login / Available restores them. Only
# Break pauses the shift clock and sets break_notified - Admin / Wrap Up
# and Outbound are still on-shift work time.
QUEUE_PAUSED_STATUSES = {"Break / Lunch", "Admin / Wrap Up", "Outbound"}
log = logging.getLogger("app")

BREAK_LIMIT_SECONDS = 30 * 60
ANSWER_WATCH_SECONDS = int(os.getenv("ANSWER_WATCH_SECONDS", "20"))
ANSWER_POLL_INTERVAL = float(os.getenv("ANSWER_POLL_INTERVAL", "0.25"))
ANSWER_FALLBACK_ACK = os.getenv("ANSWER_FALLBACK_ACK", "0") == "1"
CALL_ON_BREAK_EXPIRY = os.getenv("CALL_ON_BREAK_EXPIRY", "1") == "1"

SESSION_TTL = 12 * 3600
# Sessions must be stateless on Vercel: each serverless instance has its own
# memory, so an in-memory session dict would randomly log users out.
# Tokens are now HMAC-signed (role | agent_id | created). Set SESSION_SECRET
# in Vercel env vars to a long random value; the default is only for local dev.
_SESSION_SECRET = os.getenv("SESSION_SECRET", "bundlbox-dev-secret-change-me")


def _session_sign(payload: str) -> str:
    return hmac.new(_SESSION_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()[:32]
_pending_toggles: dict[tuple[int, str], float] = {}
_last_sync: dict = {"at": None, "ok": False, "queues": {}, "phones": [], "recent_calls": []}

class Hub:
    def __init__(self):
        self.clients: set[WebSocket] = set()
        self.lock = asyncio.Lock()
    async def join(self, ws):
        async with self.lock: self.clients.add(ws)
    async def leave(self, ws):
        async with self.lock: self.clients.discard(ws)
    async def broadcast(self, msg):
        text = json.dumps(msg)
        async with self.lock:
            dead = []
            for ws in self.clients:
                try: await ws.send_text(text)
                except Exception: dead.append(ws)
            for ws in dead: self.clients.discard(ws)

hub = Hub()

class StatusBody(BaseModel): status: str
class QueueBody(BaseModel): on: bool
class MassBody(BaseModel): queues: list[str]; on: bool
class ScheduleBody(BaseModel): data: dict

def make_session(role, agent_id=None):
    payload = f"{role}|{agent_id or ''}|{int(time.time())}"
    b64 = base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")
    return f"{b64}.{_session_sign(payload)}"

def get_session(request: Request):
    tok = request.cookies.get("cc_session")
    if not tok: return None
    try:
        b64, sig = tok.rsplit(".", 1)
        payload = base64.urlsafe_b64decode(b64 + "=" * (-len(b64) % 4)).decode()
        if not hmac.compare_digest(sig, _session_sign(payload)): return None
        role, agent_id_s, created_s = payload.split("|")
        if time.time() - int(created_s) > SESSION_TTL: return None
        return {"role": role, "agent_id": int(agent_id_s) if agent_id_s else None, "created": int(created_s)}
    except Exception:
        return None

def drop_session(request: Request):
    # Stateless sessions: nothing server-side to drop; the cookie is cleared
    # by the /logout handler.
    return None

def home_for_role(role):
    if role == "manager": return "/manager"
    if role == "wallboard": return "/wallboard"
    if role == "agent": return "/agent"
    return "/login"

def _set_queue_flag(agent_id: int, queue: str, on: bool):
    c = connect()
    col = QUEUE_COL[queue]
    row = c.execute(f"SELECT {col} FROM agents WHERE id=?", (agent_id,)).fetchone()
    old = bool(row[col]) if row else False
    new = bool(on)
    if old == new: return
    c.execute(f"UPDATE agents SET {col}=? WHERE id=?", (int(new), agent_id))
    c.execute("INSERT INTO queue_events (agent_id, queue, joined, at) VALUES (?,?,?,?)", (agent_id, queue, int(new), now_iso()))
    c.commit()

def _is_pending(agent_id: int, queue: str) -> bool:
    key = (agent_id, queue)
    ts = _pending_toggles.get(key)
    if ts is None: return False
    if time.time() - ts > 30:
        _pending_toggles.pop(key, None); return False
    return True


def _naive_dt(value):
    """Parse an ISO timestamp, convert it to Toronto time if it carries
    a timezone, and drop the timezone, so it compares safely with the
    app's naive Toronto datetimes. Supabase timestamps carry a timezone
    ("...+00", UTC); stripping it without converting shows 5:34 PM for a
    12:34 PM Toronto time. """
    dt = datetime.fromisoformat(str(value))
    if dt.tzinfo is not None:
        dt = dt.astimezone(TZ)
    return dt.replace(tzinfo=None)


def _queue_seconds(agent_id: int) -> dict:
    c = connect()
    out = {q: 0 for q in QUEUES}
    open_ts: dict[str, datetime] = {}
    for r in c.execute("SELECT queue, joined, at FROM queue_events WHERE agent_id=? ORDER BY id", (agent_id,)):
        q = r["queue"]
        if q not in QUEUES: continue
        at = _naive_dt(r["at"])
        if r["joined"] == 1:
            open_ts.setdefault(q, at)
        else:
            if q in open_ts:
                out[q] += int((at - open_ts[q]).total_seconds())
                del open_ts[q]
    now = now_local()
    for q, ts in open_ts.items():
        out[q] += int((now - ts).total_seconds())
    return out

def _calls_answered_today(queue: str) -> dict:
    c = connect()
    row = c.execute("SELECT * FROM calls_answered WHERE date=? AND queue=?", (today_str(), queue)).fetchone()
    if not row: return {"count": 0, "missed": 0, "attempts": 0, "outbound_answered": 0, "outbound_attempts": 0, "talk_secs": 0, "hold_secs": 0, "outbound_talk_secs": 0}
    return dict(row)

def _status_seconds(agent_id):
    c = connect()
    start_today = now_local().replace(hour=0, minute=0, second=0, microsecond=0)
    end_today = start_today + timedelta(days=1)
    out = {}
    for r in c.execute("SELECT status,started_at,ended_at FROM status_events WHERE agent_id=?", (agent_id,)):
        start = _naive_dt(r["started_at"])
        end = _naive_dt(r["ended_at"]) if r["ended_at"] else now_local()
        start = max(start, start_today)
        end = min(end, end_today)
        if start >= end: continue
        dur = int((end - start).total_seconds())
        out[r["status"]] = out.get(r["status"], 0) + dur
    return out



def status_report_segments(agent_id: int, start: str, end: str):
    # Status segments for one agent over the inclusive date range
    # start..end (YYYY-MM-DD), clipped to that range. An open segment
    # (ended_at NULL) runs to now. Returns (segments, totals): a segment is
    # a dict with status, entered_at, exited_at, duration_seconds and open,
    # and totals maps each status to its seconds inside the range. The
    # entered and exited times are the actual event times; only the
    # duration is clipped to the range.
    start_day = datetime.fromisoformat(start).replace(hour=0, minute=0, second=0, microsecond=0)
    end_day = datetime.fromisoformat(end).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    now = now_local()
    c = connect()
    segments = []
    totals = {}
    for r in c.execute(
        "SELECT status, started_at, ended_at FROM status_events "
        "WHERE agent_id=? AND started_at < ? AND (ended_at IS NULL OR ended_at >= ?) "
        "ORDER BY started_at",
        (agent_id, end_day.isoformat(), start_day.isoformat()),
    ):
        entered = _naive_dt(r["started_at"])
        open_seg = r["ended_at"] is None

        # A logged-out agent is not "in" a status. An open Logout /
        # Offline event would render as "Still in this status" with a
        # duration counting up, even though the agent is not logged in
        # at all. Skip it so the report only shows real working time.
        if open_seg and r["status"] == "Logout / Offline":
            continue
    
        exited = now if open_seg else _naive_dt(r["ended_at"])
        clipped_start = max(entered, start_day)
        clipped_end = min(exited, end_day)
        if clipped_start >= clipped_end:
                        continue
        dur = int((clipped_end - clipped_start).total_seconds())
        segments.append({
            "status": r["status"],
            "entered_at": r["started_at"],
            "exited_at": None if open_seg else r["ended_at"],
            "duration_seconds": dur,
            "open": open_seg,
        })
        totals[r["status"]] = totals.get(r["status"], 0) + dur
    return segments, totals


def _get_login_logout_times(agent_id: int):
    c = connect()
    start_today = now_local().replace(hour=0, minute=0, second=0, microsecond=0)
    end_today = start_today + timedelta(days=1)
    
    # First login today (looks at the earliest event that isn't Offline or Break)
    login_time = "—"
    first_login = c.execute(
        "SELECT started_at FROM status_events WHERE agent_id=? AND status NOT IN ('Logout / Offline', 'Break / Lunch') AND started_at >= ? AND started_at < ? ORDER BY started_at ASC LIMIT 1",
        (agent_id, start_today.isoformat(), end_today.isoformat())
    ).fetchone()
    if first_login:
        dt = _naive_dt(first_login["started_at"])
        login_time = dt.strftime("%I:%M %p").lstrip("0")

    # Latest logout (if currently offline)
    logout_time = "—"
    status_row = c.execute("SELECT status FROM agents WHERE id=?", (agent_id,)).fetchone()
    current_status = status_row["status"] if status_row else "Logout / Offline"
    
    if current_status == "Logout / Offline":
        logout_row = c.execute(
            "SELECT started_at FROM status_events WHERE agent_id=? AND status='Logout / Offline' AND started_at >= ? AND started_at < ? ORDER BY started_at DESC LIMIT 1",
            (agent_id, start_today.isoformat(), end_today.isoformat())
        ).fetchone()
        if logout_row:
            dt = _naive_dt(logout_row["started_at"])
            logout_time = dt.strftime("%I:%M %p").lstrip("0")
    
    return login_time, logout_time

def agent_dict(row):
    try: phone = row["phone"] or ""
    except: phone = ""
    try: saved = row["break_saved_queues"] or ""
    except: saved = ""
    try: notified = int(row["break_notified"] or 0)
    except: notified = 0

    status = row["status"]
    
    # Calculate total shift duration TODAY by summing all working statuses
    status_secs = _status_seconds(row["id"])
    shift_duration = sum(secs for st, secs in status_secs.items() if st not in ("Logout / Offline", "Break / Lunch"))
    total_break_seconds = status_secs.get("Break / Lunch", 0)
    
    login_time, logout_time = _get_login_logout_times(row["id"])

    return {
        "id": row["id"], "name": row["name"], "phone": phone,
        "status": status, 
        "statusSince": row["status_since"],
        "shiftStart": row["shift_start"],
        "shiftDurationSeconds": shift_duration, 
        "totalBreakSeconds": total_break_seconds,
        "onBreak": status == "Break / Lunch",
        "breakNotified": bool(notified),
        "breakSavedQueues": [q for q in saved.split(",") if q in QUEUES],
        "loginTime": login_time,
        "logoutTime": logout_time,
        "queues": {
            "French": bool(row["french"]),
            "English": bool(row["english"]),
            "Delivery Line": bool(row["delivery"]),
        },
    }

def metric_dict(row):
    stats = _calls_answered_today(row["queue"])
    stats["queue"] = row["queue"]
    stats["waiting"] = row["waiting"]
    stats["longestWaitSeconds"] = row["longest_wait_seconds"]
    stats["queue_id"] = telico_client.QUEUE_IDS.get(row["queue"], 0)
    return stats

def snapshot_full():
    c = connect()
    sched_row = c.execute("SELECT data FROM schedule WHERE id=1").fetchone()
    sched_data = json.loads(sched_row["data"]) if sched_row else {}
    
    ls_rows = c.execute("SELECT * FROM line_stats WHERE date=?", (today_str(),)).fetchall()
    line_stats = {r["line"]: {"attempts": r["attempts"], "answered": r["answered"], "talk": r["talk_secs"]} for r in ls_rows}
    
    return {
        "agents": [agent_dict(r) for r in c.execute("SELECT * FROM agents ORDER BY name")],
        "metrics": [metric_dict(r) for r in c.execute("SELECT * FROM queue_metrics")],
        "telicoConfigured": telico_client.is_configured(),
        "breakLimitSeconds": BREAK_LIMIT_SECONDS,
        "lastSync": _last_sync,
        "schedule": sched_data,
        "lineStats": line_stats,
        "recentCalls": _last_sync.get("recent_calls", [])
    }

def apply_status(agent_id, new_status):
    c = connect()
    row = c.execute("SELECT status, shift_start FROM agents WHERE id=?", (agent_id,)).fetchone()
    if not row: return
    old_status = row["status"]
    old_shift_start = row["shift_start"]
    ts = now_iso()
    closed = c.execute("SELECT id, status, started_at FROM status_events WHERE agent_id=? AND ended_at IS NULL", (agent_id,)).fetchall()
    c.execute("UPDATE status_events SET ended_at=? WHERE agent_id=? AND ended_at IS NULL", (ts, agent_id))
    cur = c.execute("INSERT INTO status_events (agent_id, status, started_at) VALUES (?,?,?)", (agent_id, new_status, ts))
    new_event_id = cur.lastrowid

    if old_status == "Logout / Offline" and new_status != "Logout / Offline":
        c.execute("UPDATE agents SET status=?, status_since=?, shift_start=? WHERE id=?", (new_status, ts, ts, agent_id))
        new_shift_start = ts
    else:
        c.execute("UPDATE agents SET status=?, status_since=? WHERE id=?", (new_status, ts, agent_id))
        new_shift_start = old_shift_start
    c.commit()
    # Persist to Supabase so the record survives a redeploy (the local
    # SQLite DB is wiped on every Vercel deploy). A Supabase failure must
    # never break the local status change, so this is best-effort only.
    try:
        from database import upsert_status_event_supabase, update_agent_status_supabase
        for ev in closed:
            upsert_status_event_supabase(ev["id"], agent_id, ev["status"], ev["started_at"], ts)
        upsert_status_event_supabase(new_event_id, agent_id, new_status, ts, None)
        update_agent_status_supabase(agent_id, new_status, ts, new_shift_start)
    except Exception:
        pass

async def _update_agent_status(agent_id: int, new: str, actor: str = "System"):
    c = connect()
    row = c.execute("SELECT * FROM agents WHERE id=?", (agent_id,)).fetchone()
    if not row:
        return {"ok": False, "reason": "agent not found"}

    prev = row["status"]
    if prev == new:
        return {"ok": True}

    was_paused = prev in QUEUE_PAUSED_STATUSES
    will_pause = new in QUEUE_PAUSED_STATUSES

    # Moving between two unavailable statuses (e.g. Break -> Admin):
    # stay out of every queue and keep the saved queues. Only the break
    # notification flag is cleared, because the break itself is over.
    if was_paused and will_pause:
        if prev == "Break / Lunch":
            c.execute("UPDATE agents SET break_notified=0 WHERE id=?", (agent_id,))
            c.commit()
        apply_status(agent_id, new)
        return {"ok": True}

    # Entering an unavailable status from a status where the agent takes
    # calls: save the queues they have now, then leave every queue.
    if will_pause and not was_paused:
        current = [q for q in QUEUES if row[QUEUE_COL[q]]]
        if new == "Break / Lunch":
            c.execute("UPDATE agents SET break_saved_queues=?, break_notified=0 WHERE id=?", (",".join(current), agent_id))
        else:
            c.execute("UPDATE agents SET break_saved_queues=? WHERE id=?", (",".join(current), agent_id))
        c.commit()
        apply_status(agent_id, new)
        for q_name in current:
            _pending_toggles[agent_id, q_name] = time.time()
            _set_queue_flag(agent_id, q_name, False)
            asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], False))
        c.commit()
        return {"ok": True}

    # Leaving an unavailable status for a status where the agent takes
    # calls again (or for Logout): the saved queues are used up here.
    if was_paused and not will_pause:
        # Note: We no longer manually adjust shift_start here because agent_dict
        # calculates total shift time from status events automatically.
        try:
            saved_str = row["break_saved_queues"] or ""
        except:
            saved_str = ""
        if prev == "Break / Lunch":
            c.execute("UPDATE agents SET break_saved_queues='', break_notified=0 WHERE id=?", (agent_id,))
        else:
            c.execute("UPDATE agents SET break_saved_queues='' WHERE id=?", (agent_id,))
        c.commit()

        if new == "Logout / Offline":
            apply_status(agent_id, "Logout / Offline")
            for q_name in QUEUES:
                if row[QUEUE_COL[q_name]]:
                    _pending_toggles[agent_id, q_name] = time.time()
                    _set_queue_flag(agent_id, q_name, False)
                    asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], False))
            c.commit()
        else:
            to_restore = [q for q in QUEUES if q in saved_str.split(",")]
            if new == "Login / Available" and not to_restore:
                # The agent had no queues saved (e.g. they went straight
                # from Logout into an unavailable status): a fresh login
                # joins all queues, just like logging in from Logout.
                to_restore = list(QUEUES)
            for q_name in to_restore:
                if not row[QUEUE_COL[q_name]]:
                    _pending_toggles[agent_id, q_name] = time.time()
                    _set_queue_flag(agent_id, q_name, True)
                    asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], True))
            c.commit()
            apply_status(agent_id, new)
        return {"ok": True}

    if new == "Logout / Offline" and prev != "Logout / Offline":
        for q_name in QUEUES:
            if row[QUEUE_COL[q_name]]:
                _pending_toggles[agent_id, q_name] = time.time()
                _set_queue_flag(agent_id, q_name, False)
                asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], False))
        c.commit()

    if new == "Login / Available" and prev == "Logout / Offline":
        for q_name in QUEUES:
            if not row[QUEUE_COL[q_name]]:
                _pending_toggles[agent_id, q_name] = time.time()
                _set_queue_flag(agent_id, q_name, True)
                asyncio.create_task(asyncio.to_thread(telico_client.set_queue_membership, telico_client.QUEUE_IDS[q_name], row["phone"], True))
        c.commit()

    apply_status(agent_id, new)
    return {"ok": True}


async def _fire_call(phone: str, name: str, agent_id: int | None = None):
    try:
        r = await asyncio.to_thread(telico_client.call_extension, phone)
    except Exception as e: pass

    if agent_id is None: return
    asyncio.create_task(_watch_for_answer(agent_id, name, phone))

async def _watch_for_answer(agent_id: int, agent_name: str, phone: str):
    deadline = time.time() + ANSWER_WATCH_SECONDS
    while time.time() < deadline:
        await asyncio.sleep(ANSWER_POLL_INTERVAL)
        c = connect()
        row = c.execute("SELECT status FROM agents WHERE id=?", (agent_id,)).fetchone()
        if not row or row["status"] != "Break / Lunch": return
        try:
            info = await asyncio.to_thread(telico_client.fetch_lines_activity, phone)
            if info.get("answered") is True:
                await _update_agent_status(agent_id, "Login / Available", actor="Auto (call answered)")
                await hub.broadcast({"type": "snapshot", "data": snapshot_full()})
                return
        except Exception: continue

    if ANSWER_FALLBACK_ACK:
        await _update_agent_status(agent_id, "Login / Available", actor="Auto (fallback timeout)")
        await hub.broadcast({"type": "snapshot", "data": snapshot_full()})

def _apply_telico_snapshot(snap):
    global _last_sync
    if not snap.get("ok"):
        _last_sync = {"at": now_iso(), "ok": False, "queues": {}, "phones": [], "recent_calls": []}
        return
    c = connect()
    now = now_local()
    
    for p in snap.get("phones", []):
        row = c.execute("SELECT * FROM agents WHERE phone=?", (p["extension"],)).fetchone()
        if row is None:
            c.execute("INSERT INTO agents (name, phone, status, status_since, shift_start, french, english, delivery) VALUES (?,?,?,?,?,0,0,0)", (p["name"], p["extension"], "Logout / Offline", now.isoformat(), (now - timedelta(hours=1)).isoformat()))
            c.execute("INSERT INTO status_events (agent_id, status, started_at) SELECT id, ?, ? FROM agents WHERE phone=?", ("Logout / Offline", now.isoformat(), p["extension"]))
        elif row["name"] != p["name"]:
            c.execute("UPDATE agents SET name=? WHERE phone=?", (p["name"], p["extension"]))

    on_break_ids = {r["id"] for r in c.execute("SELECT id FROM agents WHERE status='Break / Lunch'")}

    queue_log = {}
    for q_name, q_data in snap.get("queues", {}).items():
        telico_members = {m["extension"]: m["available"] for m in q_data.get("members", [])}
        
        for r in c.execute("SELECT id, phone FROM agents WHERE phone != ''"):
            arow_id = r["id"]
            arow_phone = r["phone"]
            
            if arow_id in on_break_ids: continue
            if _is_pending(arow_id, q_name): continue

            if arow_phone in telico_members:
                is_avail = telico_members[arow_phone]
                _set_queue_flag(arow_id, q_name, is_avail)
            else:
                _set_queue_flag(arow_id, q_name, False)

        db_available = []
        for r in c.execute("SELECT * FROM agents WHERE phone != ''"):
            if r[QUEUE_COL[q_name]] and r["id"] not in on_break_ids:
                db_available.append({"extension": r["phone"], "name": r["name"]})

        w = q_data["waiting"]; lw = q_data["longest_wait_seconds"]
        c.execute("UPDATE queue_metrics SET waiting=?, longest_wait_seconds=? WHERE queue=?", (w, lw, q_name))
        queue_log[q_name] = {
            "waiting": w, "members": len(q_data.get("members", [])),
            "available_count": len(db_available),
            "available_names": [a["name"] for a in db_available],
            "available_agents": db_available,
            "member_names": [m["name"] for m in q_data.get("members", [])],
        }
        
    cdr = snap.get("cdr", {})
    for q_name, q_stats in cdr.items():
        c.execute(
            "INSERT INTO calls_answered (date, queue, count, missed, attempts, outbound_answered, outbound_attempts, talk_secs, hold_secs, outbound_talk_secs) "
            "VALUES (?,?,?,?,?,?,?,?,?,?) "
            "ON CONFLICT(date, queue) DO UPDATE SET count=?, missed=?, attempts=?, outbound_answered=?, outbound_attempts=?, talk_secs=?, hold_secs=?, outbound_talk_secs=?",
            (today_str(), q_name, q_stats["answered"], q_stats["missed"], q_stats["attempts"], q_stats["outbound_answered"], q_stats["outbound_attempts"], q_stats["talk_secs"], q_stats["hold_secs"], q_stats["outbound_talk_secs"],
             q_stats["answered"], q_stats["missed"], q_stats["attempts"], q_stats["outbound_answered"], q_stats["outbound_attempts"], q_stats["talk_secs"], q_stats["hold_secs"], q_stats["outbound_talk_secs"])
        )
        
    line_stats = snap.get("line_stats", {})
    for line, stats in line_stats.items():
        c.execute(
            "INSERT INTO line_stats (date, line, attempts, answered, talk_secs) VALUES (?,?,?,?,?) "
            "ON CONFLICT(date, line) DO UPDATE SET attempts=?, answered=?, talk_secs=?",
            (today_str(), line, stats["attempts"], stats["answered"], stats["talk"],
             stats["attempts"], stats["answered"], stats["talk"])
        )
        
    recent_calls = snap.get("recent_calls", [])
        
    c.commit()
    _last_sync = {"at": now_iso(), "ok": True, "queues": queue_log, "phones": len(snap.get("phones", [])), "recent_calls": recent_calls}

# --- Lazy Telico sync (Vercel) -------------------------------------------------
# On Vercel the SQLite DB lives in /tmp and is wiped on every cold start /
# redeploy, so a fresh instance has no agents and empty reports until the
# daily cron sync runs. To keep the wallboard and reports working, any read
# of live data runs one Telico sync pass right then, if Telico is configured
# and no sync has succeeded yet on this instance. Guarded so it runs at most
# once every 5 minutes and concurrent requests never stampede Telico.
# NOTE: this must NOT be gated on the agents count. Agents now also come
# from Supabase at seed time, so a fresh instance already has 14 agents —
# gating on an empty agents table would skip the Telico sync entirely and
# leave every call report / queue total / recent call empty.
_lazy_sync_lock = threading.Lock()
_lazy_sync_last_attempt = 0.0


def ensure_data_fresh():
    """Sync once from Telico on a fresh instance, even if agents are already present.

    Agents may already be in the DB (from Supabase at seed time), but the
    Telico call details — queue totals, calls answered/missed, recent calls,
    line stats — only arrive via a Telico sync, so the trigger is whether a
    sync has succeeded on this instance, not whether the agents table is empty.
    """
    global _lazy_sync_last_attempt
    if not telico_client.is_configured():
        return
    if _last_sync.get("ok"):
        return
    now = time.time()
    if now - _lazy_sync_last_attempt < 300:
        return
    if not _lazy_sync_lock.acquire(blocking=False):
        return
    try:
        _lazy_sync_last_attempt = now
        snap = telico_client.fetch_all()
        _apply_telico_snapshot(snap)
    except Exception:
        log.exception("lazy Telico sync failed")
    finally:
        _lazy_sync_lock.release()

_sched_sync_lock = threading.Lock()
_sched_sync_last_attempt = 0.0

def ensure_schedule_fresh():
    """Rebuild the schedule from Telico when this instance's DB only has the
    untouched default (fresh Vercel instance). Vercel's /tmp DB is per-instance,
    so a save on one instance is invisible to the next; Telico is the shared
    truth, so read the hours back from it instead of showing stale defaults.
    A schedule the manager saved on THIS instance is never overwritten, and a
    Telico rebuild is re-checked after 10 minutes so a save made elsewhere
    still shows up."""
    global _sched_sync_last_attempt
    if not telico_client.is_configured():
        return
    now = time.time()
    if now - _sched_sync_last_attempt < 120:
        return
    try:
        c = connect()
        row = c.execute("SELECT data FROM schedule WHERE id=1").fetchone()
        data = json.loads(row["data"]) if row else {}
    except Exception:
        return
    # A schedule the manager saved on THIS instance is the freshest truth
    # for a short while (its push to Telico is still in flight or just
    # finished). After that, Telico is the shared truth again: re-check it,
    # so an instance that served an older save cannot keep serving stale
    # hours forever while other instances moved on (that is how Saturday
    # kept flip-flopping between loads on Nov 27).
    if data.get("user_saved"):
        try:
            saved_at = float(data.get("saved_at") or 0)
        except (TypeError, ValueError):
            saved_at = 0
        if now - saved_at < 300:
            return
    from_telico_at = data.get("from_telico_at")
    try:
        if from_telico_at and now - float(from_telico_at) < 120:
            return
    except (TypeError, ValueError):
        pass
    if not _sched_sync_lock.acquire(blocking=False):
        return
    try:
        _sched_sync_last_attempt = now
        sched = telico_client.fetch_schedule_from_telico()
        if not sched:
            return
        sched["from_telico_at"] = now
        # Show that the displayed hours match Telico; a failed push warning
        # recorded on this instance is kept instead of being overwritten.
        prev_sync = data.get("sync_status")
        if prev_sync and not prev_sync.get("ok"):
            sched["sync_status"] = prev_sync
        else:
            sched["sync_status"] = {"ok": True, "at": now_local().strftime("%b %d, %I:%M %p"),
                                    "detail": "Hours loaded from Telico"}
        c2 = connect()
        c2.execute("UPDATE schedule SET data=? WHERE id=1", (json.dumps(sched),))
        c2.commit()
    except Exception:
        log.exception("schedule refresh from Telico failed")
    finally:
        _sched_sync_lock.release()

async def telico_sync_loop():
    while True:
        await asyncio.sleep(15)
        if not telico_client.is_configured(): continue
        try:
            snap = await asyncio.to_thread(telico_client.fetch_all)
            _apply_telico_snapshot(snap)
            await hub.broadcast({"type": "snapshot", "data": snapshot_full()})
        except Exception as e:
            pass

async def break_expiry_loop():
    while True:
        await asyncio.sleep(10)
        now = now_local()
        c = connect()
        try: rows = c.execute("SELECT * FROM agents WHERE status='Break / Lunch' AND break_notified=0").fetchall()
        except: continue
        
        for row in rows:
            try: since = _naive_dt(row["status_since"])
            except: continue
            if (now - since).total_seconds() < BREAK_LIMIT_SECONDS: continue
            cur = c.execute("UPDATE agents SET break_notified=1 WHERE id=? AND break_notified=0 AND status='Break / Lunch'", (row["id"],))
            if cur.rowcount == 0: continue
            c.commit()
            if CALL_ON_BREAK_EXPIRY and row["phone"]:
                asyncio.create_task(_fire_call(row["phone"], row["name"], row["id"]))
            await hub.broadcast({"type": "break_expired", "agent_id": row["id"], "agent_name": row["name"]})
            await hub.broadcast({"type": "snapshot", "data": snapshot_full()})
