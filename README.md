# Lead & Work Tracker Sync

## Overview

It integrates **Airtable** (acting as the Lead Tracker) with a custom **PostgreSQL** database (acting as the internal Work Tracker).

The system ensures that when a lead is created or qualified in Airtable, it is automatically tracked in the internal work system. Conversely, as work progresses in the internal system, the status is reflected back in Airtable

**Tools Integrated:**

* **Airtable:** Lead capture and status management.
* **FastAPI:** Backend API and webhook handler.
* **PostgreSQL:** Persistent storage for work items (Trackers).
* **PyAirtable:** Python client for Airtable API.
* **APScheduler:** Background task scheduling.
* **Alembic:** Database migrations.

---

## Architecture & Flow

The system employs a webhook-driven architecture for real-time updates from Airtable and a RESTful API for updates from the Work Tracker.

### Data Flow

```mermaid
graph TD
    A[Airtable (Lead Tracker)] <-->|Bidirectional Sync| B(FastAPI Backend)
    B <-->|Persistence| C[(PostgreSQL DB)]
  
    subgraph "Flow Details"
    A --(1) New Record Webhook--> B
    B --(2) Create Lead & Tracker--> C
    A --(3) Status Change Webhook--> B
    B --(4) Update Tracker Tag/Status--> C
    B --(5) API Status Update--> A
    end
```

1. **Lead Creation**: A new record in Airtable triggers a webhook. The backend creates a corresponding `Lead` and `Tracker` (Status: TODO) in PostgreSQL.
2. **Qualifying Leads**: Changing a lead's status to "QUALIFIED" in Airtable updates the internal Tracker with a 'qualified' tag.
3. **Work Progress**: Updating the Tracker status to `IN_PROGRESS` internally updates the Airtable record to "QUALIFIED" (ensuring consistency).
4. **Completion**: Updating the Tracker status to `DONE` internally updates the Airtable record to "CONTACTED" (or final state).

---

## Setup Instructions

### 1. Prerequisites & Account Creation

* **Airtable**:

  * Create a free account at [airtable.com](https://airtable.com).
  * Create a new **Base** and a **Table** (e.g., "Leads").
  * Add a Single Select column named **Status** (Options: `TODO`, `QUALIFIED`, `CONTACTED`).
  * Note your **Base ID** and **Table ID** (found in the URL: `https://airtable.com/appBaseId/tblTableId/...`).
  * Generate a **Personal Access Token (PAT)** with scopes `data.records:read`, `data.records:write`, `webhook:manage` in the Developer Hub.
* **PostgreSQL**:

  * Install PostgreSQL locally or use a cloud provider (e.g., Supabase, Neon).
  * Create a database (e.g., `lead_tracker`).

### 2. Configuration

Create a `.env` file in the root directory:

```bash
DATABASE_URL=postgresql://user:password@localhost/lead_tracker
AIRTABLE_ACCESS_TOKEN=pat_...
AIRTABLE_BASE_ID=app...
AIRTABLE_TABLE_ID=tbl...
# The Field ID of the Status column in Airtable (starts with 'fld...')
AIRTABLE_WEBHOOK_COLUMN_ID=fld... 
# Public URL where Airtable can reach your local instance (use ngrok for local dev)
NOTIFICATION_URL=https://your-ngrok-url.ngrok-free.app
```

> **Note on Local Development**: Since Airtable webhooks need to reach your localhost, use a tool like **ngrok** to expose port 8000.
> `ngrok http 8000` -> Copy the https URL to `NOTIFICATION_URL`.

### 3. Installation

This project uses `pyproject.toml` for dependency management. You can install dependencies using `pip` or `uv`.

**Using pip:**

```bash
pip install .
```

**Using uv (Recommended):**

```bash
uv sync
```

### 4. Database Migration

Initialize the database schema using Alembic:

```bash
alembic upgrade head
```

---

## Usage

### Running the Application

Start the server:

```bash
uvicorn main:app --reload
```

* The app will automatically register the Airtable webhook on startup.
* Access API docs at `http://localhost:8000/docs`.

### Simulating the Flow

1. **Lead Creation Sync:**

   * Go to Airtable and create a new row.
   * Check the backend logs or DB; a new `Tracker` should be created.
2. **Update Sync (Airtable -> App):**

   * In Airtable, change the `Status` column to `QUALIFIED`.
   * The internal Tracker will receive a "QUALIFIED" tag.
3. **Update Sync (App -> Airtable):**

   * Use `curl` or Swagger UI to update the tracker status:

   ```bash
   curl -X 'POST' \
     'http://localhost:8000/v1/tracker/change-status' \
     -H 'Content-Type: application/json' \
     -d '{
       "tracker_id": 1,
       "status": "DONE"
     }'
   ```

   * Check Airtable; the record status should update to `CONTACTED`.
4. **Manual Sync Trigger:**

   * If webhooks miss (e.g., downtime), trigger a manual sync:

   ```bash
   curl http://localhost:8000/v1/sync
   ```

---

## Assumptions & Limitations

* **Single Table Sync:** The system currently syncs a single specified table in Airtable.
* **Status Mapping:** There is a hardcoded mapping between Airtable statuses (QUALIFIED, CONTACTED) and Internal statuses (IN_PROGRESS, DONE).
* **Public URL**: Webhooks require the application to be publicly accessible (e.g., via ngrok) to function.
* **Conflict Resolution**: The last write generally wins. There is no complex conflict merging strategy.

## Error Handling & Idempotency

* **Webhooks**: We store a `cursor` for Airtable webhooks. If the service restarts, it resumes reading events from the last known cursor, ensuring no events are missed.
* **Idempotency**: The `process_record` function checks if a Lead/Tracker already exists before creating one, preventing duplicate duplicates.
* **Retries**: Webhook registration logic acts as an initialization check. If the webhook is deleted in Airtable, the system detects it and re-registers.

## AI Usage Notes

This codebase was co-developed with **Antigravity** (Google DeepMind). The AI assisted in:

* Implementing the FastAPI backend and SQLAlchemy models.
* Debugging webhook logic and Alembic migrations.
* Generating this documentation.
