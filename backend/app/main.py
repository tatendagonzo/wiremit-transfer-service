"""Wiremit Transfer Service REST API."""

from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.fee import calculate_fee
from app.schemas import (
    CustomerResponse,
    RecipientResponse,
    TransferCreate,
    TransferResponse,
    TransferStatus,
)


app = FastAPI(
    title="Wiremit Transfer Service",
    description="REST API for managing demonstration USD transfers.",
    version="1.0.0",
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    """Return HTTP 400 for invalid request data."""

    errors = [
        {
            "field": ".".join(
                str(part) for part in error["loc"]
            ),
            "message": error["msg"],
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=400,
        content={
            "detail": "Invalid request data",
            "errors": errors,
        },
    )


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(
    request: Request,
    exc: SQLAlchemyError,
):
    """Avoid exposing internal database errors."""

    return JSONResponse(
        status_code=500,
        content={
            "detail": "A database operation failed"
        },
    )


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Check whether the database is available."""

    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable",
        )

    return {"status": "ok"}


@app.post(
    "/transfers",
    response_model=TransferResponse,
    status_code=201,
)
def create_transfer(
    transfer: TransferCreate,
    db: Session = Depends(get_db),
):
    """Validate, calculate and create a pending transfer."""

    customer = db.execute(
        text(
            "SELECT id FROM customers WHERE id = :id"
        ),
        {"id": transfer.customerId},
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="Customer does not exist",
        )

    recipient = db.execute(
        text("""
            SELECT id
            FROM recipients
            WHERE id = :recipient_id
              AND customer_id = :customer_id
        """),
        {
            "recipient_id": transfer.recipientId,
            "customer_id": transfer.customerId,
        },
    ).first()

    if recipient is None:
        raise HTTPException(
            status_code=400,
            detail="Recipient does not belong to this customer",
        )

    amount = transfer.amount.quantize(Decimal("0.01"))
    fee = calculate_fee(amount)
    total = amount + fee

    try:
        result = db.execute(
            text("""
                INSERT INTO transfers (
                    customer_id,
                    recipient_id,
                    amount,
                    fee,
                    total,
                    status
                )
                VALUES (
                    :customer_id,
                    :recipient_id,
                    :amount,
                    :fee,
                    :total,
                    'PENDING'
                )
                RETURNING *
            """),
            {
                "customer_id": transfer.customerId,
                "recipient_id": transfer.recipientId,
                "amount": amount,
                "fee": fee,
                "total": total,
            },
        ).mappings().one()

        saved_transfer = dict(result)

        db.commit()

        return saved_transfer

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="Transfer violates database constraints",
        )


@app.get(
    "/transfers/{id}",
    response_model=TransferResponse,
)
def get_transfer(
    id: int,
    db: Session = Depends(get_db),
):
    """Retrieve an individual transfer."""

    result = db.execute(
        text("""
            SELECT *
            FROM transfers
            WHERE id = :id
        """),
        {"id": id},
    ).mappings().first()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found",
        )

    return dict(result)


@app.patch(
    "/transfers/{id}/cancel",
    response_model=TransferResponse,
)
def cancel_transfer(
    id: int,
    db: Session = Depends(get_db),
):
    """Cancel a transfer only if it is pending."""

    result = db.execute(
        text("""
            UPDATE transfers
            SET status = 'CANCELLED'
            WHERE id = :id
              AND status = 'PENDING'
            RETURNING *
        """),
        {"id": id},
    ).mappings().first()

    if result is None:
        existing_transfer = db.execute(
            text("""
                SELECT id, status
                FROM transfers
                WHERE id = :id
            """),
            {"id": id},
        ).first()

        if existing_transfer is None:
            raise HTTPException(
                status_code=404,
                detail="Transfer not found",
            )

        raise HTTPException(
            status_code=409,
            detail="Only pending transfers can be cancelled",
        )

    cancelled_transfer = dict(result)

    db.commit()

    return cancelled_transfer


@app.get(
    "/customers/{id}/transfers",
    response_model=list[TransferResponse],
)
def list_customer_transfers(
    id: int,
    status: TransferStatus | None = None,
    db: Session = Depends(get_db),
):
    """List customer transfers, newest first."""

    customer = db.execute(
        text(
            "SELECT id FROM customers WHERE id = :id"
        ),
        {"id": id},
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    query = """
        SELECT *
        FROM transfers
        WHERE customer_id = :customer_id
    """

    params = {"customer_id": id}

    if status is not None:
        query += " AND status = :status"
        params["status"] = status.value

    query += " ORDER BY created_at DESC, id DESC"

    results = db.execute(
        text(query),
        params,
    ).mappings().all()

    return [dict(row) for row in results]


@app.get(
    "/customers",
    response_model=list[CustomerResponse],
)
def list_customers(
    db: Session = Depends(get_db),
):
    """List demonstration customers."""

    results = db.execute(
        text("""
            SELECT id, full_name
            FROM customers
            ORDER BY full_name
        """)
    ).mappings().all()

    return [dict(row) for row in results]


@app.get(
    "/customers/{id}/recipients",
    response_model=list[RecipientResponse],
)
def list_customer_recipients(
    id: int,
    db: Session = Depends(get_db),
):
    """List recipients belonging to a customer."""

    customer = db.execute(
        text(
            "SELECT id FROM customers WHERE id = :id"
        ),
        {"id": id},
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    results = db.execute(
        text("""
            SELECT
                id,
                customer_id,
                full_name,
                country
            FROM recipients
            WHERE customer_id = :customer_id
            ORDER BY full_name
        """),
        {"customer_id": id},
    ).mappings().all()

    return [dict(row) for row in results]