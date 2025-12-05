
from unittest.mock import patch
from app.models.sync import Lead, Tracker, Status_Enum

def test_get_trackers_empty(client):
    response = client.get("/v1/tracker/")
    assert response.status_code == 200
    assert response.json() == []

def test_get_trackers_with_data(client, db_session):
    # Setup data
    lead = Lead(airtable_lead_id="rec123")
    db_session.add(lead)
    db_session.commit()
    
    tracker = Tracker(lead_id=lead.id, status=Status_Enum.TODO, tags="")
    db_session.add(tracker)
    db_session.commit()
    
    response = client.get("/v1/tracker/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == tracker.id
    assert data[0]["status"] == "TODO"
    assert data[0]["lead_id"] == lead.id


