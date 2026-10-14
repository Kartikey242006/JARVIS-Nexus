import aiosqlite
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from datetime import datetime
from startup_dashboard import get_sys_dash



class SessionManager:
    def __init__(self,db_path="jarvis.db",thread_id="main_session"):
        self.db_path = db_path
        self.thread_id = thread_id
        self.checkpointer = None

    async def setup(self):
        """Called inside main() to ensure an event loop exists."""
        
        conn = await aiosqlite.connect(self.db_path)
        self.checkpointer = AsyncSqliteSaver(conn)
        
        # 2. Setup tables
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS session_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    thread_id TEXT,
                    timestamp TEXT,
                    milestones_count INTEGER,
                    summary TEXT
                )
            """)
            await db.commit()


    def start_session(self):
        """The 'Pre-Flight' hook: System Audit + Dashboard Render."""
        
        print("\n" + "=" * 60)
        print(get_sys_dash())

        return {"configurable": {"thread_id": self.thread_id}}

    async def end_session(self,tier="Light"):

        print("Closing session with tier {tier}")

        checkpoint = self.checkpointer.aget_tuple({"configurable": {"thread_id": self.thread_id}})
        
        if checkpoint:
            state = checkpoint.snapshot.values
            milestones = state.get("completed_milestones",[])

            import sqlite3
            conn = sqlite3.connect(self.db_path)
            
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            conn.execute(
                "INSERT INTO session_logs (thread_id, timestamp, milestones_count, summary) VALUES (?, ?, ?, ?)",
                (self.thread_id, timestamp, len(milestones), str(milestones))
            )
            conn.commit()
            conn.close()
            print(f"[LOG] Saved {len(milestones)} completed milestones to history.")
        print(f"[SESSION] Shutdown complete. Your progress is safe.")





    