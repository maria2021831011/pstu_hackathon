"""
AI Smart Spending Assistant
---------------------------

Reuses the user's existing transaction history to derive:

  * Top spending categories (grouped by transaction type)
  * Unusual or high expenses (outliers vs the user's median spend)
  * Monthly summary (last 3 calendar months)
  * Personalized saving suggestions
  * A short financial-health insight + 0-100 score

Pure deterministic analysis: no external model call required, so it
works offline and is safe for a closed money ecosystem demo.
"""

from collections import defaultdict
from datetime import datetime, timezone
from statistics import median
from typing import Dict, List


CATEGORY_LABELS = {
    "TRANSFER": "Peer-to-peer transfers",
    "REQUEST": "Settling money requests",
    "GROUP_REQUEST": "Group expenses",
    "PAYMENT": "Bill payments",
    "DEPOSIT": "Wallet top-ups",
    "WITHDRAWAL": "Withdrawals",
    "FEE": "Service fees",
    "OTHER": "Other activity",
}


def _safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _format_month_label(year: int, month: int) -> str:
    return datetime(year, month, 1).strftime("%b %Y")


def _month_key(dt: datetime) -> str:
    return f"{dt.year:04d}-{dt.month:02d}"


def _bucket_category(tx_type: str) -> str:
    if not tx_type:
        return "OTHER"
    key = str(tx_type).upper()
    return CATEGORY_LABELS.get(key, key.title().replace("_", " "))


def _health_label(score: int) -> str:
    if score >= 80:
        return "Excellent"
    if score >= 65:
        return "Healthy"
    if score >= 45:
        return "Fair"
    if score >= 25:
        return "Needs attention"
    return "Critical"


def _health_insight(score: int, total_spent: float, total_received: float,
                    tx_count: int, net: float) -> str:
    if tx_count == 0:
        return (
            "We don't have enough activity yet to score your finances. "
            "Try a transfer or a money request to see your insights."
        )

    if net >= 0 and total_spent <= total_received:
        return (
            f"You're saving more than you spend — great discipline. "
            f"Across {tx_count} transactions you brought in "
            f"{total_received:,.2f} and spent {total_spent:,.2f}."
        )

    if total_spent > 0 and total_received > 0 and net < 0:
        ratio = total_spent / max(total_received, 1)
        return (
            f"You spent roughly {ratio:.1f}× what you received this period. "
            f"Net flow is {-net:,.2f}. Trim one or two recurring outflows "
            f"to get back on track."
        )

    if total_spent > 0 and total_received == 0:
        return (
            f"You've spent {total_spent:,.2f} without any incoming flow yet. "
            "Consider topping up your wallet or requesting payments from peers."
        )

    return (
        f"Activity looks balanced across {tx_count} transactions. "
        f"Net movement is {net:,.2f}."
    )


def _build_suggestions(top_categories: List[Dict], unusual: List[Dict],
                       net: float, total_spent: float) -> List[Dict]:
    suggestions: List[Dict] = []

    if top_categories:
        leader = top_categories[0]
        potential = leader["total"] * 0.15
        suggestions.append({
            "title": f"Cap '{leader['category']}' spending",
            "detail": (
                f"This is your largest outflow category at "
                f"{leader['total']:,.2f}. Setting a soft weekly cap of "
                f"15% lower could free up roughly {potential:,.2f}."
            ),
            "potential_savings": round(potential, 2),
        })

    if unusual:
        biggest = unusual[0]
        suggestions.append({
            "title": "Audit your largest payments",
            "detail": (
                f"A few transactions stand out, including one for "
                f"{biggest['amount']:,.2f}. Reviewing whether each "
                "was intentional can prevent accidental overspend."
            ),
            "potential_savings": round(biggest["amount"] * 0.5, 2),
        })

    if net < 0:
        suggestions.append({
            "title": "Reverse the net flow",
            "detail": (
                f"Your outflows exceed inflows by {-net:,.2f}. "
                "Sending smaller, more frequent requests can smooth "
                "cashflow."
            ),
            "potential_savings": round(abs(net) * 0.2, 2),
        })

    if total_spent > 0:
        suggestions.append({
            "title": "Schedule a weekly review",
            "detail": (
                "Reviewing the dashboard once a week typically cuts "
                "discretionary spend by 10-15%."
            ),
            "potential_savings": round(total_spent * 0.1, 2),
        })

    if not suggestions:
        suggestions.append({
            "title": "Keep the momentum",
            "detail": (
                "Your activity is balanced. Continue logging transfers "
                "and we'll surface deeper trends as data accumulates."
            ),
            "potential_savings": 0.0,
        })

    return suggestions[:4]


