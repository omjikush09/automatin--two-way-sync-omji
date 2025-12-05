from fastapi import APIRouter, Request, Depends, HTTPException, BackgroundTasks
from app.db.session import get_db
from sqlalchemy.orm import Session
from pyairtable.models import WebhookNotification
from app.models.airtable import AirtableWebhook
from app.services.airtable_service import process_webhook_notification
from app.core.settings import settings
import logging
import json

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/webhook")
async def airtable_webhook(request: Request, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    try:
        # Get raw body for verification
        body_bytes = await request.body()
        body_str = body_bytes.decode("utf-8")
        
        try:
            payload = json.loads(body_str)
        except json.JSONDecodeError:
            return {"status": "ignored", "reason": "invalid json"}
        
        # The body contains { "webhook": { "id": "..." }, ... }
        webhook_data = payload.get("webhook", {})
        webhook_id = webhook_data.get("id")
        
        if not webhook_id:
            return {"status": "ignored", "reason": "no webhook data"}
            
        # Verify it matches expected webhook
        webhook_record = db.query(AirtableWebhook).filter(AirtableWebhook.webhook_id == webhook_id).first()
        
        if not webhook_record:
            logger.warning(f"Received webhook for unknown ID: {webhook_id}")
            return {"status": "ignored", "reason": "unknown webhook"}
            
        if webhook_record.mac_secret_base64:
            try:
                # Validate signature
                WebhookNotification.from_request(body_str, dict(request.headers), webhook_record.mac_secret_base64)
                logger.info(f"Verified webhook signature for {webhook_id}")
            except Exception as e:
                logger.error(f"Invalid webhook signature: {e}")
                raise HTTPException(status_code=401, detail="Invalid signature")
        else:
             logger.warning(f"No secret found for webhook {webhook_id}, skipping validation. Consider re-registering.")

        # We can run this in background to avoid timeout
        background_tasks.add_task(process_webhook_notification, webhook_id)
        
        return {"status": "ok"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error handling webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
