"""Database schema and connection management"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, DateTime, Integer, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from src.config import settings

Base = declarative_base()


class K8sEvent(Base):
    """Kubernetes event model"""
    
    __tablename__ = "k8s_events"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    cluster_name = Column(String(255), nullable=False)
    namespace = Column(String(255), nullable=False, index=True)
    resource_kind = Column(String(100), nullable=False)
    resource_name = Column(String(255), nullable=False)
    event_type = Column(String(50), nullable=False)  # Normal, Warning, Error
    reason = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    first_seen = Column(DateTime, nullable=False)
    count = Column(Integer, default=1)
    
    def __repr__(self):
        return f"<K8sEvent {self.namespace}/{self.resource_kind}/{self.resource_name} {self.event_type}>"


class DatabaseManager:
    """Database connection and session management"""
    
    def __init__(self):
        self.engine = create_engine(
            settings.database_url,
            echo=settings.agent_verbose
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
    
    def create_tables(self):
        """Create all tables if they don't exist"""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        """Get a database session"""
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    def insert_event(
        self,
        cluster_name: str,
        namespace: str,
        resource_kind: str,
        resource_name: str,
        event_type: str,
        reason: str,
        message: str,
        timestamp: Optional[datetime] = None,
        first_seen: Optional[datetime] = None
    ):
        """Insert a K8s event into the database"""
        session = next(self.get_session())
        
        if timestamp is None:
            timestamp = datetime.utcnow()
        if first_seen is None:
            first_seen = timestamp
        
        event = K8sEvent(
            timestamp=timestamp,
            cluster_name=cluster_name,
            namespace=namespace,
            resource_kind=resource_kind,
            resource_name=resource_name,
            event_type=event_type,
            reason=reason,
            message=message,
            first_seen=first_seen,
            count=1
        )
        
        session.add(event)
        session.commit()
        session.close()
        
        return event


# Global database manager instance
db_manager = DatabaseManager()
