"""
MC Mall UI Components
=====================
Reusable FastHTML components for the Minecraft-style UI.
These render the inventory slots, navigation, order cards, etc.
"""

from fasthtml.common import *

from config import (
    DJIA_CATEGORIES,
    DJIA_SUPERCATEGORIES,
    ITEM_TAG_DEFS,
    MC_COLORS,
    get_item_tags,
)


def get_item_icon_url(item_id: str) -> str:
    """Get the icon URL for a Minecraft item"""
    return f"/assets/items_1.21.8/minecraft_{item_id}.png"


def nav_bar():
    """Minecraft hotbar-style navigation"""
    return Div(cls="mc-nav")(
        A(Img(src=get_item_icon_url("chest")), "Market", href="/"),
        A(Img(src=get_item_icon_url("gold_ingot")), "Sell", href="/sell"),
        A(Img(src=get_item_icon_url("emerald")), "Buy", href="/buy"),
        A(Img(src=get_item_icon_url("hopper")), "Bulk", href="/bulk"),
        A(Img(src=get_item_icon_url("book")), "Orders", href="/orders"),
    )


def inventory_slot(item, show_price: bool = True, get_market_rate=None, get_item_category=None):
    """
    Single inventory slot with item icon.

    Args:
        item: Item dataclass/model with id, item_id, name
        show_price: Whether to show the market rate
        get_market_rate: Function to get market rate (passed to avoid circular imports)
        get_item_category: Function to get category (passed to avoid circular imports)
    """
    market_rate = get_market_rate(item.id) if show_price and get_market_rate else None
    category = get_item_category(item.item_id) if get_item_category else None
    tags = get_item_tags(item.item_id)

    # Build tag icons
    tag_icons = None
    if tags:
        tag_icons = Div(cls="item-tags")(
            *[Img(
                src=get_item_icon_url(ITEM_TAG_DEFS[tag]["icon"]),
                cls="item-tag",
                title=ITEM_TAG_DEFS[tag]["tooltip"]
            ) for tag in tags if tag in ITEM_TAG_DEFS]
        )

    # Import format_rate locally to avoid circular imports
    from utils import format_rate

    return A(href=f"/item/{item.id}", cls="mc-slot")(
        Img(src=get_item_icon_url(item.item_id), alt=item.name),
        Span(format_rate(market_rate) if market_rate else "", cls="price-tag") if show_price else None,
        tag_icons,
        Div(cls="tooltip")(
            Div(item.name, cls="item-name"),
            Div(format_rate(market_rate) if market_rate else "No price data", cls="item-price"),
            Div(category, cls="item-djia") if category else None,
        ),
    )


def category_section(cat_name: str, get_items_by_category, get_market_rate, get_item_category, collapsible: bool = True):
    """
    Render a category with its items in a grid (collapsible).

    Args:
        cat_name: Name of the category
        get_items_by_category: Function to get items in category
        get_market_rate: Function to get market rate
        get_item_category: Function to get category name
        collapsible: Whether section can be collapsed
    """
    cat_data = DJIA_CATEGORIES[cat_name]
    cat_items = get_items_by_category(cat_name)

    if not cat_items:
        return None

    # Create a safe ID for the content div
    content_id = f"cat-{cat_name.lower().replace(' ', '-')}"

    if collapsible:
        return Div(cls="category-section")(
            Div(
                cls="category-header",
                onclick=f"toggleCollapse(this, '{content_id}')",
                **{"data-collapse-target": content_id}
            )(
                Img(src=get_item_icon_url(cat_data["icon"])),
                Span(cat_name),
                Span(f" ({len(cat_items)})", style="color: #888;"),
                Span("▼", cls="arrow"),
            ),
            Div(id=content_id, cls="category-content")(
                Div(cls="mc-grid", style="grid-template-columns: repeat(auto-fill, minmax(64px, 1fr));")(
                    *[inventory_slot(item, get_market_rate=get_market_rate, get_item_category=get_item_category) for item in cat_items]
                ),
            ),
        )
    else:
        return Div(cls="category-section")(
            Div(cls="mc-section", style="display: flex; align-items: center; gap: 8px;")(
                Img(src=get_item_icon_url(cat_data["icon"]),
                    style="width: 20px; height: 20px; image-rendering: pixelated;"),
                Span(cat_name),
                Span(f" - {cat_data['description']}", style="color: #666; font-size: 16px;"),
            ),
            Div(cls="mc-grid", style="grid-template-columns: repeat(auto-fill, minmax(64px, 1fr));")(
                *[inventory_slot(item, get_market_rate=get_market_rate, get_item_category=get_item_category) for item in cat_items]
            ),
        )


