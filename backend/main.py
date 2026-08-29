from fastapi import FastAPI
from app.routers.transactions import (
    router as transactions_router,
)
from app.core.database import check_database_connection
from app.routers.accounts import router as accounts_router
from app.routers.ai import router as ai_router
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.transfers import (
    router as transfers_router,
)
from app.routers.group_requests import (
    router as group_requests_router,
)
from app.routers.money_requests import (
    router as money_requests_router,
)
from app.routers.audit import router as audit_router

app = FastAPI(
    title="Money Movement API",
    version="1.0.0",
)


app.include_router(auth_router)
app.include_router(users_router)
app.include_router(accounts_router)

app.include_router(transfers_router)
app.include_router(transactions_router)
app.include_router(group_requests_router)
app.include_router(money_requests_router)
app.include_router(ai_router)
app.include_router(audit_router)

@app.get("/")
def home():
    return {
        "message": "Money Movement API is running"
    }


@app.get("/health")
def health_check():
    check_database_connection()

    return {
        "status": "healthy",
        "database": "connected",
    }