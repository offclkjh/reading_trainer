"""Append-only learning events and session state in SQLite."""

from datetime import datetime, timezone
from pathlib import Path
import json
import sqlite3

from .contracts import CONTRACT_VERSION, ContractError, validate_output
from .content import PASSAGES


class InvalidAction(ValueError):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY, passage_id TEXT NOT NULL,
                    created_at TEXT NOT NULL, closed_at TEXT,
                    passage_snapshot TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL,
                    kind TEXT NOT NULL, created_at TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id)
                );
                CREATE INDEX IF NOT EXISTS events_session ON events(session_id, id);
            """)

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def list_sessions(self):
        with self.connect() as db:
            rows = db.execute("SELECT * FROM sessions ORDER BY id DESC").fetchall()
        return [{k: row[k] for k in ("id", "passage_id", "created_at", "closed_at")} |
                {"passage_title": json.loads(row["passage_snapshot"])["title"]} for row in rows]

    def create_session(self, passage_id):
        if passage_id not in PASSAGES:
            raise InvalidAction("지문을 선택해 주세요.")
        with self.connect() as db:
            cur = db.execute("INSERT INTO sessions(passage_id, created_at, passage_snapshot) VALUES (?, ?, ?)",
                             (passage_id, now(), json.dumps(PASSAGES[passage_id], ensure_ascii=False)))
            session_id = cur.lastrowid
        return self.get_session(session_id)

    def get_session(self, session_id):
        with self.connect() as db:
            row = db.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
            if not row:
                return None
            events = db.execute("SELECT * FROM events WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
        result = dict(row)
        result["passage"] = json.loads(result.pop("passage_snapshot"))
        result["events"] = [dict(e) | {"payload": json.loads(e["payload"])} for e in events]
        return result

    def event(self, db, session_id, kind, payload):
        return db.execute("INSERT INTO events(session_id,kind,created_at,payload) VALUES (?,?,?,?)",
                          (session_id, kind, now(), json.dumps(payload, ensure_ascii=False))).lastrowid

    def require_open(self, db, session_id):
        row = db.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
        if not row:
            raise InvalidAction("회차를 찾을 수 없습니다.")
        if row["closed_at"]:
            raise InvalidAction("완료된 회차입니다.")
        return row

    def submit(self, session_id, data, analyzer):
        answer = data.get("answer", "")
        note = data.get("note", "")
        response = data.get("response", "")
        strokes = data.get("strokes", [])
        if not all(isinstance(value, str) and len(value) <= 10000 for value in (answer, note, response)):
            raise InvalidAction("답안 또는 메모 형식이 올바르지 않습니다.")
        if not isinstance(strokes, list) or len(strokes) > 2000:
            raise InvalidAction("필기 데이터가 너무 많습니다.")
        for stroke in strokes:
            if not isinstance(stroke, dict) or stroke.get("tool") not in ("pen", "marker"):
                raise InvalidAction("필기 형식이 올바르지 않습니다.")
            points = stroke.get("points")
            if not isinstance(points, list) or not 1 <= len(points) <= 10000:
                raise InvalidAction("필기 좌표가 올바르지 않습니다.")
            if not all(isinstance(p, list) and len(p) == 3 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in p) and 0 <= p[0] <= 1000 and 0 <= p[1] <= 1000 for p in points):
                raise InvalidAction("필기 좌표가 올바르지 않습니다.")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self.require_open(db, session_id)
            prior = db.execute("SELECT id,kind,created_at,payload FROM events WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
            submissions = [json.loads(e["payload"]) for e in prior if e["kind"] == "submission"]
            plans = [e for e in prior if e["kind"] == "coaching_plan"]
            delivered_ids = {json.loads(e["payload"])["plan_event_id"] for e in prior if e["kind"] == "coaching_delivered"}
            if submissions and (not plans or db.execute("SELECT id FROM events WHERE session_id=? AND kind='coaching_plan' ORDER BY id DESC LIMIT 1", (session_id,)).fetchone()["id"] not in delivered_ids):
                raise InvalidAction("코칭을 확인한 후 다시 제출할 수 있습니다.")
            submission = {
                "phase": "independent" if not submissions else "after_coaching",
                "answer": answer, "note": note, "response": response, "strokes": strokes,
                "contract_version": CONTRACT_VERSION,
            }
            passage = json.loads(row["passage_snapshot"])
            current_history = [dict(e) | {"payload": json.loads(e["payload"])} for e in prior]
            previous = db.execute("""
                SELECT e.id, e.session_id, e.kind, e.created_at, e.payload
                FROM events e JOIN sessions s ON s.id=e.session_id
                WHERE s.id < ? ORDER BY e.id
            """, (session_id,)).fetchall()
            learner_history = [dict(e) | {"payload": json.loads(e["payload"])} for e in previous]
            analysis, plan = analyzer.analyze(passage, submission, current_history, learner_history)
            try:
                validate_output(analysis, plan)
            except ContractError as exc:
                raise InvalidAction(str(exc)) from exc
            meta = {"contract_version": CONTRACT_VERSION, "criterion_version": passage["rubric"]["version"],
                    "provider_id": analyzer.provider_id, "model_id": analyzer.model_id,
                    "prompt_version": analyzer.prompt_version}
            submission_id = self.event(db, session_id, "submission", submission)
            self.event(db, session_id, "analysis", {"submission_event_id": submission_id, "result": analysis, **meta})
            self.event(db, session_id, "coaching_plan", {"submission_event_id": submission_id, "plan": plan, **meta})
        return self.get_session(session_id)

    def delivered(self, session_id, plan_event_id):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            self.require_open(db, session_id)
            plan = db.execute("SELECT * FROM events WHERE id=? AND session_id=? AND kind='coaching_plan'",
                              (plan_event_id, session_id)).fetchone()
            if not plan:
                raise InvalidAction("코칭 계획을 찾을 수 없습니다.")
            existing = db.execute("SELECT payload FROM events WHERE session_id=? AND kind='coaching_delivered'", (session_id,)).fetchall()
            if any(json.loads(e["payload"])["plan_event_id"] == plan_event_id for e in existing):
                return self.get_session(session_id)
            body = json.loads(plan["payload"])
            self.event(db, session_id, "coaching_delivered", {
                "plan_event_id": plan_event_id, "actual_message": body["plan"]["message"],
                "actual_help_level": body["plan"]["intended_help_level"],
            })
        return self.get_session(session_id)

    def close(self, session_id):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            self.require_open(db, session_id)
            db.execute("UPDATE sessions SET closed_at=? WHERE id=?", (now(), session_id))
        return self.get_session(session_id)
