import sqlite3
import os
import json
import re
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo(os.getenv("TIMEZONE", "America/Toronto"))
# Vercel: the deployment filesystem is read-only except /tmp, and it is
# ephemeral per serverless instance. Default to /tmp there so the app can
# still boot and seed; data resets on cold start / redeploy. Set DB_PATH
# explicitly (or use an external DB) for anything persistent.
_DEFAULT_DB = "/tmp/cc.db" if os.getenv("VERCEL") else str(Path(__file__).parent / "cc.db")
DB_PATH = Path(os.getenv("DB_PATH", _DEFAULT_DB))

SCHEMA = """
CREATE TABLE IF NOT EXISTS agents (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL, status_since TEXT NOT NULL, shift_start TEXT NOT NULL,
    french INTEGER NOT NULL DEFAULT 0, english INTEGER NOT NULL DEFAULT 0,
    delivery INTEGER NOT NULL DEFAULT 0,
    break_saved_queues TEXT NOT NULL DEFAULT '',
    break_notified INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS status_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT, agent_id INTEGER NOT NULL,
    status TEXT NOT NULL, started_at TEXT NOT NULL, ended_at TEXT
);
CREATE TABLE IF NOT EXISTS queue_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT, agent_id INTEGER NOT NULL,
    queue TEXT NOT NULL, joined INTEGER NOT NULL, at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS queue_metrics (
    queue TEXT PRIMARY KEY, waiting INTEGER NOT NULL DEFAULT 0,
    longest_wait_seconds INTEGER NOT NULL DEFAULT 0, sla REAL NOT NULL DEFAULT 100
);
CREATE TABLE IF NOT EXISTS calls_answered (
    date TEXT NOT NULL, queue TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    missed INTEGER NOT NULL DEFAULT 0,
    attempts INTEGER NOT NULL DEFAULT 0,
    outbound_answered INTEGER NOT NULL DEFAULT 0,
    outbound_attempts INTEGER NOT NULL DEFAULT 0,
    talk_secs INTEGER NOT NULL DEFAULT 0,
    hold_secs INTEGER NOT NULL DEFAULT 0,
    outbound_talk_secs INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (date, queue)
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    agent_id INTEGER,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS schedule (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    data TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS line_stats (
    date TEXT NOT NULL, line TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    answered INTEGER NOT NULL DEFAULT 0,
    talk_secs INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (date, line)
);
"""

conn: sqlite3.Connection = None

def now_local():
    return datetime.now(TZ).replace(tzinfo=None)

def now_iso():
    return now_local().isoformat(timespec="seconds")

def today_str():
    return now_local().strftime("%Y-%m-%d")

def connect():
    global conn
    if conn is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        c = sqlite3.connect(DB_PATH, check_same_thread=False)
        c.row_factory = sqlite3.Row
        conn = c
    return conn

def seed():
    c = connect()
    c.executescript(SCHEMA)
    c.commit()
    
    cols = {r["name"] for r in c.execute("PRAGMA table_info(agents)")}
    if "break_saved_queues" not in cols:
        c.execute("ALTER TABLE agents ADD COLUMN break_saved_queues TEXT NOT NULL DEFAULT ''")
    if "break_notified" not in cols:
        c.execute("ALTER TABLE agents ADD COLUMN break_notified INTEGER NOT NULL DEFAULT 0")
    
    q_cols = {r["name"] for r in c.execute("PRAGMA table_info(calls_answered)")}
    if "outbound_answered" not in q_cols:
        c.execute("ALTER TABLE calls_answered ADD COLUMN outbound_answered INTEGER NOT NULL DEFAULT 0")
        c.execute("ALTER TABLE calls_answered ADD COLUMN outbound_attempts INTEGER NOT NULL DEFAULT 0")
        c.execute("ALTER TABLE calls_answered ADD COLUMN talk_secs INTEGER NOT NULL DEFAULT 0")
        c.execute("ALTER TABLE calls_answered ADD COLUMN hold_secs INTEGER NOT NULL DEFAULT 0")
        c.execute("ALTER TABLE calls_answered ADD COLUMN outbound_talk_secs INTEGER NOT NULL DEFAULT 0")

    c.commit()
    for q in ["French", "English", "Delivery Line"]:
        c.execute("INSERT OR IGNORE INTO queue_metrics (queue) VALUES (?)", (q,))
        
    default_schedule = {
        "hours": {
            "Monday": {"open": True, "start": "09:00", "end": "20:00"},
            "Tuesday": {"open": True, "start": "09:00", "end": "20:00"},
            "Wednesday": {"open": True, "start": "09:00", "end": "20:00"},
            "Thursday": {"open": True, "start": "09:00", "end": "20:00"},
            "Friday": {"open": True, "start": "09:00", "end": "15:00"},
            "Saturday": {"open": False, "start": "09:00", "end": "17:00"},
            "Sunday": {"open": False, "start": "09:00", "end": "17:00"},
        },
        "exceptions": []
    }
    c.execute("INSERT OR IGNORE INTO schedule (id, data) VALUES (1, ?)", (json.dumps(default_schedule),))
    c.commit()

    # Agents come from Supabase when configured (agents table only).
    # Runs before ensure_default_users() so per-agent logins are seeded too.
    # Safe no-op when SUPABASE_URL / SUPABASE_ANON_KEY are unset, and never
    # raises — Telico sync remains the fallback.
    sync_agents_from_supabase()
    ensure_default_users()



