"""Shared loopback fitting-room sequences, independent of stage and browser port."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

ROUTE = "/__local_review__/combos"
DATABASE = Path(__file__).resolve().parents[1] / "Art/_incoming/astraArt18/fitting/combos.sqlite3"


def sequences(path, operation="list", rows=None):
    if operation not in ("list", "save", "delete", "import"):
        raise ValueError("Unknown operation")
    if operation != "list":
        if not isinstance(rows, list) or (operation != "import" and len(rows) != 1):
            raise ValueError("Expected sequences")
        for row in rows:
            if not isinstance(row, list) or not row or not all(
                isinstance(name, str) and 0 < len(name) <= 256 for name in row
            ):
                raise ValueError("Expected clip names")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS combos (steps TEXT UNIQUE NOT NULL)")
        if operation != "list":
            query = {
                "save": "INSERT OR REPLACE INTO combos VALUES (?)",
                "import": "INSERT OR IGNORE INTO combos VALUES (?)",
                "delete": "DELETE FROM combos WHERE steps = ?",
            }[operation]
            db.executemany(query, ((json.dumps(row),) for row in reversed(rows)))
        return [json.loads(row[0]) for row in db.execute("SELECT steps FROM combos ORDER BY rowid DESC")]


def respond(handler):
    port = handler.server.server_port
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    host = handler.headers.get("Host")
    if not handler._is_loopback() or host not in hosts:
        return handler.send_error(403)
    op, rows = "list", None
    try:
        if handler.command == "POST":
            if (handler.headers.get("Origin") != f"http://{host}"
                    or handler.headers.get_content_type() != "application/json"):
                return handler.send_error(403)
            size = int(handler.headers.get("Content-Length", "0"))
            if not 0 < size <= 8 * 1024 * 1024:
                return handler.send_error(413)
            data = json.loads(handler.rfile.read(size))
            op, rows = data["op"], data["rows"]
        body = json.dumps(sequences(getattr(handler.server, "combo_db", DATABASE), op, rows)).encode()
    except (ValueError, TypeError, KeyError, RecursionError):
        return handler.send_error(400)
    except sqlite3.Error:
        return handler.send_error(503)
    handler.send_response(200)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Cache-Control", "no-store")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)
