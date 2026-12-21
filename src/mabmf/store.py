"""MA-BMF component 7 (extension): the per-fact record kept next to the graph.

The claims themselves stay in the framework's graph. This SQLite file keeps,
per fact (subject, predicate): the initial mutability and its explanation,
every observation of a value, the accepted value, the accepted changes, and
every conflict with its belief, inputs and decision. Rows are only added or
updated, never deleted, so the full history stays available. Linked to the
graph by edge and node UUIDs.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS facts (
    fact_id TEXT PRIMARY KEY, subject_uuid TEXT, subject_name TEXT, predicate TEXT,
    initial_mutability REAL, mutability_explanation TEXT, first_seen TEXT);
CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT, fact_id TEXT, edge_uuid TEXT, value_uuid TEXT,
    value_name TEXT, time TEXT, episode TEXT, kind TEXT, stated_end TEXT);
CREATE TABLE IF NOT EXISTS accepted (
    fact_id TEXT PRIMARY KEY, edge_uuid TEXT, value_uuid TEXT, value_name TEXT, since TEXT);
CREATE TABLE IF NOT EXISTS changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT, fact_id TEXT, from_value_uuid TEXT, to_value_uuid TEXT,
    from_value TEXT, to_value TEXT, time TEXT, conflict_id INTEGER, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS conflicts (
    id INTEGER PRIMARY KEY AUTOINCREMENT, fact_id TEXT, episode TEXT, time TEXT,
    old_edge TEXT, new_edge TEXT, old_value_uuid TEXT, new_value_uuid TEXT,
    old_value TEXT, new_value TEXT, belief REAL, threshold REAL, decision TEXT,
    inputs TEXT, live INTEGER DEFAULT 1, recomputations TEXT DEFAULT '[]');
"""


def years_between(a: datetime, b: datetime) -> float:
    return (b - a).total_seconds() / (365.25 * 24 * 3600)


def parse(t: str) -> datetime:
    return datetime.fromisoformat(t)


