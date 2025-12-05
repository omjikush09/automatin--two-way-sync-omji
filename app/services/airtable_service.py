import logging
from apscheduler.schedulers.background import BackgroundScheduler
from pyairtable import Api
from app.core.settings import settings
from app.models.airtable import AirtableWebhook
from app.models.sync import Lead, Status_Enum
from app.db.session import SessionLocal
from app.services.sync_services import process_record
from app.services.tracker_service import update_tracker_tags, update_tracker_status
from app.services.lead_service import get_lead_by_airtable_id

logger = logging.getLogger(__name__)
api = Api(settings.AIRTABLE_ACCESS_TOKEN)
# Scheduler instance
scheduler = BackgroundScheduler()

def get_db():
    return SessionLocal()

def process_webhook_notification(webhook_id: str):
    db = get_db()
    try:
        webhook_record = db.query(AirtableWebhook).filter_by(webhook_id=webhook_id).first()
        if not webhook_record:
            logger.warning(f"Received notification for unknown webhook: {webhook_id}")
            return
            
       
        
        try:
             # Find the webhook object
             base=api.base(settings.AIRTABLE_BASE_ID)
             wh = base.webhook(webhook_id)
        except Exception:
             logger.error(f"Webhook {webhook_id} not reachable in Airtable")
             return

        cursor = webhook_record.cursor
        last_cursor = cursor
        
        # Iterate over payloads
        # payloads() yields objects with attributes.
        # We assume standard payload structure.
        
        for payload in wh.payloads(cursor=cursor):
  
            # Update last known cursor
            if payload.cursor > last_cursor:
                last_cursor = payload.cursor
            
            
            changed_tables = getattr(payload, "changed_tables_by_id", {})
            
            
            if settings.AIRTABLE_TABLE_ID in changed_tables:
                table_data = changed_tables[settings.AIRTABLE_TABLE_ID]
                
                # Check created records
                created_records = table_data.get("created_records_by_id", {}) if isinstance(table_data, dict) else getattr(table_data, "created_records_by_id", {})
                # Check changed records if needed (user only asked for new record and change in specific column)
                changed_records = table_data.get("changed_records_by_id", {}) if isinstance(table_data, dict) else getattr(table_data, "changed_records_by_id", {})
        
                record_ids = list(created_records.keys()) + list(changed_records.keys())
            
                for record_id in record_ids:
           
                    logger.info(f"Processing record change: {record_id}")
                    
                    if record_id in created_records:
                        process_record(db, record_id)
                        logger.info(f"Created tracker for new record: {record_id}")
                    
                    if record_id in changed_records:
                        record_change = changed_records[record_id]
                        current = getattr(record_change, "current", None) or record_change.get("current")
                        logger.info(current)
                        if current:
                            cell_values = getattr(current, "cell_values_by_field_id", None) or current.get("cell_values_by_field_id")
                            if cell_values and settings.AIRTABLE_WEBHOOK_COLUMN_ID in cell_values:
                                field_value = cell_values[settings.AIRTABLE_WEBHOOK_COLUMN_ID]
                                status_name = field_value.get("name") if isinstance(field_value, dict) else field_value
                                if status_name == "QUALIFIED":
                                    lead = get_lead_by_airtable_id(db,record_id)
                                    if lead:
                                        if lead.tracker:
                                            existing_tags = lead.tracker.tags or ""
                                            if "QUALIFIED" not in existing_tags:
                                                new_tags = (existing_tags + ",QUALIFIED").strip(",")
                                                update_tracker_tags(db, lead.id, new_tags)
                                                logger.info(f"Added 'QUALIFIED' tag to tracker for lead {record_id}")
                                        else:
                                            logger.warning(f"No tracker found for lead {record_id}")
                                    else:
                                        logger.warning(f"No lead found for airtable id {record_id}")

                                if status_name == "CONTACTED":
                                    lead = get_lead_by_airtable_id(db,record_id)
                                    if lead:
                                        if lead.tracker:
                                            update_tracker_status(db, lead.tracker.id, Status_Enum.DONE)
                                            logger.info(f"Updated tracker status to DONE for lead {record_id}")
                                        else:
                                            logger.warning(f"No tracker found for lead {record_id}")
                                    else:
                                        logger.warning(f"No lead found for airtable id {record_id}")

             
        
        # Update cursor in DB
        if last_cursor > webhook_record.cursor:
            webhook_record.cursor = last_cursor + 1
            db.commit()
            logger.info(f"Updated webhook cursor to {last_cursor + 1}")

    except Exception as e:
        logger.error(f"Error processing webhook notification: {e}")
    finally:
        db.close()

