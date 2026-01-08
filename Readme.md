# AI Customer Support Ticket Classifier

## 1️⃣ Problem Understanding & Assumptions

### Interpretation

The goal of this project is to build a **robust backend REST API** that classifies customer support tickets using an external AI service and stores the results in a relational database. The focus is on **clean API contracts, strict validation, state management, and resilience** rather than AI creativity.

### Use Case Chosen

**AI Customer Support Ticket Classifier**

Given a raw support ticket text, the system:

* Classifies the ticket into a fixed **category**
* Assigns a **priority** level
* Returns a **confidence score**
* Persists the result in PostgreSQL

### Assumptions (Mandatory)

* No user authentication is required (single-tenant service)
* The external AI service (Ollama / LLaMA) is available locally
* AI responses are **not trusted blindly** and must be validated
* Categories and priorities are **strict enums**
* Confidence score must be between **0 and 1**
* If the AI returns invalid data, the API must fail gracefully

---

## 2️⃣ Design Decisions

### Database Schema

**tickets** table:

| Field            | Type      | Reason                       |
| ---------------- | --------- | ---------------------------- |
| id               | UUID      | Globally unique, API-safe    |
| text             | TEXT      | Raw ticket content           |
| category         | ENUM      | Enforced business rules      |
| priority         | ENUM      | Predictable downstream usage |
| confidence_score | FLOAT     | Model reliability indicator  |
| created_at       | TIMESTAMP | Auditing & tracing           |

Enums ensure invalid values **cannot enter the database**.

### Project Structure

```
app/
├── api/          # Route definitions
├── core/         # Config, DB, exceptions
├── models/       # SQLAlchemy ORM models
├── schemas/      # Pydantic request/response models
├── services/     # Business logic & AI integration
└── main.py       # Application entrypoint
```

This follows a **layered architecture**, separating API, business logic, and infrastructure.

### Validation Logic

* Pydantic enforces request/response schemas
* Enum normalization layer protects against LLM unpredictability
* Database-level enums provide a second line of defense

### External API Design (Ollama / LLaMA)

* Async HTTP calls using `httpx`
* Explicit timeouts
* JSON-only responses enforced via prompt engineering
* Output sanitized before validation

---

## 3️⃣ Solution Approach (Data Flow)

1. Client sends POST `/tickets` with raw text
2. FastAPI validates request body
3. Service layer calls LLaMA via Ollama
4. Raw model output is parsed and normalized
5. Data validated against strict enums
6. Ticket persisted in PostgreSQL
7. Structured response returned to client

---

## 4️⃣ Error Handling Strategy

### Handled Failures

* **External API down** → 502 Bad Gateway
* **Invalid AI JSON** → 502 Bad Gateway
* **Invalid enum values** → 502 Bad Gateway
* **Ticket not found** → 404 Not Found
* **Validation errors** → 422 Unprocessable Entity

All errors return **clear, deterministic JSON responses**.

---

## 5️⃣ How to Run the Project

### Prerequisites

* Python 3.10+
* PostgreSQL
* Ollama

### Setup

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Environment Variables

Create `.env`:

```env
DATABASE_URL=postgresql+asyncpg://tickets_user:tickets_pass@localhost:5432/tickets_db
LLAMA_API_URL=http://127.0.0.1:11434/api/generate
LLAMA_MODEL=qwen2.5:1.5b
AI_API_TIMEOUT=60
```

### Start Services

```bash
ollama serve
uvicorn app.main:app --reload
```

### Example API Call

```bash
curl -X POST http://127.0.0.1:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{"text": "My payment was charged twice"}'
```

---

## 6️⃣ API Endpoints

| Method | Endpoint      | Description              |
| ------ | ------------- | ------------------------ |
| POST   | /tickets      | Classify & create ticket |
| GET    | /tickets/{id} | Fetch ticket             |
| PUT    | /tickets/{id} | Manual override          |
| DELETE | /tickets/{id} | Delete ticket            |

---

## 7️⃣ Why This Design Works

* Deterministic schemas
* AI treated as **untrusted input**
* Strong separation of concerns
* Easy to extend (new categories, models)
* Production-grade error handling

---

✅ This project demonstrates backend engineering fundamentals beyond simple CRUD, including **AI integration, validation, resilience, and clean architecture**.
