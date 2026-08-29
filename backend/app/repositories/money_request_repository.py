from datetime import datetime, timezone
from bson import ObjectId

from app.core.database import money_requests_collection


def create_money_request(data: dict):
    result = money_requests_collection.insert_one(data)
    data["request_id"] = str(result.inserted_id)
    return data


def get_user_money_requests(user_id: str):
    requests = money_requests_collection.find({
        "$or": [
            {"requester_id": user_id},
            {"payer_id": user_id},
        ]
    }).sort("created_at", -1)

    return list(requests)


def get_money_request(request_id: str):
    try:
        return money_requests_collection.find_one({"_id": ObjectId(request_id)})
    except Exception:
        return None


def update_money_request_status(request_id: str, status: str):
    return money_requests_collection.update_one(
        {"_id": ObjectId(request_id)},
        {"$set": {"status": status}},
    )
