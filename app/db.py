import os, sqlite3, threading
DB_PATH = os.getenv("DB_PATH", "voice_agent.db")
_lock = threading.Lock()
def _conn():
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row; return c
def init_db():
    with _lock, _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, role TEXT,
            text TEXT, language TEXT, intent TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
def save(session_id, role, text, language=None, intent=None):
    with _lock, _conn() as c:
        c.execute("INSERT INTO messages(session_id,role,text,language,intent) VALUES(?,?,?,?,?)",
                  (session_id, role, text, language, intent))
def history(session_id, limit=50):
    with _conn() as c:
        rows = c.execute("SELECT role,text,language,intent,created_at FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?",
                         (session_id, limit)).fetchall()
    return [dict(r) for r in reversed(rows)]
def stats():
    with _conn() as c:
        total = c.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        sessions = c.execute("SELECT COUNT(DISTINCT session_id) FROM messages").fetchone()[0]
        handoffs = c.execute("SELECT COUNT(*) FROM messages WHERE intent='handoff' AND role='assistant'").fetchone()[0]
    return {"messages": total, "sessions": sessions, "handoffs": handoffs}
