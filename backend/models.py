from sqlalchemy import Column, String, DateTime, JSON, Float
from database import Base

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(String, primary_key=True)
    component_id = Column(String)
    error = Column(String)
    status = Column(String)
    created_at = Column(DateTime)
    resolved_at = Column(DateTime, nullable=True)
    
    mttr_seconds = Column(Float, nullable=True) 
    rca = Column(JSON, nullable=True)  
    signals = Column(JSON)