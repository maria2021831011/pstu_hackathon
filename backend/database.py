import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")

client = MongoClient(MONGODB_URI)

db = client["money_movement"]


def test_connection():
    client.admin.command("ping")
    print("MongoDB connected successfully!")