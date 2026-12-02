import json
import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "resolveai.db"


def _now():
    return datetime.now(timezone.utc).isoformat()


def init_db() -> None:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS support_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            query TEXT NOT NULL,
            triage_json TEXT NOT NULL,
            route TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(support_cases)")}
        migrations = {
            "agent_content_json": "TEXT",
            "preferred_response": "TEXT",
            "plan_json": "TEXT",
            "approval_status": "TEXT NOT NULL DEFAULT 'pending'",
            "approved_response": "TEXT",
            "updated_at": "TEXT",
        }
        for name, definition in migrations.items():
            if name not in columns:
                conn.execute(f"ALTER TABLE support_cases ADD COLUMN {name} {definition}")
        conn.commit()


def save_case(customer_id: str, query: str, triage: dict, route: str,
             agent_content: dict | None = None, plan: dict | None = None) -> int:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cursor = conn.execute(
            "INSERT INTO support_cases (customer_id, query, triage_json, route, created_at, agent_content_json, plan_json, approval_status, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)",
            (customer_id, query, json.dumps(triage, ensure_ascii=False), route, _now(),
             json.dumps(agent_content, ensure_ascii=False) if agent_content else None,
             json.dumps(plan, ensure_ascii=False) if plan else None, _now())
        )
        conn.commit()
        return int(cursor.lastrowid)


def update_agent_content(case_id: int, agent_content: dict,
                         preferred_response: str | None = None,
                         plan: dict | None = None) -> None:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        if plan is None:
            conn.execute("UPDATE support_cases SET agent_content_json=?, preferred_response=?, updated_at=? WHERE id=?",
                         (json.dumps(agent_content, ensure_ascii=False), preferred_response, _now(), case_id))
        else:
            conn.execute("UPDATE support_cases SET agent_content_json=?, plan_json=?, preferred_response=?, updated_at=? WHERE id=?",
                         (json.dumps(agent_content, ensure_ascii=False), json.dumps(plan, ensure_ascii=False), preferred_response, _now(), case_id))
        conn.commit()


def update_resolution_plan(case_id: int, plan: dict) -> None:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("UPDATE support_cases SET plan_json=?, updated_at=? WHERE id=?",
                     (json.dumps(plan, ensure_ascii=False), _now(), case_id))
        conn.commit()


def update_preferred_response(case_id: int, preferred_response: str) -> None:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("UPDATE support_cases SET preferred_response=?, updated_at=? WHERE id=?",
                     (preferred_response, _now(), case_id))
        conn.commit()


def set_case_approval(case_id: int, status: str, response: str | None = None) -> None:
    if status not in {"pending", "approved", "rejected"}:
        raise ValueError("Invalid approval status")
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("UPDATE support_cases SET approval_status=?, approved_response=?, updated_at=? WHERE id=?",
                     (status, response if status == "approved" else None, _now(), case_id))
        conn.commit()


def recent_cases(limit: int = 10) -> list[dict]:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, customer_id, query, route, preferred_response, approval_status, created_at, updated_at FROM support_cases ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
        return [dict(row) for row in rows]


def get_case(case_id: int) -> dict | None:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM support_cases WHERE id=?", (case_id,)).fetchone()
        if row is None:
            return None
        data = dict(row)
        for key, target in (("triage_json", "triage"), ("agent_content_json", "agent_content"), ("plan_json", "plan")):
            raw = data.pop(key, None)
            try:
                data[target] = json.loads(raw) if raw else {}
            except (TypeError, json.JSONDecodeError):
                data[target] = {}
        return data