class FactStore:
    def __init__(self, path: Path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    # ---------------------------------------------------------------- facts
    def fact(self, fact_id: str):
        return self.db.execute("SELECT * FROM facts WHERE fact_id=?", (fact_id,)).fetchone()

    def add_fact(self, fact_id, subject_uuid, subject_name, predicate, first_seen: datetime):
        self.db.execute(
            "INSERT OR IGNORE INTO facts(fact_id, subject_uuid, subject_name, predicate, first_seen) VALUES (?,?,?,?,?)",
            (fact_id, subject_uuid, subject_name, predicate, first_seen.isoformat()))
        self.db.commit()

    def set_mutability(self, fact_id, score: float, explanation: str):
        self.db.execute("UPDATE facts SET initial_mutability=?, mutability_explanation=? WHERE fact_id=?",
                        (score, explanation, fact_id))
        self.db.commit()

    def set_subject_name(self, fact_id, name):
        self.db.execute("UPDATE facts SET subject_name=? WHERE fact_id=? AND (subject_name IS NULL OR subject_name='')",
                        (name, fact_id))
        self.db.commit()

    # --------------------------------------------------------- observations
    def observe(self, fact_id, edge_uuid, value_uuid, value_name, time: datetime, episode, kind,
                stated_end: datetime | None = None):
        self.db.execute(
            "INSERT INTO observations(fact_id, edge_uuid, value_uuid, value_name, time, episode, kind, stated_end) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (fact_id, edge_uuid, value_uuid, value_name, time.isoformat(), episode, kind,
             stated_end.isoformat() if stated_end else None))
        self.db.commit()

    def last_seen(self, fact_id, value_uuid, before: datetime) -> datetime | None:
        row = self.db.execute(
            "SELECT MAX(time) t FROM observations WHERE fact_id=? AND value_uuid=? AND time<=? AND kind<>'past period'",
            (fact_id, value_uuid, before.isoformat())).fetchone()
        return parse(row["t"]) if row and row["t"] else None

    # ------------------------------------------------------------- accepted
    def accepted(self, fact_id):
        return self.db.execute("SELECT * FROM accepted WHERE fact_id=?", (fact_id,)).fetchone()

    def set_accepted(self, fact_id, edge_uuid, value_uuid, value_name, since: datetime):
        self.db.execute(
            "INSERT INTO accepted(fact_id, edge_uuid, value_uuid, value_name, since) VALUES (?,?,?,?,?) "
            "ON CONFLICT(fact_id) DO UPDATE SET edge_uuid=excluded.edge_uuid, value_uuid=excluded.value_uuid, "
            "value_name=excluded.value_name, since=excluded.since",
            (fact_id, edge_uuid, value_uuid, value_name, since.isoformat()))
        self.db.commit()

    # -------------------------------------------------------------- changes
    def add_change(self, fact_id, from_uuid, to_uuid, from_name, to_name, time: datetime, conflict_id):
        self.db.execute(
            "INSERT INTO changes(fact_id, from_value_uuid, to_value_uuid, from_value, to_value, time, conflict_id) "
            "VALUES (?,?,?,?,?,?,?)", (fact_id, from_uuid, to_uuid, from_name, to_name, time.isoformat(), conflict_id))
        self.db.commit()

    def deactivate_change(self, conflict_id):
        self.db.execute("UPDATE changes SET active=0 WHERE conflict_id=?", (conflict_id,))
        self.db.commit()

    def ended_periods(self, fact_id, at: datetime, exclude_conflict: int | None = None) -> dict[str, float]:
        """Per value of the fact: how sure we are, at `at`, that its period ended.
        1 if a document known at `at` states the end; otherwise the largest current
        belief of a conflict that moves away from that value (decision ignored)."""
        out: dict[str, float] = {}
        for r in self.db.execute(
                "SELECT value_uuid FROM observations WHERE fact_id=? AND kind='past period' AND stated_end IS NOT NULL "
                "AND stated_end<=? AND time<=?", (fact_id, at.isoformat(), at.isoformat())):
            out[r["value_uuid"]] = 1.0
        for r in self.db.execute(
                "SELECT id, old_value_uuid, belief FROM conflicts WHERE fact_id=? AND time<=?", (fact_id, at.isoformat())):
            if r["id"] != exclude_conflict:
                out[r["old_value_uuid"]] = max(out.get(r["old_value_uuid"], 0.0), r["belief"])
        return out

    def history_numbers(self, fact_id, predicate, at: datetime, counting: str = "accepted",
                        current_value: str | None = None, exclude_conflict: int | None = None) -> dict:
        """Counts and times for the belief inputs, using only what was known at `at`."""
        f = self.fact(fact_id)
        first = parse(f["first_seen"])
        ch = self.db.execute(
            "SELECT COUNT(*) n, MAX(time) last FROM changes WHERE fact_id=? AND active=1 AND time<=?",
            (fact_id, at.isoformat())).fetchone()
        others = self.db.execute(
            "SELECT fact_id, first_seen FROM facts WHERE predicate=? AND fact_id<>? AND first_seen<=?",
            (predicate, fact_id, at.isoformat())).fetchall()
        n_pred = self.db.execute(
            "SELECT COUNT(*) n FROM changes c JOIN facts f ON c.fact_id=f.fact_id "
            "WHERE f.predicate=? AND c.fact_id<>? AND c.active=1 AND c.time<=?",
            (predicate, fact_id, at.isoformat())).fetchone()["n"]
        last_change = parse(ch["last"]) if ch["last"] else first
        n_fact = ch["n"]
        if counting == "belief_stated":
            own = self.ended_periods(fact_id, at, exclude_conflict)
            # The current value's period is what is being judged: only a document may count it, not our beliefs.
            stated_current = self.db.execute(
                "SELECT 1 FROM observations WHERE fact_id=? AND value_uuid=? AND kind='past period' "
                "AND stated_end IS NOT NULL AND stated_end<=? AND time<=?",
                (fact_id, current_value, at.isoformat(), at.isoformat())).fetchone()
            n_fact = sum(p for v, p in own.items() if v != current_value) + (1.0 if stated_current else 0.0)
            n_pred = sum(sum(self.ended_periods(o["fact_id"], at).values()) for o in others)
        elif counting != "accepted":
            raise ValueError(f"unknown counting rule {counting!r}")
        return {
            "changes_fact": n_fact,
            "years_fact": max(years_between(first, at), 0.0),
            "changes_pred": n_pred,
            "years_pred": sum(max(years_between(parse(o["first_seen"]), at), 0.0) for o in others),
            "years_since_change": years_between(last_change, at),
        }

    # ------------------------------------------------------------ conflicts
    def add_conflict(self, **c) -> int:
        cur = self.db.execute(
            "INSERT INTO conflicts(fact_id, episode, time, old_edge, new_edge, old_value_uuid, new_value_uuid, "
            "old_value, new_value, belief, threshold, decision, inputs) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (c["fact_id"], c["episode"], c["time"].isoformat(), c["old_edge"], c["new_edge"], c["old_value_uuid"],
             c["new_value_uuid"], c["old_value"], c["new_value"], c["belief"], c["threshold"], c["decision"],
             json.dumps(c["inputs"])))
        # A newer conflict on the same fact replaces older ones for recomputation.
        self.db.execute("UPDATE conflicts SET live=0 WHERE fact_id=? AND id<>?", (c["fact_id"], cur.lastrowid))
        self.db.commit()
        return cur.lastrowid

    def live_conflict(self, fact_id):
        return self.db.execute("SELECT * FROM conflicts WHERE fact_id=? AND live=1", (fact_id,)).fetchone()

    def update_conflict(self, cid, belief, decision, record: dict):
        row = self.db.execute("SELECT recomputations FROM conflicts WHERE id=?", (cid,)).fetchone()
        recs = json.loads(row["recomputations"]) + [record]
        self.db.execute("UPDATE conflicts SET belief=?, decision=?, recomputations=? WHERE id=?",
                        (belief, decision, json.dumps(recs), cid))
        self.db.commit()

    def set_names(self, names: dict[str, str]):
        """Fill in readable names once the episode's nodes are known."""
        for uuid, name in names.items():
            for table, cols in (("accepted", ("value",)), ("changes", ("from", "to")), ("conflicts", ("old", "new"))):
                for c in cols:
                    if table == "accepted":
                        self.db.execute(f"UPDATE accepted SET value_name=? WHERE value_uuid=? AND value_name IS NULL", (name, uuid))
                    else:
                        self.db.execute(f"UPDATE {table} SET {c}_value=? WHERE {c}_value_uuid=? AND {c}_value IS NULL",
                                        (name, uuid))
            self.db.execute("UPDATE observations SET value_name=? WHERE value_uuid=? AND value_name IS NULL", (name, uuid))
            self.db.execute("UPDATE facts SET subject_name=? WHERE subject_uuid=? AND subject_name IS NULL", (name, uuid))
        self.db.commit()

    def conflicts_for_episode(self, episode) -> list[dict]:
        rows = self.db.execute("SELECT * FROM conflicts WHERE episode=? ORDER BY id", (episode,)).fetchall()
        return [dict(r) for r in rows]

    def recomputed_in_episode(self, episode) -> list[dict]:
        out = []
        for r in self.db.execute("SELECT * FROM conflicts").fetchall():
            for rec in json.loads(r["recomputations"]):
                if rec.get("episode") == episode:
                    out.append({"conflict_id": r["id"], "old_value": r["old_value"], "new_value": r["new_value"], **rec})
        return out
