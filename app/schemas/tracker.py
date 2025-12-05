from app.models.sync import Status_Enum
from pydantic import BaseModel

class ChangeTrackerStatus(BaseModel):
    tracker_id: int
    status: Status_Enum

class TrackerResponse(BaseModel):
    id: int
    status: Status_Enum
    tags: str | None
    lead_id: int

    class Config:
        from_attributes = True