def register_webhook():
    db = get_db()
    try:
  
        base = api.base(settings.AIRTABLE_BASE_ID)
        
        webhook_record = db.query(AirtableWebhook).first()
        
        if webhook_record:
            # Verify if webhook exists in Airtable
            try:
                base.webhook(webhook_record.webhook_id)
                logger.info(f"Webhook verified in Airtable: {webhook_record.webhook_id}")
            except Exception:
                logger.warning(f"Webhook {webhook_record.webhook_id} not found in Airtable. Removing from DB to re-register.")
                db.delete(webhook_record)
                db.commit()
                webhook_record = None # Set to None to trigger re-registration
        else:
            logger.info("Registering new webhook...")
            
           
            filters = {
                "dataTypes": ["tableData"],
                "recordChangeScope": settings.AIRTABLE_TABLE_ID
            }
            
            if settings.AIRTABLE_WEBHOOK_COLUMN_ID:
                filters["watchDataInFieldIds"] = [settings.AIRTABLE_WEBHOOK_COLUMN_ID]
            
            spec = {
                "options": {
                    "filters": filters
                }
            }
            
            # Ensure NOTIFICATION_URL is set
            if not settings.NOTIFICATION_URL:
                 logger.error("NOTIFICATION_URL is not set in settings")
                 return
            
            # Construct full URL
            # Removing trailing slash if present
            base_url = settings.NOTIFICATION_URL.rstrip("/")
            webhook_url = f"{base_url}/v1/airtable/webhook"

            wh_response = base.add_webhook(webhook_url, spec)
            
            new_wh = AirtableWebhook(webhook_id=wh_response.id, mac_secret_base64=wh_response.mac_secret_base64, cursor=1)
            db.add(new_wh)
            db.commit()
            logger.info(f"Registered webhook {wh_response.id} with URL {webhook_url}")

    except Exception as e:
        logger.error(f"Failed to register webhook: {e}")
    finally:
        db.close()

def refresh_webhook_job():
    db = get_db()
    try:
        webhook_record = db.query(AirtableWebhook).first()
        if webhook_record:
            
             base = api.base(settings.AIRTABLE_BASE_ID)
             # Retrieve and refresh
             # base.webhook(id) returns a Webhook object. It iterates through all webhooks to find the match.
             wh = base.webhook(webhook_record.webhook_id)
             if wh:
                wh.extend_expiration()
                logger.info(f"Refreshed webhook {webhook_record.webhook_id}")
             else:
                logger.warning(f"Webhook {webhook_record.webhook_id} not found in Airtable")
    except Exception as e:
        logger.error(f"Error refreshing webhook: {e}")
    finally:
        db.close()

def start_scheduler():
    # Refresh every 6 days
    scheduler.add_job(refresh_webhook_job, 'interval', days=6)
    scheduler.start()



def update_airtable_lead(airtable_lead_id:str,status:str):
    try:
        table=api.table(settings.AIRTABLE_BASE_ID,settings.AIRTABLE_TABLE_ID)  
        record=table.update(record_id=airtable_lead_id,fields={settings.AIRTABLE_WEBHOOK_COLUMN_ID:status})
        logger.info(f"Updated airtable lead {airtable_lead_id} to {status}")
        return record
    except Exception as e:
        logger.error(f"Error updating airtable lead: {e}")
        return None