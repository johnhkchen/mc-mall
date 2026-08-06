"""
MC Mall Utility Functions
=========================
Helper functions for parsing, formatting, and business logic.
"""

import re
from datetime import datetime, timedelta

from config import DJIA_CATEGORIES


def parse_qty(expr: str) -> int:
    """
    Safely evaluate a simple math expression for quantity.

    Examples:
        parse_qty("2*64") -> 128
        parse_qty("64") -> 64
        parse_qty("10+5") -> 15
    """
    expr = expr.strip()
    # Only allow digits, operators, parentheses, whitespace
    if not re.match(r'^[\d\s+\-*/().]+$', expr):
        return int(expr)  # Will raise if invalid
    # Use eval with restricted globals for safety
    try:
        result = eval(expr, {"__builtins__": {}}, {})
        return int(result)
    except:
        return int(expr)


def parse_rate(expr: str) -> float:
    """
    Safely evaluate a simple math expression for rate.

    Examples:
        parse_rate("64/2") -> 32.0
        parse_rate("64*2") -> 128.0
        parse_rate("32.5") -> 32.5
    """
    expr = expr.strip()
    # Only allow digits, operators, parentheses, decimal points, whitespace
    if not re.match(r'^[\d\s+\-*/().]+$', expr):
        return float(expr)  # Will raise if invalid
    # Use eval with restricted globals for safety
    try:
        result = eval(expr, {"__builtins__": {}}, {})
        return float(result)
    except:
        return float(expr)


def get_item_category(item_id: str) -> str | None:
    """Get the DJIA category name for an item"""
    for cat_name, cat_data in DJIA_CATEGORIES.items():
        if item_id in cat_data["items"]:
            return cat_name
    return None


def format_rate(items_per_diamond: float) -> str:
    """
    Format items-per-diamond as human readable string.

    Examples:
        format_rate(64) -> "64/◆"
        format_rate(128) -> "2 stk/◆"
        format_rate(96) -> "1.5 stk/◆"
    """
    if items_per_diamond >= 64:
        stacks = items_per_diamond / 64
        if stacks == int(stacks):
            return f"{int(stacks)} stk/◆"
        return f"{stacks:.1f} stk/◆"
    elif items_per_diamond == int(items_per_diamond):
        return f"{int(items_per_diamond)}/◆"
    else:
        return f"{items_per_diamond:.1f}/◆"


# ============================================================================
# DATABASE QUERY HELPERS (for FastLite compatibility during migration)
# These will be refactored to use SQLAlchemy sessions after full migration
# ============================================================================

def get_items_by_category(category: str, items_table) -> list:
    """
    Get all DB items in a category.

    Args:
        category: DJIA category name
        items_table: FastLite items table
    """
    if category not in DJIA_CATEGORIES:
        return []
    cat_item_ids = DJIA_CATEGORIES[category]["items"]
    # Get items that exist in DB and match category
    result = []
    for item_id in cat_item_ids:
        db_items = list(items_table(where=f"item_id = '{item_id}'", limit=1))
        if db_items:
            result.append(db_items[0])
    return result


def get_market_rate(item_id: int, price_history_table, days: int = 7) -> float | None:
    """
    Get median items-per-diamond rate from recent listings.

    Args:
        item_id: Database item ID
        price_history_table: FastLite price_history table
        days: Number of days to look back
    """
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    recent = list(price_history_table(
        where=f"item_id = {item_id} AND created_at > '{cutoff}'",
        order_by="created_at DESC",
        limit=20
    ))
    if not recent:
        return None
    rates = sorted([p.items_per_diamond for p in recent])
    mid = len(rates) // 2
    return rates[mid] if len(rates) % 2 else (rates[mid-1] + rates[mid]) / 2


def get_price_history_data(item_id: int, price_history_table, days: int = 14) -> list[float]:
    """
    Get daily average items-per-diamond rates for charting.

    Args:
        item_id: Database item ID
        price_history_table: FastLite price_history table
        days: Number of days to look back
    """
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    recent = list(price_history_table(
        where=f"item_id = {item_id} AND created_at > '{cutoff}'",
        order_by="created_at ASC"
    ))
    if not recent:
        return []
    daily = {}
    for p in recent:
        day = p.created_at[:10]
        if day not in daily:
            daily[day] = []
        daily[day].append(p.items_per_diamond)
    return [sum(v)/len(v) for v in daily.values()]


def record_price(item_id: int, items_per_diamond: float, quantity: int,
                 price_history_table, source: str = "listing"):
    """
    Record a price point (items per diamond).

    Args:
        item_id: Database item ID
        items_per_diamond: Rate being recorded
        quantity: Quantity in the order
        price_history_table: FastLite price_history table
        source: "listing" or "trade"
    """
    price_history_table.insert(
        item_id=item_id,
        items_per_diamond=items_per_diamond,
        quantity=quantity,
        source=source,
        created_at=datetime.now().isoformat(),
    )


def find_matches(order, orders_table) -> list:
    """
    Find compatible orders for matching.

    For items_per_diamond:
    - Buyers want MORE items per diamond (better deal)
    - Sellers want FEWER items per diamond (higher price per item)

    Args:
        order: Order to find matches for
        orders_table: FastLite orders table
    """
    if order.order_type == "buy":
        # Buyer wants X items per diamond - find sellers offering >= X (better deal for buyer)
        return list(orders_table(
            where=f"item_id = {order.item_id} AND order_type = 'sell' AND status = 'open' AND items_per_diamond >= {order.items_per_diamond}",
            order_by="items_per_diamond DESC"  # Best deals first (more items per diamond)
        ))
    else:
        # Seller offering X items per diamond - find buyers accepting <= X (paying more per item)
        return list(orders_table(
            where=f"item_id = {order.item_id} AND order_type = 'buy' AND status = 'open' AND items_per_diamond <= {order.items_per_diamond}",
            order_by="items_per_diamond ASC"  # Best deals first (fewer items per diamond = better for seller)
        ))
