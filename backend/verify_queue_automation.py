from getpass import getpass
import time

import httpx
from sqlalchemy import text

from app.core.database import SessionLocal


BASE_URL = "http://127.0.0.1:8000"


def login(client, email, password):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    response.raise_for_status()
    data = response.json()

    if data["must_change_password"]:
        raise RuntimeError("Password change required")

    return {
        "Authorization": f"Bearer {data['access_token']}"
    }


def verify_allocation(request_id):
    query = text("""
        SELECT s.id, s.state, e.id AS slot_id
        FROM sandbox_instances s
        LEFT JOIN execution_slots e
        ON s.id = e.sandbox_id
        WHERE s.request_id = :request_id
    """)

    for attempt in range(10):
        with SessionLocal() as db:
            result = db.execute(
                query,
                {"request_id": request_id}
            ).first()

            if result:
                print("Sandbox state:", result.state)

                if (
                    result.state == "PROVISIONING"
                    and result.slot_id is not None
                ):
                    print("Sandbox ID:", result.id)
                    print("Allocated slot:", result.slot_id)
                    return True

        print("Waiting for queue worker...")
        time.sleep(3)

    return False


def main():
    developer_email = "developer02@example.com"

    developer_password = getpass("Developer password: ")
    admin_email = input("Admin email: ")
    admin_password = getpass("Admin password: ")

    with httpx.Client(
        base_url=BASE_URL,
        timeout=15
    ) as client:

        developer = login(
            client,
            developer_email,
            developer_password
        )

        print("Developer login successful")

        admin = login(client, admin_email, admin_password)

        print("Admin login successful")

        payload = {
            "name": "Cloud Engineering Lab",
            "template_id": None,
            "resource_ids": [1, 4, 11, 12],
            "cpu_cores": 1,
            "ram_mb": 1024,
            "storage_gb": 5,
            "ttl_minutes": 60,
            "reason": "Testing cloud infrastructure automation"
        }

        response = client.get(
            "/sandbox-requests/me",
            headers=developer
        )
        response.raise_for_status()

        existing = next(
            (
                r for r in response.json()
                if r["name"] == payload["name"]
                and r["status"] in ("PENDING", "APPROVED")
            ),
            None
        )

        if existing:
            request_id = existing["id"]
            status = existing["status"]
            print("Existing request found:", request_id)

        else:
            response = client.post(
                "/sandbox-requests",
                headers=developer,
                json=payload
            )

            response.raise_for_status()

            request_id = response.json()["request_id"]
            status = response.json()["status"]

            print("Sandbox request created:", request_id)

        if status == "PENDING":
            response = client.post(
                f"/admin/sandbox-requests/{request_id}/approve",
                headers=admin,
                json={
                    "remarks": "Approved for automation testing"
                }
            )

            response.raise_for_status()

            print("Admin approval successful")

        if verify_allocation(request_id):
            print("QUEUE AUTOMATION TEST PASSED")
        else:
            print("Allocation not confirmed within 30 seconds")


if __name__ == "__main__":
    try:
        main()
    except httpx.HTTPStatusError as error:
        print("API error:", error.response.status_code)
        print(error.response.json().get("detail"))
    except httpx.RequestError:
        print("Unable to connect to FastAPI")
