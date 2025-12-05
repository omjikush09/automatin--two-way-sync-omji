
from fastapi import APIRouter,BackgroundTasks
from app.services.sync_services import sync_data
from app.db.session import SessionLocal

router=APIRouter()

def background_sync():
    db = SessionLocal()
    try:
        sync_data(db)
    except Exception as e:
        print(e)
    finally:
        db.close()

   


@router.get("/sync")
def start_sync(background_tasks:BackgroundTasks):
    background_tasks.add_task(background_sync)
    return {"message": "Sync started"}