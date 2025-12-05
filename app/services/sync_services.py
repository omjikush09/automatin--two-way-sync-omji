





from pyairtable import Api
from sqlalchemy.orm import Session
from app.services.tracker_service import create_tracker
from app.services.lead_service import get_lead
from app.core.settings import settings




def sync_data(db:Session):
    api = Api(settings.ACCESS_TOKEN)
    table = api.table(settings.BASE_ID, settings.TABLE_ID)
   
    for records in table.iterate():
        for r in records:
           try:
              lead=get_lead(db,r['id'])
              if not lead:
                create_tracker(db,lead_id=r['id'])
           except Exception as e:
                print(e)    
        
   
    
