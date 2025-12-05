import uvicorn
from fastapi import FastAPI
from dotenv import load_dotenv
import os
from app.api.v1.sync import router as sync_router

load_dotenv()


app=FastAPI()
app.include_router(sync_router,tags=["sync"],prefix="/v1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
