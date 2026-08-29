from pymongo import MongoClient

from app.core.config import (
    MONGODB_URI,
    DATABASE_NAME,
)


client = MongoClient(
    MONGODB_URI,
    maxPoolSize=50,
    minPoolSize=5,
)

db = client[DATABASE_NAME]


# Collections
users_collection = db["users"]
accounts_collection = db["accounts"]
transactions_collection = db["transactions"]
group_requests_collection = db["group_requests"]
money_requests_collection = db["money_requests"]
notifications_collection = db["notifications"]
audit_logs_collection = db["audit_logs"]


# Indexes
# Prevent duplicate money transfers
transactions_collection.create_index(
    "idempotency_key",
    unique=True,
)

# Make group-request lookup faster
group_requests_collection.create_index(
    [
        ("creator_id", 1),
        ("created_at", -1),
    ]
)

# Audit log lookups
audit_logs_collection.create_index([("user_id", 1), ("created_at_utc", -1)])
audit_logs_collection.create_index("action")


def check_database_connection():
    client.admin.command("ping")
    return True