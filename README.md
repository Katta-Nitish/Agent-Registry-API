# 🤖 Agent Registry API

> A lightweight FastAPI service for registering, discovering, and tracking usage of AI agents.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [API Endpoints](#api-endpoints)
- [Data Models](#data-models)
- [Getting Started](#getting-started)
- [Known Issues & Bug Fixes](#known-issues--bug-fixes)
- [Design Questions](#design-questions)

---

## Overview

**Agent Registry API** is a RESTful backend built with **FastAPI** that acts as a central hub for AI agent management. It allows agents to register themselves, be discovered through search, and have their inter-agent usage tracked — with idempotency built in to prevent duplicate logging.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🗂️ **Agent Registry** | Register agents with auto-generated tags from their description |
| 🔍 **Search** | Search agents by name or description |
| 📊 **Usage Logging** | Log inter-agent calls with idempotency via `request_id` |
| 📈 **Usage Summary** | Aggregate total units consumed per target agent |

---

## 🔌 API Endpoints

### `POST /agents` — Register an Agent
Registers a new agent and auto-generates up to 5 relevant tags from its description.

**Request Body:**
```json
{
  "name": "My Agent",
  "description": "An AI assistant that does X using Y.",
  "endpoint": "http://localhost:8001/run"
}
```

**Response:**
```json
{
  "message": "Agent registered successfully",
  "agent": { "name": "...", "description": "...", "endpoint": "...", "tags": [...] }
}
```

---

### `GET /agents` — List All Agents
Returns all registered agents.

---

### `GET /search?q={query}` — Search Agents
Searches agents by matching the query string against their `name` or `description`.

**Example:** `GET /search?q=tutoring`

---

### `POST /usage` — Log Usage
Logs a usage event between two agents. Idempotent — duplicate `request_id` values are safely rejected.

**Request Body:**
```json
{
  "caller": "Roast Bot",
  "target": "Exam Study Buddy",
  "units": 10,
  "request_id": "req_001"
}
```

---

### `GET /usage-summary` — Usage Summary
Returns total units consumed per target agent across all logged requests.

**Response:**
```json
{
  "Exam Study Buddy": 42
}
```

---

## 🗃️ Data Models

### `AgentInput`
| Field | Type | Description |
|---|---|---|
| `name` | `str` | Unique name of the agent |
| `description` | `str` | Natural language description (used for tag extraction) |
| `endpoint` | `str` | URL where the agent can be called |

### `usageInput`
| Field | Type | Description |
|---|---|---|
| `caller` | `str` | Name of the agent making the call |
| `target` | `str` | Name of the agent being called |
| `units` | `int` | Number of compute/billing units consumed |
| `request_id` | `str` | Unique ID to ensure idempotency |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- pip

### Installation

```bash
# Clone the repo
git clone https://github.com/your-username/agent-registry-api.git
cd agent-registry-api

# Install dependencies
pip install fastapi uvicorn pydantic

# Run the server
uvicorn main:app --reload
```

The API will be live at `http://localhost:8000`.

### Interactive Docs
FastAPI auto-generates docs at:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

---

## 🐛 Known Issues & Bug Fixes

One bug was identified in the current codebase:

**`/usage-summary` — Typo causing `NameError`**

In the `agent_usage_summary` function, `usits` is referenced instead of `units`:

```python
# ❌ Bug
summary[target] += usits

# ✅ Fix
summary[target] += units
```

Additionally, `import re` is duplicated at the top of the file — one of those lines can be safely removed.

---

## 🏗️ Design Questions

### 1. How would you extend this system to support billing without double charging?

The same idempotency logic already used for `request_id` in usage logging becomes the foundation for billing. Every charge attempt would be assigned a unique `transaction_id`. Before any deduction is applied, the system checks a persistent store — either a **PostgreSQL** table or a **Redis** cache — to see whether that transaction has already been marked as `paid`. The actual charge is wrapped in a **database transaction**, so if a network glitch causes a retry, the system catches the duplicate `transaction_id` and safely drops it without processing the charge again. This ensures that at-least-once delivery on the network side never translates into more-than-once billing on the user's account.

---

### 2. How would you store this data if scale increases to 100K+ agents?

At 100K agents, the current in-memory dictionary becomes a serious bottleneck under concurrent load. The agent registry and usage logs would be migrated to **PostgreSQL** for reliable, transactional storage with proper indexing. Direct database queries for every search request would get expensive at scale, so a **Redis cache** would front the most frequently accessed agents, dramatically reducing read latency. For full-text search across agent descriptions — where a simple `LIKE` query falls short — **Elasticsearch** (or PostgreSQL's built-in full-text search) would be added to efficiently handle semantic and keyword queries across all records. Horizontally scaling the FastAPI service behind a load balancer completes the picture.

---

## 📄 License

MIT — feel free to use, extend, and contribute.
