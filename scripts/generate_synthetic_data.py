import csv
import json
import random
import uuid
from datetime import datetime, timedelta


def generate_customers(num=1000):
    with open("customers.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["customer_id", "first_name", "last_name", "email", "phone", "created_at"]
        )
        for _ in range(num):
            writer.writerow(
                [
                    str(uuid.uuid4()),
                    f"First{random.randint(1, 1000)}",
                    f"Last{random.randint(1, 1000)}",
                    f"user{random.randint(1, 99999)}@example.com",
                    f"+1555{random.randint(1000000, 9999999)}",
                    (
                        datetime.now() - timedelta(days=random.randint(0, 365))
                    ).isoformat(),
                ]
            )


def generate_web_events(num=5000):
    event_types = ["page_view", "add_to_cart", "checkout", "purchase"]
    with open("web_events.jsonl", "w") as f:
        for _ in range(num):
            record = {
                "event_id": str(uuid.uuid4()),
                "customer_id": str(uuid.uuid4()),  # mock
                "event_name": random.choice(event_types),
                "event_timestamp": (
                    datetime.now() - timedelta(hours=random.randint(0, 72))
                ).isoformat(),
                "page_url": "/product/123",
            }
            f.write(json.dumps(record) + "\n")


if __name__ == "__main__":
    generate_customers(100)
    generate_web_events(500)
    print("Generated synthetic data.")
