"""
Database models and setup for Activity Monitoring System
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()

class BrowserActivity(Base):
    """Browser activity logs"""
    __tablename__ = 'browser_activity'
    
    id               = Column(Integer, primary_key=True)
    computer_name    = Column(String(100))
    url              = Column(Text)
    title            = Column(String(500))
    is_incognito     = Column(Boolean, default=False)
    # ── visit timing ─────────────────────────────────────────────────────────
    session_id       = Column(String(100), nullable=True, index=True)  # unique per page visit
    start_time       = Column(DateTime, nullable=True)
    last_seen_time   = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, default=0)
    # ── legacy field kept for backwards compat ────────────────────────────────
    timestamp        = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id':               self.id,
            'computer_name':    self.computer_name,
            'url':              self.url,
            'title':            self.title,
            'is_incognito':     self.is_incognito,
            'session_id':       self.session_id,
            'start_time':       self.start_time.isoformat()     if self.start_time     else None,
            'last_seen_time':   self.last_seen_time.isoformat() if self.last_seen_time else None,
            'duration_seconds': self.duration_seconds or 0,
            'timestamp':        self.timestamp.isoformat()
        }


class AppActivity(Base):
    """Application usage logs"""
    __tablename__ = 'app_activity'
    
    id               = Column(Integer, primary_key=True)
    computer_name    = Column(String(100))
    app_name         = Column(String(200))
    process_name     = Column(String(200))
    window_title     = Column(String(500))
    duration_seconds = Column(Integer)
    timestamp        = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id':               self.id,
            'computer_name':    self.computer_name,
            'app_name':         self.app_name,
            'process_name':     self.process_name,
            'window_title':     self.window_title,
            'duration_seconds': self.duration_seconds,
            'timestamp':        self.timestamp.isoformat()
        }


class FileActivity(Base):
    """File operation logs"""
    __tablename__ = 'file_activity'
    
    id            = Column(Integer, primary_key=True)
    computer_name = Column(String(100))
    event_type    = Column(String(50))
    file_path     = Column(Text)
    file_type     = Column(String(50))
    timestamp     = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id':            self.id,
            'computer_name': self.computer_name,
            'event_type':    self.event_type,
            'file_path':     self.file_path,
            'file_type':     self.file_type,
            'timestamp':     self.timestamp.isoformat()
        }


class TerminalActivity(Base):
    """Terminal command logs"""
    __tablename__ = 'terminal_activity'
    
    id                = Column(Integer, primary_key=True)
    computer_name     = Column(String(100))
    shell_type        = Column(String(50))
    command           = Column(Text)
    working_directory = Column(Text)
    timestamp         = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id':                self.id,
            'computer_name':     self.computer_name,
            'shell_type':        self.shell_type,
            'command':           self.command,
            'working_directory': self.working_directory,
            'timestamp':         self.timestamp.isoformat()
        }


class SystemInfo(Base):
    """System information logs"""
    __tablename__ = 'system_info'
    
    id            = Column(Integer, primary_key=True)
    computer_name = Column(String(100))
    os_version    = Column(String(200))
    username      = Column(String(100))
    ip_address    = Column(String(50))
    timestamp     = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id':            self.id,
            'computer_name': self.computer_name,
            'os_version':    self.os_version,
            'username':      self.username,
            'ip_address':    self.ip_address,
            'timestamp':     self.timestamp.isoformat()
        }


# ── Database setup ────────────────────────────────────────────────────────────
DATABASE_URL = 'sqlite:///activity_monitor.db'


def _migrate(engine):
    """
    Safely add new columns to browser_activity for existing databases.
    Runs on every startup; skips columns that already exist.
    """
    with engine.connect() as conn:
        result   = conn.execute(text("PRAGMA table_info(browser_activity)"))
        existing = {row[1] for row in result.fetchall()}

        migrations = [
            ("session_id",       "VARCHAR(100)"),
            ("start_time",       "DATETIME"),
            ("last_seen_time",   "DATETIME"),
            ("duration_seconds", "INTEGER DEFAULT 0"),
        ]
        for col_name, col_def in migrations:
            if col_name not in existing:
                conn.execute(text(
                    f"ALTER TABLE browser_activity ADD COLUMN {col_name} {col_def}"
                ))
                print(f"[DB migration] Added column: browser_activity.{col_name}")

        # Create index on session_id if it doesn't exist
        conn.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_browser_activity_session_id "
            "ON browser_activity (session_id)"
        ))
        conn.commit()


def init_db():
    """Initialize the database and apply any pending migrations."""
    engine = create_engine(DATABASE_URL, echo=False)
    Base.metadata.create_all(engine)
    _migrate(engine)
    return engine


def get_session():
    """Get a database session."""
    engine = create_engine(DATABASE_URL, echo=False)
    Session = sessionmaker(bind=engine)
    return Session()
