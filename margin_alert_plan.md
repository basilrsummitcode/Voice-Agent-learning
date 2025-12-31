# Technical Plan: Margin Alert Automation & Voice Agent Support System

## 1. Execution Summary
This project aims to build an automated risk management and communication system for trading customers. It bridges **Google Sheets** (as the database/CRM) with **Vertex AI** (for intelligent voice escalation) to manage margin alerts.

**Core Workflow:**
1.  **Monitor**: Auto-scan a spreadsheet for margin violations (Yellow/Red/Liquidation).
2.  **Notify**: Send multi-channel alerts (WhatsApp/SMS/Email).
3.  **Escalate**: If unresolved, trigger a **Vertex AI Voice Call** (using a cloned staff voice).
4.  **Action**: Capture customer intent (Top-up/Close Position) via DTMF/Voice and log it back to the spreadsheet.

---

## 2. Infrastructure Architecture

### 2.1 High-Level Diagram
```mermaid
graph TD
    User((Customer))
    Admin((Admin))
    
    subgraph "Google Cloud Platform"
        Scheduler[Cloud Scheduler]
        Backend[Python API (Cloud Run)]
        Vertex[Vertex AI Agent (Dialogflow CX)]
        Voice[Vertex AI Custom Voice]
    end
    
    subgraph "External/Telephony"
        Twilio[Twilio/Exotel (SIP/SMS/WA)]
        SendGrid[Email Service]
    end
    
    subgraph "Data Storage"
        Sheets[Google Sheets (CRM & Logs)]
    end

    Scheduler -- "Trigger (Every 1-5m)" --> Backend
    Backend -- "Read/Write" --> Sheets
    Backend -- "Send Alerts" --> Twilio
    Backend -- "Send Emails" --> SendGrid
    
    Backend -- "Initiate Call" --> Twilio
    Twilio -- "SIP/Voice" --> Vertex
    Vertex -- "TTS Synthesis" --> Voice
    Vertex -- "Webhook (Context/Action)" --> Backend
    Backend -- "Log Decision" --> Sheets
    
    User -- "Receive SMS/WA" --> Twilio
    User -- "Voice Call" --> Twilio
    Admin -- "Manage Config/Trade" --> Sheets
```

### 2.2 Component Roles
1.  **Orchestrator (Backend API)**: The central brain. It polls data, manages state logic (Yellow vs Red vs Liquidation), and handles webhooks from the Voice Agent.
2.  **Data Layer (Google Sheets)**: Acts as the master database. Zero-setup UI for Admins.
3.  **Voice Interaction (Vertex AI)**: Handles the telephony conversation flow and intent detection.
4.  **Telephony Gateway (Twilio)**: connects the AI to the public phone network.

---

## 3. Technology Stack

| Component | Technology | Reasoning |
| :--- | :--- | :--- |
| **Backend Framework** | **FastAPI (Python 3.10+)** | High performance, native async support for I/O bound tasks (webhooks/API calls). |
| **Compute** | **Google Cloud Run** | Serverless, scales to zero, handles concurrent requests (webhooks) efficiently. |
| **Voice Intelligence** | **Vertex AI Conversation** | State-of-the-art flow management (Dialogflow CX) and native integration with Google Voice models. |
| **Voice Synthesis** | **Vertex AI Custom Voice** | Required for "Cloned Support Staff" requirement. |
| **Telephony** | **Twilio** (or Exotel) | Reliable programmable voice/SMS APIs. |
| **Database** | **Google Sheets API** | Requirement driven (no dashboard yet). |
| **Scheduler** | **Cloud Scheduler** | Reliable cron-job service to trigger the monitoring loop. |

---

## 4. Data Models (Google Sheets Schema)

The system relies on 5 specific sheets within a single Spreadsheet file.

### 4.1 `Customer_Data`
*Master record of trader status.*
*   `customer_id` (PK)
*   `name`
*   `phone_number` (E.164 format)
*   `email`
*   `margin_remaining_pct` (Updated by Visual Ace export)
*   `mt5_account_id`
*   `last_updated_ts`

### 4.2 `Threshold_Config`
*Global risk settings managed by Admin.*
*   `config_key` (e.g., 'yellow_level', 'red_level')
*   `value` (e.g., 30, 20)
*   `last_modified_by`

### 4.3 `Notification_Log`
*Audit trail of sent messages.*
*   `notification_id` (UUID)
*   `customer_id`
*   `alert_type` (Yellow/Red/Liquidation)
*   `channel` (High/Medium/Low priority)
*   `sent_ts`
*   `delivery_status` (Sent/Delivered/Read)
*   `clicked_link_ts`

