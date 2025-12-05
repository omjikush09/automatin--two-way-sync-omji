from app.models.sync import Lead
from sqlalchemy.orm import Session

def get_lead_by_airtable_id(db:Session, airtable_lead_id:str):
   return db.query(Lead).filter(Lead.airtable_lead_id==airtable_lead_id).first()

def get_lead_by_id(db:Session, id:int):
   return db.query(Lead).filter(Lead.id==id).first()