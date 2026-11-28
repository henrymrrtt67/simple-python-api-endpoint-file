# Orders API

A small REST API for managing orders, built with **FastAPI**, **Pydantic** and **SQLite**.

## Features

- Full create, read, update and delete for orders
- Request validation with Pydantic (empty customer names and amounts of 0 or less are rejected with a 422)
- Data stored in a local SQLite database, created and seeded with sample orders on first run
- Interactive API docs generated automatically at `/docs`

## Endpoints

| Method | Path | Description | Responses |
|--------|------|-------------|-----------|
| `GET` | `/orders` | List orders; filter with `?status=pending` | 200 |
| `GET` | `/orders/{order_id}` | Get one order | 200, 404 |
| `POST` | `/orders` | Create an order | 201, 422 |
| `PATCH` | `/orders/{order_id}/status?status=...` | Change status (`pending`, `completed`, `cancelled`, `refunded`) | 200, 400, 404 |
| `DELETE` | `/orders/{order_id}` | Delete an order | 204, 404 |

## Running it

From the top `python-practice` folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

uvicorn main:app --reload --app-dir 08_fastapi_orders
```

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
