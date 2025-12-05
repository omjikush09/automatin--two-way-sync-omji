from sqlalchemy.orm import Session
from app.models.sync import Lead,Tracker
from app.models.sync import Status_Enum

def create_tracker(db:Session,airtable_lead_id:str):
    lead=Lead(airtable_lead_id=airtable_lead_id)
    db.add(lead)
    db.flush()
    tracker=Tracker(lead_id=lead.id)
    db.add(tracker)
    db.commit()
    db.refresh(tracker)
    return tracker

def get_tracker(db:Session,lead_id:str):
    return db.query(Tracker).filter(Tracker.lead_id==lead_id).first()

def update_tracker_tags(db:Session,lead_id:str,tags:str):
    tracker=db.query(Tracker).filter(Tracker.lead_id==lead_id).first()
    if tracker:
        tracker.tags=tags
        db.commit()
        db.refresh(tracker)
    return tracker

def update_tracker_status(db:Session,tracker_id:int,status:Status_Enum):
    tracker=db.query(Tracker).filter(Tracker.id==tracker_id).first()
    if tracker:
        tracker.status=status
        db.commit()
        db.refresh(tracker)
    return tracker

def get_all_trackers(db:Session):
    return db.query(Tracker).all()