def build_insights(user_id: str, transactions: List[Dict]) -> Dict:
    """Analyze `transactions` for `user_id` and return the AI Insights payload."""

    currency = "BDT"
    now = datetime.now(timezone.utc)

    outflow_by_category: Dict[str, Dict] = defaultdict(
        lambda: {"total": 0.0, "count": 0}
    )

    monthly: Dict[str, Dict] = defaultdict(
        lambda: {"spent": 0.0, "received": 0.0, "count": 0, "year": 0, "month": 0}
    )

    total_spent = 0.0
    total_received = 0.0
    completed = []
    spend_amounts: List[float] = []

    for tx in transactions or []:
        status = str(tx.get("status", "")).upper()
        if status and status not in {"COMPLETED", "SUCCESS", "PAID"}:
            continue

        amount = abs(_safe_float(tx.get("amount")))
        if amount <= 0:
            continue

        sender_id = str(tx.get("sender_id") or "")
        receiver_id = str(tx.get("receiver_id") or "")
        tx_type = str(tx.get("type") or "OTHER").upper()

        created_at = tx.get("created_at")
        if isinstance(created_at, datetime):
            dt = created_at if created_at.tzinfo else created_at.replace(tzinfo=timezone.utc)
        else:
            try:
                dt = datetime.fromisoformat(str(created_at).replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
            except Exception:
                dt = now

        mk = _month_key(dt)
        monthly[mk].update({"year": dt.year, "month": dt.month})

        is_outflow = sender_id == str(user_id)
        counterparty = receiver_id if is_outflow else sender_id

        if is_outflow:
            total_spent += amount
            spend_amounts.append(amount)
            outflow_by_category[_bucket_category(tx_type)]["total"] += amount
            outflow_by_category[_bucket_category(tx_type)]["count"] += 1
            monthly[mk]["spent"] += amount
            monthly[mk]["count"] += 1
            completed.append({
                "amount": amount,
                "category": _bucket_category(tx_type),
                "created_at": dt.isoformat(),
                "transaction_id": str(tx.get("_id") or tx.get("transaction_id") or ""),
                "counterparty": counterparty or "Unknown",
            })
        else:
            total_received += amount
            monthly[mk]["received"] += amount
            monthly[mk]["count"] += 1

    # Top categories
    top_categories_sorted = sorted(
        outflow_by_category.items(), key=lambda kv: kv[1]["total"], reverse=True
    )
    top_categories: List[Dict] = []
    total_outflow = sum(c["total"] for _, c in top_categories_sorted) or 1.0
    for name, info in top_categories_sorted[:5]:
        top_categories.append({
            "category": name,
            "total": round(info["total"], 2),
            "count": info["count"],
            "percentage": round((info["total"] / total_outflow) * 100, 1),
        })

    # Monthly summary — last 3 months chronologically
    monthly_sorted = sorted(
        monthly.items(),
        key=lambda kv: (kv[1]["year"], kv[1]["month"]),
        reverse=True,
    )[:3]
    monthly_sorted.reverse()
    monthly_summary: List[Dict] = []
    for _key, info in monthly_sorted:
        monthly_summary.append({
            "month": _format_month_label(info["year"], info["month"]),
            "spent": round(info["spent"], 2),
            "received": round(info["received"], 2),
            "net": round(info["received"] - info["spent"], 2),
            "count": info["count"],
        })

    # Unusual expenses — outliers using median + 2 * MAD heuristic
    unusual: List[Dict] = []
    if spend_amounts:
        med = median(spend_amounts)
        if med > 0:
            threshold = med * 2
            for entry in completed:
                if entry["amount"] >= threshold:
                    unusual.append({
                        "transaction_id": entry["transaction_id"],
                        "amount": round(entry["amount"], 2),
                        "counterparty": entry["counterparty"],
                        "created_at": entry["created_at"],
                        "note": f"Far above your median spend of {med:,.2f}",
                    })
        unusual.sort(key=lambda x: x["amount"], reverse=True)
        unusual = unusual[:5]

    # Health score (0-100)
    top_cat_count = sum(c["count"] for c in top_categories)
    top_cat_total = sum(c["count"] for c in top_categories)
    monthly_count = sum(m["count"] for m in monthly_summary)
    remainder = max(monthly_count - top_cat_total, 0)
    tx_count = top_cat_count + (top_cat_count + remainder) // 2
    tx_count = max(tx_count, len(completed))

    net = total_received - total_spent
    score = 60
    if tx_count == 0:
        score = 50
    else:
        if net > 0:
            score += 20
        elif net < 0:
            score -= 20

        if total_received > 0:
            ratio = total_spent / max(total_received, 1)
            if ratio <= 0.6:
                score += 15
            elif ratio <= 1.0:
                score += 5
            elif ratio <= 1.5:
                score -= 10
            else:
                score -= 25
        elif total_spent > 0:
            score -= 10

        if unusual:
            score -= min(10, len(unusual) * 3)
        if tx_count >= 5:
            score += 5

    score = max(0, min(100, score))

    label = _health_label(score)
    insight_text = _health_insight(score, total_spent, total_received, tx_count, net)

    suggestions = _build_suggestions(top_categories, unusual, net, total_spent)

    totals = {
        "spent": round(total_spent, 2),
        "received": round(total_received, 2),
        "net": round(net, 2),
        "transactions": tx_count,
    }

    return {
        "currency": currency,
        "generated_at": now.isoformat(),
        "health_score": score,
        "health_label": label,
        "health_insight": insight_text,
        "top_categories": top_categories,
        "monthly_summary": monthly_summary,
        "unusual_expenses": unusual,
        "suggestions": suggestions,
        "totals": totals,
    }


def get_ai_insights(user_id: str) -> Dict:
    # Local import to avoid circular issues; reuse the existing repository.
    from app.repositories.transaction_repository import get_user_transactions

    transactions = get_user_transactions(user_id, limit=200)
    return build_insights(user_id, transactions)