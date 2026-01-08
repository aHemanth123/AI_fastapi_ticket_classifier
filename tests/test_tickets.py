import uuid
import pytest


@pytest.mark.anyio
async def test_create_ticket(client, mock_ai):
    response = await client.post(
        "/tickets",
        json={"text": "My payment was charged twice"},
    )

    assert response.status_code == 201
    data = response.json()

    assert data["category"] == "Billing"
    assert data["priority"] == "High"
    assert data["confidence_score"] == 0.95
    assert uuid.UUID(data["id"])


@pytest.mark.anyio
async def test_get_ticket(client, mock_ai):
    create = await client.post(
        "/tickets",
        json={"text": "Unable to login to my account"},
    )

    ticket_id = create.json()["id"]

    response = await client.get(f"/tickets/{ticket_id}")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_update_ticket(client, mock_ai):
    create = await client.post(
        "/tickets",
        json={"text": "System error on checkout"},
    )

    ticket_id = create.json()["id"]

    response = await client.put(
        f"/tickets/{ticket_id}",
        json={"category": "Technical", "priority": "Critical"},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["category"] == "Technical"
    assert data["priority"] == "Critical"


@pytest.mark.anyio
async def test_delete_ticket(client, mock_ai):
    create = await client.post(
        "/tickets",
        json={"text": "Refund not received"},
    )

    ticket_id = create.json()["id"]

    delete = await client.delete(f"/tickets/{ticket_id}")
    assert delete.status_code == 204

    get_deleted = await client.get(f"/tickets/{ticket_id}")
    assert get_deleted.status_code == 404