### 4.4 `Call_Log`
*Voice escalation tracking.*
*   `call_id` (UUID)
*   `customer_id`
*   `trigger_reason` (Red Escalation/Liquidation)
*   `call_status` (Completed/No Answer/Failed)
*   `duration_seconds`
*   `customer_intent` (TopUp/Close/SpeakToAdmin)
*   `transcript_summary`

### 4.5 `Action_Log`
*Final decisions requiring Admin execution.*
*   `action_id`
*   `customer_id`
*   `action_required` (e.g., "CLOSE_POSITIONS")
*   `source` (Voice Agent / Link Click)
*   `status` (Pending/Done)

---

## 5. API Design (Python Backend)

### 5.1 Core Modules
1.  **`database.py`**: Manages the SQLite connection and ORM models (SQLAlchemy).
2.  **`sync_service.py`**: Handles the logic for `Sheet <-> SQLite` synchronization.
3.  **`alert_engine.py`**: Runs against **SQLite** to find margin violations.
4.  **`communication.py`**: Wrappers for Twilio/SendGrid.
5.  **`vertex_handler.py`**: Webhook logic for the Voice Agent (reads/writes to SQLite).

### 5.2 Endpoints

**A. Background Tasks (Chronos)**
`GET /cron/sync`
*   **Action**: PULLs fresh customer data from Sheets to SQLite. PUSHES pending logs from SQLite to Sheets.

`GET /cron/monitor`
*   **Action**: Scans **SQLite** for violators. Triggers alerts/calls. Updates SQLite state.

**B. Voice Agent Webhooks**
`POST /webhook/voice/context`
*   **Input**: `{ session_id, caller_phone_number }`
*   **Action**: fast lookup in **SQLite**. Returns customer context.

`POST /webhook/voice/action`
*   **Action**: Logs intent to **SQLite** `action_log` table. (Sync Engine will later push this to Sheets).

---

## 6. Vertex AI Agent Design

**Platform**: Vertex AI Agent Builder (Conversation)

### 6.1 Flow Structure
1.  **Default Start Flow**:
    *   **Webhook**: Fetch User Context.
    *   **Route**: If `margin < liquidation` -> Go to `Liquidation_Page`. Else Go to `Warning_Page`.
2.  **Warning_Page**:
    *   **Speak**: "Hello $name, this is Advisory Next. Your margin is at $margin. This is a critical alert."
    *   **Menu**: "Press 1 to deposit funds. Press 2 to close positions. Press 3 for an agent."
    *   **Routes**: DTMF 1 -> `Log_Decision('TopUp')`. DTMF 2 -> `Log_Decision('Close')`.
3.  **Liquidation_Page**:
    *   **Speak**: "Urgent. Your account is entering liquidation mode..."
    *   **Action**: Log call as 'Delivered'.

### 6.2 Voice Cloning
*   **Resource**: Vertex AI Custom Voice.
*   **Input**: 50+ utterances recorded by the staff member.
*   **Training**: Train via Vertex AI Console.
*   **Usage**: The Agent's `Voice Selection` setting will point to this model ID.

---

## 7. Implementation Roadmap

### Phase 1: Foundation & Data (Week 1)
*   [ ] Setup Google Cloud Project & Service Accounts.
*   [ ] Create Google Sheets schema.
*   [ ] Build Basic FastAPI wrapper for Sheets Read/Write.

### Phase 2: Alert Engine (Week 2)
*   [ ] Implement logic: Monitor Loop -> Compare Thresholds.
*   [ ] Integrate Twilio SMS/WhatsApp API.
*   [ ] Test "Yellow" and "Red" alert triggers (Text only).

### Phase 3: Voice Intelligence (Week 3)
*   [ ] Configure Vertex AI Agent (Flows & Intents).
*   [ ] Train Custom Voice Model.
*   [ ] Implement Webhook to inject Sheet data into Calls.
*   [ ] Test Telephony connection (Twilio <-> Vertex).

### Phase 4: Integration & Logging (Week 4)
*   [ ] Connect "Escalation Logic" (If no SMS reply -> Trigger Call).
*   [ ] Ensure all actions (DTMF presses) log back to Sheets.
*   [ ] End-to-end testing with dummy data.

---

## 8. Security & Risks

1.  **Data Privacy**: Phone numbers/Financial info in Sheets. **Mitigation**: Restrict Sheet access to specific Service Account and Admin emails only.
2.  **Voice Cloning Ethics**: **Mitigation**: Explicit consent from the staff member being cloned. Watermarking if required by regulation.
3.  **API Rate Limits**: Google Sheets has limits (read/write per minute). **Mitigation**: Implement exponential backoff and batch writes in the Python backend.
