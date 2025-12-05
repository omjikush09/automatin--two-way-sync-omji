
from app.schemas.tracker import ChangeTrackerStatus, TrackerResponse
from app.models.sync import Status_Enum
from fastapi import APIRouter, Depends
from app.services.tracker_service import update_tracker_status, get_all_trackers
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.services.airtable_service import update_airtable_lead
from app.models.sync import Tracker,Lead
from app.core.logger import logger
from app.services.lead_service import get_lead_by_id
from typing import List

router = APIRouter()

@router.get("/", response_model=List[TrackerResponse])
def get_trackers(db: Session = Depends(get_db)):
    return get_all_trackers(db)

@router.post("/change-status")
def change_status_of_tracker(change_tracker:ChangeTrackerStatus,db:Session = Depends(get_db)):
    logger.info(f"Change tracker status: {change_tracker}")
    try:    
        tracker:Tracker=update_tracker_status(db,change_tracker.tracker_id,change_tracker.status)
        logger.info(f"Tracker status changed for lead {tracker.id} to {change_tracker.status}")
        airtable_lead:Lead=get_lead_by_id(db,tracker.lead_id)
        #update airtable lead
        if tracker:
            if change_tracker.status==Status_Enum.IN_PROGRESS:
                update_airtable_lead(airtable_lead.airtable_lead_id,"QUALIFIED")
            if change_tracker.status==Status_Enum.DONE:     
                update_airtable_lead(airtable_lead.airtable_lead_id,"CONTACTED")
    except Exception as e:
        return {"status":"error","message":str(e)}
    return {"status":"ok"}