"""Integration tests for the Wiremit Transfer Service."""

from datetime import datetime
from decimal import Decimal

import pytest

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session


VALID_TRANSFER = {
    "customerId": 1,
    "recipientId": 1,
    "amount": "100.00",
}


def test_health(client):
    """Verify API and database availability."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_database_unavailable(client, monkeypatch):
    """Verify the health response when a database query fails."""

    def unavailable(*args, **kwargs):
        raise SQLAlchemyError("Simulated database failure")

    monkeypatch.setattr(Session, "execute", unavailable)

    response = client.get("/health")

    assert response.status_code == 503


def test_create_transfer(client):
    """Verify successful transfer creation."""

    response = client.post(
        "/transfers",
        json=VALID_TRANSFER,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] == 1
    assert data["recipient_id"] == 1
    assert Decimal(data["amount"]) == Decimal("100.00")
    assert Decimal(data["fee"]) == Decimal("3.00")
    assert Decimal(data["total"]) == Decimal("103.00")
    assert data["status"] == "PENDING"
    assert data["id"] > 0


def test_create_transfer_minimum_fee(client):
    """Verify that the minimum fee is applied."""

    payload = {
        **VALID_TRANSFER,
        "amount": "10.00",
    }

    response = client.post("/transfers", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert Decimal(data["fee"]) == Decimal("2.00")
    assert Decimal(data["total"]) == Decimal("12.00")


@pytest.mark.parametrize(
    "amount",
    [
        "0.00",
        "-10.00",
        "9.99",
        "1000.01",
        "100.123",
        "not-a-number",
    ],
)
def test_invalid_transfer_amount(client, amount):
    """Reject invalid amounts with HTTP 400."""

    payload = {
        **VALID_TRANSFER,
        "amount": amount,
    }

    response = client.post("/transfers", json=payload)

    assert response.status_code == 400
    assert "detail" in response.json()


def test_missing_required_field(client):
    """Reject requests with missing required fields."""

    response = client.post(
        "/transfers",
        json={"amount": "100.00"},
    )

    assert response.status_code == 400


def test_customer_does_not_exist(client):
    """Reject transfers from nonexistent customers."""

    payload = {
        **VALID_TRANSFER,
        "customerId": 999999,
    }

    response = client.post("/transfers", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Customer does not exist"
    )


def test_recipient_ownership(client):
    """Reject recipients belonging to another customer."""

    payload = {
        **VALID_TRANSFER,
        "recipientId": 3,
    }

    response = client.post("/transfers", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Recipient does not belong to this customer"
    )


def test_get_transfer(client):
    """Verify retrieval of a newly created transfer."""

    created = client.post(
        "/transfers",
        json=VALID_TRANSFER,
    )

    assert created.status_code == 201

    transfer_id = created.json()["id"]

    response = client.get(
        f"/transfers/{transfer_id}"
    )

    assert response.status_code == 200
    assert response.json() == created.json()


def test_get_nonexistent_transfer(client):
    """Verify HTTP 404 for missing transfers."""

    response = client.get("/transfers/999999")

    assert response.status_code == 404


def test_cancel_pending_transfer(client):
    """Verify that pending transfers can be cancelled."""

    created = client.post(
        "/transfers",
        json=VALID_TRANSFER,
    )

    assert created.status_code == 201

    transfer_id = created.json()["id"]

    response = client.patch(
        f"/transfers/{transfer_id}/cancel"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"

    saved = client.get(f"/transfers/{transfer_id}")

    assert saved.json()["status"] == "CANCELLED"


def test_cancel_paid_transfer(client):
    """Verify that paid transfers cannot be cancelled."""

    response = client.patch("/transfers/1/cancel")

    assert response.status_code == 409


def test_cancel_transfer_twice(client):
    """Reject repeated cancellation attempts."""

    created = client.post(
        "/transfers",
        json=VALID_TRANSFER,
    )

    assert created.status_code == 201

    transfer_id = created.json()["id"]

    first = client.patch(
        f"/transfers/{transfer_id}/cancel"
    )

    second = client.patch(
        f"/transfers/{transfer_id}/cancel"
    )

    assert first.status_code == 200
    assert second.status_code == 409


def test_cancel_nonexistent_transfer(client):
    """Return HTTP 404 when cancelling a missing transfer."""

    response = client.patch(
        "/transfers/999999/cancel"
    )

    assert response.status_code == 404


def test_customer_transfer_history(client):
    """Verify that transfers are sorted newest first."""

    response = client.get("/customers/1/transfers")

    assert response.status_code == 200

    transfers = response.json()

    assert len(transfers) == 5

    dates = [
        datetime.fromisoformat(item["created_at"])
        for item in transfers
    ]

    assert dates == sorted(dates, reverse=True)

    assert all(
        item["customer_id"] == 1
        for item in transfers
    )


def test_filter_transfers_by_status(client):
    """Verify optional status filtering."""

    response = client.get(
        "/customers/1/transfers",
        params={"status": "PAID"},
    )

    assert response.status_code == 200

    transfers = response.json()

    assert len(transfers) == 2

    assert all(
        item["status"] == "PAID"
        for item in transfers
    )


def test_invalid_status_filter(client):
    """Reject unsupported transfer statuses."""

    response = client.get(
        "/customers/1/transfers",
        params={"status": "UNKNOWN"},
    )

    assert response.status_code == 400


def test_customer_without_transfers(client):
    """Return an empty list for a customer with no transfers."""

    response = client.get("/customers/3/transfers")

    assert response.status_code == 200
    assert response.json() == []


def test_list_customers(client):
    """Verify customer selection data for the frontend."""

    response = client.get("/customers")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_list_customer_recipients(client):
    """Verify recipient selection data for the frontend."""

    response = client.get("/customers/1/recipients")

    assert response.status_code == 200

    recipients = response.json()

    assert len(recipients) == 2

    assert all(
        recipient["customer_id"] == 1
        for recipient in recipients
    )