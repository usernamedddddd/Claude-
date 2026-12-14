"""Customer service: tickets, automatic order-status answers, return/refund intake, drafted replies."""
from __future__ import annotations

import re
import sqlite3
import time

from . import db, llm, orders

STATUS_TEXT = {
    "pending_payment": "is waiting for payment",
    "paid": "is paid and being prepared",
    "awaiting_approval": "is paid and being prepared",
    "approved": "is being placed with our warehouse",
    "awaiting_manual_fulfilment": "is being placed with our warehouse",
    "submission_failed": "is delayed while we sort out a warehouse issue; we'll update you within 24 hours",
    "submitted": "is being packed at the warehouse",
    "shipped": "has shipped",
    "delivered": "was delivered",
    "completed": "was delivered",
    "failed": "has a fulfilment problem; our team is on it and will contact you",
    "cancelled": "was cancelled",
    "refunded": "was refunded",
}
ORDER_RE = re.compile(r"\bD\d{6}[0-9A-F]{6}\b")
RETURN_WORDS = ("refund", "return", "broken", "damaged", "wrong item", "never arrived", "not received")


def status_message(o: dict) -> str:
    msg = f"Order {o['number']} {STATUS_TEXT.get(o['status'], 'is being processed')}."
    if o.get("tracking_number"):
        msg += f" Tracking: {o['tracking_number']}" + (f" ({o['carrier']})" if o.get("carrier") else "") + "."
    return msg


def open_ticket(conn: sqlite3.Connection, store_id: int | None, email: str, subject: str, body: str,
                order_number: str | None = None) -> dict:
    email = email.strip().lower()
    if not orders.EMAIL_RE.match(email):
        raise ValueError("valid email required")
    body, subject = body.strip()[:5000], subject.strip()[:200] or "Question"
    if not body:
        raise ValueError("message required")
    number = order_number or (ORDER_RE.search(subject + " " + body) or [None])[0]
    o = None
    if number:
        o = db.row(conn, "SELECT o.* FROM orders o JOIN customers c ON c.id=o.customer_id WHERE o.number=? AND c.email=?",
                   number, email)  # only reveal orders that belong to this email
    now = time.time()
    tid = conn.execute("INSERT INTO tickets(store_id, order_id, email, subject, created_at, updated_at) VALUES (?,?,?,?,?,?)",
                       (store_id, o["id"] if o else None, email, subject, now, now)).lastrowid
    conn.execute("INSERT INTO ticket_messages(ticket_id, at, author, body) VALUES (?,?,?,?)", (tid, now, "customer", body))
    auto = triage(conn, tid, o, body)
    return {"ticket_id": tid, "auto_reply": auto}


def triage(conn: sqlite3.Connection, ticket_id: int, o: dict | None, body: str) -> str | None:
    """Answer simple status questions automatically; draft everything else for a human."""
    text = body.lower()
    wants_refund = any(w in text for w in RETURN_WORDS)
    now = time.time()
    if o and not wants_refund:
        reply = status_message(o)
        conn.execute("INSERT INTO ticket_messages(ticket_id, at, author, body) VALUES (?,?,?,?)", (ticket_id, now, "auto", reply))
        conn.execute("UPDATE tickets SET status='answered', updated_at=? WHERE id=?", (now, ticket_id))
        _send(conn, ticket_id, reply)
        return reply
    context = status_message(o) if o else "No order matched this customer's email."
    if wants_refund and o:
        db.notify(conn, "warning", "support", f"Ticket #{ticket_id}: return/refund request on order {o['number']}")
    fb = ("Thanks for reaching out, and sorry for the trouble. " + (context + " " if o else "") +
          "A team member will review this and reply within one business day.")
    draft, src = llm.generate_or(
        conn, "You draft polite, concise customer service replies for an online store. Never promise refunds, "
              "discounts or dates; say a team member will confirm. No placeholders.",
        f"Order context: {context}\nCustomer message: {body[:2000]}\nDraft a reply under 120 words.", fb, 600)
    conn.execute("INSERT INTO ticket_messages(ticket_id, at, author, body, is_draft) VALUES (?,?,?,?,1)",
                 (ticket_id, now, f"draft:{src}", draft))
    return None


def reply(conn: sqlite3.Connection, ticket_id: int, body: str, actor: str, close: bool = False) -> None:
    t = db.row(conn, "SELECT * FROM tickets WHERE id=?", ticket_id)
    if not t:
        raise ValueError("ticket not found")
    now = time.time()
    conn.execute("DELETE FROM ticket_messages WHERE ticket_id=? AND is_draft=1", (ticket_id,))
    conn.execute("INSERT INTO ticket_messages(ticket_id, at, author, body) VALUES (?,?,?,?)", (ticket_id, now, actor, body[:5000]))
    conn.execute("UPDATE tickets SET status=?, updated_at=? WHERE id=?", ("closed" if close else "answered", now, ticket_id))
    _send(conn, ticket_id, body)
    db.audit(conn, actor, "ticket.reply", f"#{ticket_id}")


def _send(conn: sqlite3.Connection, ticket_id: int, body: str) -> None:
    t = db.row(conn, "SELECT * FROM tickets WHERE id=?", ticket_id)
    conn.execute("INSERT INTO outbox(at, to_email, subject, body) VALUES (?,?,?,?)",
                 (time.time(), t["email"], f"Re: {t['subject']}", body))


def ticket(conn: sqlite3.Connection, ticket_id: int) -> dict:
    t = db.row(conn, "SELECT * FROM tickets WHERE id=?", ticket_id)
    if not t:
        raise ValueError("ticket not found")
    t["messages"] = db.rows(conn, "SELECT * FROM ticket_messages WHERE ticket_id=? ORDER BY at", ticket_id)
    return t


def lookup_order(conn: sqlite3.Connection, number: str, email: str) -> dict | None:
    o = db.row(conn, "SELECT o.* FROM orders o JOIN customers c ON c.id=o.customer_id WHERE o.number=? AND c.email=?",
               number.strip().upper(), email.strip().lower())
    if not o:
        return None
    return {"number": o["number"], "status": o["status"], "message": status_message(o),
            "total_cents": o["total_cents"], "tracking_number": o["tracking_number"], "carrier": o["carrier"],
            "items": [{"title": i["title"], "quantity": i["quantity"]} for i in orders.items(conn, o["id"])],
            "events": db.rows(conn, "SELECT at, status FROM order_events WHERE order_id=? ORDER BY at", o["id"])}

