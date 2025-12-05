





from pyairtable import Api
from sqlalchemy.orm import Session
from app.services.tracker_service import create_tracker
from app.services.lead_service import get_lead_by_airtable_id
from app.core.settings import settings




def process_record(db: Session, record_id: str):
    try:
        lead = get_lead_by_airtable_id(db, record_id)
        if not lead:
            create_tracker(db, airtable_lead_id=record_id)
    except Exception as e:
        logger.error(f"Error processing record {record_id}: {e}")


def sync_data(db:Session):
    api = Api(settings.ACCESS_TOKEN)
    table = api.table(settings.AIRTABLE_BASE_ID, settings.AIRTABLE_TABLE_ID)
   
    for records in table.iterate():
        for r in records:
           process_record(db, r['id'])    
        
   
    
