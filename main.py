"""
Orders API: a small REST API built with FastAPI, Pydantic and SQLite.

Run from the top python-practice folder, with the virtual environment activated:
    uvicorn main:app --reload --app-dir 08_fastapi_orders

Interactive docs (Swagger UI): http://127.0.0.1:8000/docs
"""

from curses import error
import sqlite3
import anthropic

from pathlib import Path
from classifier import classify


from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field


DB_FILE = Path(__file__).parent / "orders.db"
VALID_STATUSES = {"pending", "completed", "cancelled", "refunded"}

app = FastAPI(title="Orders API")
client = anthropic.Anthropic()


# ---------- Database Setup ----------

def init_db() -> None:
    """Create the orders table if needed and seed it with sample data on first run."""
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT    NOT NULL,
                amount   REAL    NOT NULL CHECK(amount > 0),
                status   TEXT    NOT NULL DEFAULT 'pending'
            )
            """
        )
        if conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO orders (customer, amount, status) VALUES (?, ?, ?)",
                [
                    ("Alice Nguyen", 120.50, "completed"),
                    ("Ben Carter", 45.00, "pending"),
                ],
            )
    conn.close()


init_db()


def get_db():
    """Give each request its own connection and close it afterwards."""
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # rows can be read by column name
    try:
        yield conn
    finally:
        conn.close()


class ClassifyRequest(BaseModel):
    message: str = Field(min_length=1)


class OrderCreate(BaseModel):
    """What the client sends to create an order."""
    customer: str = Field(min_length=1)
    amount: float = Field(gt=0)  # invalid data gets a 422 response automatically


class Order(OrderCreate):
    """What the API returns: the create fields plus id and status."""
    id: int
    status: str = "pending"


def row_to_order(row: sqlite3.Row) -> Order:
    return Order(**dict(row))



@app.get("/orders")
def list_orders(status: str | None = None, db: sqlite3.Connection = Depends(get_db)) -> list[Order]:
    """List all orders, optionally filtered by status (e.g. ?status=pending)."""
    if status is None:
        rows = db.execute("SELECT * FROM orders").fetchall()
    else:
        rows = db.execute("SELECT * FROM orders WHERE status = ?", (status,)).fetchall()
    return [row_to_order(row) for row in rows]


@app.get("/orders/{order_id}")
def get_order(order_id: int, db: sqlite3.Connection = Depends(get_db)) -> Order:
    """Get one order by id."""
    row = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return row_to_order(row)


@app.post("/orders", status_code=201)
def create_order(new_order: OrderCreate, db: sqlite3.Connection = Depends(get_db)) -> Order:
    """Create an order. New orders start as 'pending'."""
    cursor = db.execute(
        "INSERT INTO orders (customer, amount) VALUES (?, ?)",
        (new_order.customer, new_order.amount),
    )
    db.commit()
    return get_order(cursor.lastrowid, db)


@app.patch("/orders/{order_id}/status")
def update_order_status(order_id: int, status: str, db: sqlite3.Connection = Depends(get_db)) -> Order:
    """Change an order's status to pending, completed, cancelled or refunded."""
    if status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    cursor = db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return get_order(order_id, db)


@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int, db: sqlite3.Connection = Depends(get_db)) -> None:
    """Delete an order."""
    cursor = db.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Order not found")

@app.post("/classify")
def classify_message(request: ClassifyRequest) -> dict:
    """Classify a message using the Anthropic API."""
    try:
        return classify(client, request.message)
    except anthropic.APIError as error:
        print(f"Anthropic API error: {error}")
        raise HTTPException(status_code=502, detail="Classification service unavailable")