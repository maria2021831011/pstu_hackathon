from datetime import datetime, timezone

from bson import ObjectId

from app.core.database import users_collection


def find_user_by_email(email: str):
    return users_collection.find_one({
        "email": email
    })


def find_user_by_id(user_id: str):
    try:
        return users_collection.find_one({
            "_id": ObjectId(user_id)
        })
    except Exception:
        return None


def create_user(
    name: str,
    email: str,
    password_hash: str,
):
    user = {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "created_at": datetime.now(timezone.utc),
    }

    result = users_collection.insert_one(user)

    return {
        "id": str(result.inserted_id),
        "name": name,
        "email": email,
    }