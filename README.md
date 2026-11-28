# Orders API

A small REST API for managing orders, built with **FastAPI**, **Pydantic** and **SQLite**, with an endpoint that uses Claude to classify customer messages.

## Features

- Full create, read, update and delete for orders
- Request validation with Pydantic (empty customer names and amounts of 0 or less are rejected with a 422)
- Data stored in a local SQLite database, created and seeded with sample orders on first run
- Customer message classification (category, urgency and a one-line summary) using the Anthropic API
- Interactive API docs generated automatically at `/docs`

## Endpoints

| Method | Path | Description | Responses |
|--------|------|-------------|-----------|
| `GET` | `/orders` | List orders; filter with `?status=pending` | 200 |
| `GET` | `/orders/{order_id}` | Get one order | 200, 404 |
| `POST` | `/orders` | Create an order | 201, 422 |
| `PATCH` | `/orders/{order_id}/status?status=...` | Change status (`pending`, `completed`, `cancelled`, `refunded`) | 200, 400, 404 |
| `DELETE` | `/orders/{order_id}` | Delete an order | 204, 404 |
| `POST` | `/classify` | Classify a customer message as `complaint`, `question` or `praise` | 200, 422, 502 |

## Running it

Requires Python 3.10 or newer.

> **You need your own Anthropic API key.** The `/classify` endpoint calls the Anthropic API, and every call is billed to whoever owns the key. No key is included in this repository. Create your own at <https://console.anthropic.com/> and put it in your `.env` file as shown below. Usage is charged to your Anthropic account, not the repository owner's. The order endpoints work without a key.

```powershell
git clone https://github.com/henrymrrtt67/simple-python-api-endpoint-file.git
cd simple-python-api-endpoint-file

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env   # then put your API key in .env

uvicorn main:app --reload
```

On macOS or Linux, activate the environment with `source .venv/bin/activate` and use `cp` instead of `copy`.

The `.env` file is listed in `.gitignore`, so your key is never committed.

Then open <http://127.0.0.1:8000/docs> to try the endpoints in your browser.

## Example

Create an order from PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/orders `
    -ContentType "application/json" -Body '{"customer": "Cara Lee", "amount": 30}'
```

Response (201 Created):

```json
{"customer": "Cara Lee", "amount": 30.0, "id": 3, "status": "pending"}
```
