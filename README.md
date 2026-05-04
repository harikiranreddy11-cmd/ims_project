# 🚨 Mission-Critical Incident Management System (IMS)

## 📖 Overview
This repository contains a resilient, 3-tier Incident Management System (IMS) designed to ingest high-volume error signals, intelligently debounce related failures, alert responders, and enforce a strict resolution workflow requiring a Root Cause Analysis (RCA). 

This project was built to handle sudden spikes in traffic (simulating cascading system failures) without crashing, utilizing asynchronous processing and intelligent database querying.

## 🏗️ Architecture & Tech Stack Choices
* **Frontend:** React.js (Chosen for rapid, responsive UI state management).
* **Backend Engine:** Python / FastAPI (Chosen for native async support, high concurrency, and fast execution).
* **Database / Source of Truth:** PostgreSQL via SQLAlchemy and `asyncpg` (Chosen for strict transactional integrity and relational state management).
* **Infrastructure:** Docker & Docker Compose (For reproducible, containerized database environments).

## 🚀 Key Features Implemented
1. **Intelligent Debouncing:** Groups rapid, repeated error signals (e.g., 50 signals/sec for the same component) into a single, manageable Incident ticket to prevent database overload.
2. **Strict State Management:** Enforces the incident lifecycle (OPEN → RESOLVED → CLOSED). The system natively rejects attempts to close an incident without a valid RCA.
3. **Automated MTTR:** Automatically calculates Mean Time To Repair (MTTR) in seconds from the first signal to the final RCA submission.
4. **Live Observability:** Runs a background async task to print real-time ingestion metrics (Signals/sec) to the console.

## 🛡️ Bonus Implementations: Security & Resilience
* **Handling Backpressure & Cascading Failures:** 
  To handle bursts of up to 10,000 signals/sec, the system implements two layers of defense. First, it uses an aggressive **Rate Limiter (`slowapi`)** on the ingestion endpoint to drop excessive requests. Second, it utilizes **Debouncing** by querying the database for currently OPEN incidents within a 10-second window, appending raw signals to a JSON array rather than executing expensive, separate row-inserts for every single error.
* **API Key Authentication:** 
  The `/rca` endpoint is secured behind a custom `X-API-Key` header requirement to ensure only authorized Site Reliability Engineers can alter the state of an incident and submit official RCA reports.

---

## 🛠️ Setup & Installation Instructions

### Prerequisites
* Docker Desktop installed and running.
* Python 3.9+ installed.
* Node.js installed.

### Step 1: Start the Database
Navigate to the root directory and start the PostgreSQL container:
```bash
docker compose up -d