def supercategory_section(super_name: str, get_items_by_category, get_market_rate, get_item_category):
    """
    Render a supercategory with its categories (collapsible).

    Args:
        super_name: Name of the supercategory
        get_items_by_category: Function to get items in category
        get_market_rate: Function to get market rate
        get_item_category: Function to get category name
    """
    super_data = DJIA_SUPERCATEGORIES[super_name]
    content_id = f"super-{super_name.lower().replace(' ', '-')}"

    # Get all category sections within this supercategory
    cat_sections = []
    for cat_name in super_data["categories"].keys():
        section = category_section(cat_name, get_items_by_category, get_market_rate, get_item_category)
        if section:
            cat_sections.append(section)

    if not cat_sections:
        return None

    return Div(cls="supercategory")(
        Div(
            cls="supercategory-header",
            onclick=f"toggleCollapse(this, '{content_id}')",
            **{"data-collapse-target": content_id}
        )(
            Img(src=get_item_icon_url(super_data["icon"])),
            Span(super_name),
            Span(f" - {super_data['description']}", style="font-size: 16px; color: #ccc;"),
            Span("▼", cls="arrow"),
        ),
        Div(id=content_id, cls="supercategory-content")(
            *cat_sections
        ),
    )


def order_row(order, items_table):
    """
    Order displayed as inventory-style row.

    Args:
        order: Order dataclass/model
        items_table: Items table/dict for looking up item info
    """
    from utils import format_rate

    item = items_table[order.item_id]
    type_label = "WTB" if order.order_type == "buy" else "WTS"
    # Calculate diamonds needed: quantity / items_per_diamond
    diamonds_total = order.quantity / order.items_per_diamond if order.items_per_diamond else 0

    return A(href=f"/orders/{order.id}", cls=f"mc-order {order.order_type}")(
        Img(src=get_item_icon_url(item.item_id), cls="item-icon"),
        Div(cls="order-info")(
            Div(
                Span(type_label, cls=f"order-type {order.order_type}"),
                Strong(f"{order.quantity:,}x {item.name}"),
            ),
            Div(
                Span(format_rate(order.items_per_diamond), style=f"color: {MC_COLORS['gold']}"),
                Span(f" = ◆ {diamonds_total:,.1f} total"),
            ),
            Div(f"by {order.player_name}", cls="player"),
        ),
    )


def price_chart(item_id: int, get_price_history_data):
    """
    Mini bar chart for price history.

    Args:
        item_id: Item ID to get history for
        get_price_history_data: Function to get price history data
    """
    data = get_price_history_data(item_id)
    if not data:
        return Div("No price history", style="color: #888; padding: 8px;")

    max_price = max(data) if data else 1
    bars = [
        Div(cls="bar", style=f"height: {max(4, (p/max_price)*50)}px;")
        for p in data
    ]
    return Div(*bars, cls="mc-chart")


def item_select_options(items_table, djia_only: bool = False, selected_id: int = None):
    """
    Dropdown options for item selection.

    Args:
        items_table: Items table/query function
        djia_only: Only show DJIA items
        selected_id: Currently selected item ID
    """
    if djia_only:
        all_items = items_table(where="is_djia = 1", order_by="name")
    else:
        all_items = items_table(order_by="name")

    return [
        Option("-- Select Item --", value="", disabled=True, selected=selected_id is None),
        *[Option(
            f"{i.name} {'[DJIA]' if i.is_djia else ''}",
            value=i.id,
            selected=(i.id == selected_id)
        ) for i in all_items]
    ]


def bulk_item_row(item, idx: int, get_market_rate):
    """
    A single item row for bulk listing form.

    Args:
        item: Item dataclass/model
        idx: Index for form field naming
        get_market_rate: Function to get market rate
    """
    from utils import format_rate

    market_rate = get_market_rate(item.id)
    # For bulk, offer slightly more items per diamond (better deal for buyers)
    suggested_rate = int(market_rate * 1.05) if market_rate else None

    return Div(cls="bulk-item-row", style="display: flex; gap: 8px; align-items: center; margin-bottom: 8px; padding: 8px; background: #8b8b8b; border: 2px solid; border-color: #373737 #ffffff #ffffff #373737;")(
        # Checkbox to include this item
        Input(type="checkbox", name=f"include_{idx}", value="1", style="width: 20px; height: 20px;"),
        # Hidden item ID
        Input(type="hidden", name=f"item_id_{idx}", value=str(item.id)),
        # Item icon
        Img(src=get_item_icon_url(item.item_id), style="width: 32px; height: 32px; image-rendering: pixelated;"),
        # Item name
        Div(item.name, style="flex: 1; min-width: 150px;"),
        # Market rate reference
        Div(
            format_rate(market_rate) if market_rate else "—",
            style=f"color: {MC_COLORS['gold']}; width: 80px; text-align: right;",
            title="Current market rate"
        ),
        # Quantity input (supports math expressions)
        Input(
            type="text", name=f"qty_{idx}",
            placeholder="2*64",
            style="width: 80px;",
            **{"data-qty": "1"},
        ),
        # Rate input (items per diamond - supports expressions like 64*2)
        Input(
            type="text", name=f"rate_{idx}",
            placeholder="per ◆",
            value=str(suggested_rate) if suggested_rate else "",
            style="width: 80px;",
            **{"data-qty": "float"},
        ),
    )
