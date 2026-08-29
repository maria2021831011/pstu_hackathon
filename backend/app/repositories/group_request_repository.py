from datetime import datetime, timezone
from bson import ObjectId

from app.core.database import group_requests_collection


def create_group_request(data: dict):
    result = group_requests_collection.insert_one(data)

    data["request_id"] = str(result.inserted_id)

    return data


def get_user_group_requests(user_id: str):
    requests = group_requests_collection.find({
        "$or": [
            {"creator_id": user_id},
            {"participants.user_id": user_id},
        ]
    }).sort("created_at", -1)

    return list(requests)


def get_group_request(request_id: str):
    return group_requests_collection.find_one({
        "_id": ObjectId(request_id)
    })


def update_participant_status(
    request_id: str,
    user_id: str,
    status: str,
):
    return group_requests_collection.update_one(
        {
            "_id": ObjectId(request_id),
            "participants": {
                "$elemMatch": {
                    "user_id": user_id,
                    "status": "PENDING",
                }
            },
        },
        {
            "$set": {
                "participants.$.status": status,
            }
        },
    )