def _naive_iso(value, fallback):
    """Normalize a timestamp from Supabase to a naive Toronto ISO string.

    Supabase CURRENT_TIMESTAMP::text carries a timezone ("...+00", i.e. UTC),
    and the rest of the app compares timestamps against naive Toronto
    datetimes — mixing the two crashes snapshot_full() with TypeError, and
    stripping the timezone without converting shows 5:34 PM for a 12:34 PM
    Toronto time. Convert aware timestamps to Toronto first, then drop tz.
    """
    try:
        dt = datetime.fromisoformat(str(value).strip())
        if dt.tzinfo is not None:
            dt = dt.astimezone(TZ)
        return dt.replace(tzinfo=None).isoformat(timespec="seconds")
    except Exception:
        return fallback


def sync_agents_from_supabase():
    """Fetch the agents table from Supabase and upsert it into local SQLite.

    Agents table only — no other Supabase table is read. Returns the number
    of agents newly inserted, 0 when Supabase is not configured or the fetch
    fails. Never raises. For agents already in the local DB only name/phone
    are updated; their live status is never overwritten by Supabase.
    """
    url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    key = os.getenv("SUPABASE_ANON_KEY", "").strip()
    if not url or not key:
        return 0
    try:
        req = urllib.request.Request(
            url + "/rest/v1/agents?select=id,name,phone,status,status_since,shift_start,french,english,delivery,break_saved_queues,break_notified&order=id",
            headers={"apikey": key, "Authorization": "Bearer " + key, "Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            rows = json.loads(resp.read().decode("utf-8"))
        if not isinstance(rows, list):
            return 0
        c = connect()
        loaded = 0
        for r in rows:
            try:
                aid = int(r.get("id"))
                name = str(r.get("name") or "").strip()
                phone = str(r.get("phone") or "")
                if not name:
                    continue
            except Exception:
                continue
            existing = c.execute("SELECT * FROM agents WHERE id=?", (aid,)).fetchone()
            if existing is None and phone:
                existing = c.execute("SELECT * FROM agents WHERE phone=?", (phone,)).fetchone()
            if existing is None:
                status = str(r.get("status") or "Logout / Offline")
                started = _naive_iso(r.get("status_since"), now_iso())
                shifted = _naive_iso(r.get("shift_start"), now_iso())
                c.execute(
                    "INSERT INTO agents (id, name, phone, status, status_since, shift_start, french, english, delivery, break_saved_queues, break_notified) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (aid, name, phone, status, started, shifted,
                     int(r.get("french") or 0), int(r.get("english") or 0), int(r.get("delivery") or 0),
                     str(r.get("break_saved_queues") or ""), int(r.get("break_notified") or 0)),
                )
                c.execute("INSERT INTO status_events (agent_id, status, started_at) VALUES (?,?,?)", (aid, status, started))
                loaded += 1
            elif existing["name"] != name or existing["phone"] != phone:
                c.execute("UPDATE agents SET name=?, phone=? WHERE id=?", (name, phone, existing["id"]))
        c.commit()
        return loaded
    except Exception:
        return 0


def ensure_agent_users():
    # Create or update a login for every agent: username and password are the agent feature code (leading digits of the agent name).
    # Do not close the connection: connect() returns a cached shared connection used by the rest of the app.
    conn = connect()
    for row in conn.execute("SELECT id, name FROM agents").fetchall():
        m = re.match("^([0-9]+)", row["name"] or "")
        if not m:
            continue
        code = m.group(1)
        conn.execute(
            "INSERT INTO users (username, password, role, agent_id, created_at) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(username) DO UPDATE SET password=excluded.password, role=excluded.role, agent_id=excluded.agent_id",
            (code, code, "agent", row["id"], datetime.now().isoformat()),
        )
    conn.commit()


def ensure_default_users():
    ensure_agent_users()
    c = connect()
    mgr_user = os.getenv("MANAGER_USERNAME", "colleen")
    mgr_pass = os.getenv("MANAGER_PASSWORD", "pw123456")
    wb_user = os.getenv("WALLBOARD_USERNAME", "wallboard")
    wb_pass = os.getenv("WALLBOARD_PASSWORD", "wallboard")

    row = c.execute("SELECT * FROM users WHERE username=?", (mgr_user,)).fetchone()
    if not row:
        c.execute("INSERT INTO users (username, password, role, created_at) VALUES (?,?,?,?)", (mgr_user, mgr_pass, "manager", now_iso()))
    else:
        c.execute("UPDATE users SET password=?, role='manager', agent_id=NULL WHERE username=?", (mgr_pass, mgr_user))
    
    row = c.execute("SELECT * FROM users WHERE username=?", (wb_user,)).fetchone()
    if not row:
        c.execute("INSERT INTO users (username, password, role, created_at) VALUES (?,?,?,?)", (wb_user, wb_pass, "wallboard", now_iso()))
    else:
        c.execute("UPDATE users SET password=?, role='wallboard', agent_id=NULL WHERE username=?", (wb_pass, wb_user))
    
    row = c.execute("SELECT * FROM users WHERE username='agent'").fetchone()
    if not row:
        c.execute("INSERT INTO users (username, password, role, agent_id, created_at) VALUES ('agent', 'pw123456', 'agent', NULL, ?)", (now_iso(),))
    else:
        c.execute("UPDATE users SET password='pw123456', role='agent', agent_id=NULL WHERE username='agent'")
    c.commit()