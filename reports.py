import asyncio
import csv
import io
import logging
import logging
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import Response
from database import connect
from utils import get_session, status_report_segments, ensure_data_fresh, ensure_schedule_fresh

log = logging.getLogger("app")
router = APIRouter()

@router.get("/api/reports/metrics")
async def api_get_reports(request: Request, start: str, end: str):
    sess = get_session(request)
    if not sess or sess["role"] != "manager": 
        raise HTTPException(403, "manager only")

    # Fresh Vercel instances start with an empty DB; pull Telico data now
    # instead of waiting for the daily cron sync, so reports aren't blank.
    await asyncio.to_thread(ensure_data_fresh)
    await asyncio.to_thread(ensure_schedule_fresh)

    c = connect()
    
    query = """
        SELECT 
            queue,
            SUM(count) as count,
            SUM(missed) as missed,
            SUM(attempts) as attempts,
            SUM(outbound_answered) as outbound_answered,
            SUM(outbound_attempts) as outbound_attempts,
            SUM(talk_secs) as talk_secs,
            SUM(hold_secs) as hold_secs,
            SUM(outbound_talk_secs) as outbound_talk_secs
        FROM calls_answered
        WHERE date >= ? AND date <= ?
        GROUP BY queue
    """
    
    rows = c.execute(query, (start, end)).fetchall()
    
    metrics = []
    for r in rows:
        metrics.append({
            "queue": r["queue"],
            "count": r["count"] or 0,
            "missed": r["missed"] or 0,
            "attempts": r["attempts"] or 0,
            "outbound_answered": r["outbound_answered"] or 0,
            "outbound_attempts": r["outbound_attempts"] or 0,
            "talk_secs": r["talk_secs"] or 0,
            "hold_secs": r["hold_secs"] or 0,
            "outbound_talk_secs": r["outbound_talk_secs"] or 0,
            "waiting": 0, 
            "longestWaitSeconds": 0
        })

    return {"ok": True, "metrics": metrics}

@router.get("/api/reports/status")
async def api_get_status_report(request: Request, start: str, end: str):
    sess = get_session(request)
    if not sess or sess["role"] != "manager":
        raise HTTPException(403, "manager only")

    c = connect()
    agents = c.execute("SELECT id, name FROM agents ORDER BY name").fetchall()

    out = []
    for a in agents:
        segments, totals = status_report_segments(a["id"], start, end)
        out.append({
            "agent_id": a["id"],
            "agent": a["name"],
            "segments": segments,
            "totals": totals,
        })

    return {"ok": True, "start": start, "end": end, "agents": out}


@router.get("/api/reports/status.csv")
async def api_get_status_report_csv(request: Request, start: str, end: str):
    sess = get_session(request)
    if not sess or sess["role"] != "manager":
        raise HTTPException(403, "manager only")

    c = connect()
    agents = c.execute("SELECT id, name FROM agents ORDER BY name").fetchall()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["agent", "status", "entered_at", "exited_at", "duration_seconds"])
    for a in agents:
        segments, _totals = status_report_segments(a["id"], start, end)
        for s in segments:
            writer.writerow([a["name"], s["status"], s["entered_at"], s["exited_at"] or "", s["duration_seconds"]])

    filename = "status-report-" + start + "-to-" + end + ".csv"
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=" + chr(34) + filename + chr(34)},
    )
