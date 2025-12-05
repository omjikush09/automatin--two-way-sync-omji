import uvicorn
from fastapi import FastAPI
from dotenv import load_dotenv
import os
from app.api.v1.sync import router as sync_router
from app.api.v1.airtable import router as airtable_router
from app.api.v1.tracker import router as tracker_router
from app.services.airtable_service import register_webhook, start_scheduler

load_dotenv()


from app.core.logger import setup_logging

app=FastAPI()

@app.on_event("startup")
async def startup_event():
    setup_logging()
    register_webhook()
    start_scheduler()

app.include_router(sync_router,tags=["sync"],prefix="/v1")
app.include_router(airtable_router,tags=["airtable"],prefix="/v1/airtable")
app.include_router(tracker_router,tags=["tracker"],prefix="/v1/tracker")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
