from sqlalchemy.orm import Session
from app.models.sync import Lead,Tracker

def create_tracker(db:Session,lead_id:str):
    lead=Lead(lead_id=lead_id)
    db.add(lead)
    db.flush()
    tracker=Tracker(lead_id=lead.id)
    db.add(tracker)
    db.commit()
    db.refresh(tracker)
    return tracker