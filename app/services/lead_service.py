from app.models.sync import Lead
from sqlalchemy.orm import Session

def get_lead(db:Session, lead_id:str):
   return db.query(Lead).filter(Lead.lead_id==lead_id).first()
