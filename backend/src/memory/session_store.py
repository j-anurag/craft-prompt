import uuid
from datetime import datetime, timedelta
from src.utils.config_loader import get_config
from src.utils.logger import get_logger

logger = get_logger(__name__)

class SessionStore:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SessionStore, cls).__new__(cls)
            cls._instance.sessions = {}
        return cls._instance

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())
        now = datetime.utcnow()
        
        self.sessions[session_id] = {
            "session_id": session_id,
            "created_at": now,
            "last_active": now,
            "history": [],
            "files": [],
            "context_summary": ""
        }
        
        logger.info(f"Created session {session_id}")
        return session_id

    def get_session(self, session_id: str) -> dict | None:
        return self.sessions.get(session_id)

    def add_turn(self, session_id: str, role: str, content: str):
        session = self.get_session(session_id)
        if not session:
            return
            
        config = get_config()
        max_history_turns = config.get("memory", {}).get("max_history_turns", 20)
        
        session["history"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow()
        })
        
        session["last_active"] = datetime.utcnow()
        
        if len(session["history"]) > max_history_turns:
            session["history"] = session["history"][-max_history_turns:]
            
        logger.info(f"Added turn for role {role} in session {session_id}")

    def add_file(self, session_id: str, filename: str):
        session = self.get_session(session_id)
        if not session:
            return
            
        if filename not in session["files"]:
            session["files"].append(filename)
            session["last_active"] = datetime.utcnow()
            logger.info(f"Added file {filename} to session {session_id}")

    def set_context_summary(self, session_id: str, summary: str):
        session = self.get_session(session_id)
        if not session:
            return
            
        session["context_summary"] = summary
        session["last_active"] = datetime.utcnow()
        logger.info(f"Updated context summary for session {session_id}")

    def get_history_text(self, session_id: str) -> str:
        session = self.get_session(session_id)
        if not session:
            return ""
            
        lines = []
        for turn in session["history"]:
            role = turn["role"].capitalize()
            content = turn["content"]
            timestamp = turn.get("timestamp")
            if timestamp:
                ts_str = timestamp.isoformat()
                lines.append(f"[{ts_str}] {role}: {content}")
            else:
                lines.append(f"{role}: {content}")
            
        return "\n".join(lines) + "\n"

    def get_full_session(self, session_id: str) -> dict | None:
        session = self.get_session(session_id)
        if not session:
            return None
        
        # Format timestamps as isoformat
        result = session.copy()
        if "created_at" in result and isinstance(result["created_at"], datetime):
            result["created_at"] = result["created_at"].isoformat()
        if "last_active" in result and isinstance(result["last_active"], datetime):
            result["last_active"] = result["last_active"].isoformat()
            
        history = []
        for turn in result["history"]:
            t = turn.copy()
            if "timestamp" in t and isinstance(t["timestamp"], datetime):
                t["timestamp"] = t["timestamp"].isoformat()
            history.append(t)
        result["history"] = history
        return result

    def list_sessions(self) -> list[dict]:
        sessions_list = []
        for sid, session in self.sessions.items():
            sessions_list.append({
                "session_id": sid,
                "created_at": session["created_at"].isoformat() if isinstance(session["created_at"], datetime) else session["created_at"],
                "last_active": session["last_active"].isoformat() if isinstance(session["last_active"], datetime) else session["last_active"],
                "turn_count": len(session["history"]),
                "file_count": len(session["files"])
            })
        sessions_list.sort(key=lambda x: x["last_active"], reverse=True)
        return sessions_list

    def delete_session(self, session_id: str) -> bool:
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session {session_id}")
            return True
        return False

    def cleanup_expired(self):
        config = get_config()
        ttl_minutes = config.get("memory", {}).get("session_ttl_minutes", 60)
        cutoff = datetime.utcnow() - timedelta(minutes=ttl_minutes)
        
        expired_ids = []
        for sid, session in self.sessions.items():
            if session["last_active"] < cutoff:
                expired_ids.append(sid)
                
        for sid in expired_ids:
            del self.sessions[sid]
            logger.info(f"Cleaned up expired session {sid}")

session_store = SessionStore()
