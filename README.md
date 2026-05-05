# 🚨 Mission-Critical Incident Management System (IMS)

## 📖 Overview

This project is a simplified **Incident Management System (IMS)** designed to simulate how real-world infrastructure systems detect, group, and resolve failures.

The system focuses on handling **high volumes of error signals**, intelligently grouping related issues, and guiding them through a structured resolution process — all while maintaining performance under load.

Instead of treating every error as a separate problem, the system reduces noise and helps engineers focus on what actually matters.

---

## 🏗️ Architecture & Tech Stack

The system follows a clean 3-tier architecture:

* **Frontend:** React.js
  Used to build a simple and responsive dashboard for viewing and managing incidents.

* **Backend:** FastAPI (Python)
  Chosen for its native async support and ability to handle high concurrency efficiently.

* **Database:** PostgreSQL (with SQLAlchemy + asyncpg)
  Acts as the source of truth, ensuring reliable and structured data storage.

* **Infrastructure:** Docker & Docker Compose
  Used to run the database in a consistent and reproducible environment.

---

## 🚀 Core Features

### 1. Intelligent Debouncing

When multiple identical errors occur within a short time window, they are grouped into a single incident instead of creating duplicates.

This helps:

* Reduce alert fatigue
* Prevent database overload
* Improve clarity during failures

---

### 2. Incident Lifecycle Management

Each incident follows a strict workflow:

OPEN → INVESTIGATING → RESOLVED → CLOSED

Rules enforced by the system:

* State transitions must follow the correct order
* Incidents cannot be closed without a valid RCA

---

### 3. Root Cause Analysis (RCA)

Every incident must include:

* Root cause
* Fix applied
* Preventive measures

This ensures proper documentation and encourages learning from failures.

---

### 4. Observability (Basic Monitoring)

The system continuously tracks:

* Incoming signals per second

A background async task logs these metrics, giving visibility into system load in real time.

---

### 5. Mean Time To Repair (MTTR)

The system automatically calculates the time taken to resolve an incident — from the first signal to final resolution.

This is a key reliability metric used in real-world systems.

---

## 🛡️ Reliability & Resilience Design

### Handling High Traffic (Backpressure)

To simulate real-world spikes (like cascading failures), the system includes:

* **Rate Limiting (`slowapi`)**
  Prevents excessive requests from overwhelming the backend.

* **Debouncing Strategy**
  Instead of inserting every signal as a new record, repeated signals are grouped into existing incidents using a time window.

This approach significantly reduces database load during traffic bursts.

---

### Basic Security

* The `/rca` endpoint is protected using an API key (`X-API-Key`)
* Only authorized users can submit RCA data or finalize incidents

---

## 🛠️ Setup & Installation

### Prerequisites

* Docker Desktop (running)
* Python 3.9+
* Node.js (LTS recommended)

---

### Step 1: Start the Database

From the root directory:

```bash
docker compose up -d
```

---

### Step 2: Start Backend

```bash
cd backend
uvicorn main:app --reload
```

Backend will run at:
http://127.0.0.1:8000

API Docs:
http://127.0.0.1:8000/docs

---

### Step 3: Start Frontend

```bash
cd frontend
npm start
```

Frontend will run at:
http://localhost:3000

---

## 📌 Final Thoughts

This project was built to explore how real-world systems handle failures at scale.

Instead of focusing only on features, the goal was to understand:

* How to reduce noise during failures
* How to enforce structured resolution workflows
* How to design systems that remain stable under pressure

It’s a small system, but it reflects many of the core ideas used in production-grade infrastructure.

---
