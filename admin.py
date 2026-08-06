"""
MC Mall Admin Interface
=======================
Native FastHTML admin routes using fill_form pattern.
Simple, functional admin UI for non-technical users.
"""

import os
from fasthtml.common import *
from starlette.responses import RedirectResponse


# ============================================================================
# ADMIN STYLES
# ============================================================================

ADMIN_STYLES = """
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
        font-family: system-ui, -apple-system, sans-serif;
        font-size: 16px;
        background: #f5f5f5;
        color: #333;
        min-height: 100vh;
    }

    .admin-container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 20px;
    }

    .admin-nav {
        background: #2d3748;
        padding: 15px 20px;
        margin-bottom: 20px;
        border-radius: 8px;
        display: flex;
        gap: 20px;
        align-items: center;
    }

    .admin-nav a {
        color: #e2e8f0;
        text-decoration: none;
        padding: 8px 16px;
        border-radius: 4px;
    }

    .admin-nav a:hover, .admin-nav a.active {
        background: #4a5568;
    }

    .admin-nav .brand {
        font-weight: bold;
        font-size: 18px;
        color: #68d391;
        margin-right: auto;
    }

    .admin-card {
        background: white;
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    .admin-card h2 {
        margin-bottom: 15px;
        padding-bottom: 10px;
        border-bottom: 1px solid #e2e8f0;
    }

    .admin-table {
        width: 100%;
        border-collapse: collapse;
    }

    .admin-table th, .admin-table td {
        padding: 12px;
        text-align: left;
        border-bottom: 1px solid #e2e8f0;
    }

    .admin-table th {
        background: #f7fafc;
        font-weight: 600;
    }

    .admin-table tr:hover {
        background: #f7fafc;
    }

    .admin-form label {
        display: block;
        margin-bottom: 5px;
        font-weight: 500;
    }

    .admin-form input, .admin-form select, .admin-form textarea {
        width: 100%;
        padding: 10px;
        margin-bottom: 15px;
        border: 1px solid #e2e8f0;
        border-radius: 4px;
        font-size: 16px;
    }

    .admin-form input:focus, .admin-form select:focus {
        outline: none;
        border-color: #4299e1;
        box-shadow: 0 0 0 3px rgba(66, 153, 225, 0.2);
    }

    .admin-form input[type="checkbox"] {
        width: auto;
        margin-right: 8px;
    }

    .btn {
        display: inline-block;
        padding: 10px 20px;
        border: none;
        border-radius: 4px;
        font-size: 14px;
        cursor: pointer;
        text-decoration: none;
    }

    .btn-primary { background: #4299e1; color: white; }
    .btn-primary:hover { background: #3182ce; }

    .btn-success { background: #48bb78; color: white; }
    .btn-success:hover { background: #38a169; }

    .btn-danger { background: #f56565; color: white; }
    .btn-danger:hover { background: #e53e3e; }

    .btn-secondary { background: #e2e8f0; color: #4a5568; }
    .btn-secondary:hover { background: #cbd5e0; }

    .btn-sm { padding: 6px 12px; font-size: 13px; }

    .actions { display: flex; gap: 8px; }

    .badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 500;
    }

    .badge-green { background: #c6f6d5; color: #276749; }
    .badge-yellow { background: #fefcbf; color: #975a16; }
    .badge-red { background: #fed7d7; color: #c53030; }
    .badge-blue { background: #bee3f8; color: #2b6cb0; }
    .badge-gray { background: #e2e8f0; color: #4a5568; }

    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 15px;
        margin-bottom: 20px;
    }

    .stat-card {
        background: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    .stat-card .number {
        font-size: 32px;
        font-weight: bold;
        color: #2d3748;
    }

    .stat-card .label {
        color: #718096;
        font-size: 14px;
    }

    .alert {
        padding: 15px;
        border-radius: 4px;
        margin-bottom: 15px;
    }

    .alert-success { background: #c6f6d5; color: #276749; }
    .alert-error { background: #fed7d7; color: #c53030; }

    .search-box {
        display: flex;
        gap: 10px;
        margin-bottom: 15px;
    }

    .search-box input {
        flex: 1;
        margin-bottom: 0;
    }

    .pagination {
        display: flex;
        gap: 5px;
        margin-top: 15px;
        justify-content: center;
    }

    .pagination a {
        padding: 8px 12px;
        border: 1px solid #e2e8f0;
        border-radius: 4px;
        text-decoration: none;
        color: #4a5568;
    }

    .pagination a:hover, .pagination a.active {
        background: #4299e1;
        color: white;
        border-color: #4299e1;
    }
</style>
"""


# ============================================================================
# ADMIN PAGE LAYOUT
# ============================================================================

def admin_page(title, *content, active=None):
    """Admin page wrapper with navigation"""
    return Html(
        Head(
            Title(f"{title} - MC Mall Admin"),
            Meta(charset="utf-8"),
            Meta(name="viewport", content="width=device-width, initial-scale=1"),
            NotStr(ADMIN_STYLES),
        ),
        Body(
            Div(cls="admin-container")(
                admin_nav(active),
                *content,
            )
        )
    )


def admin_nav(active=None):
    """Admin navigation bar"""
    def nav_link(href, text, key):
        cls = "active" if active == key else ""
        return A(text, href=href, cls=cls)

    return Div(cls="admin-nav")(
        Span("MC Mall Admin", cls="brand"),
        nav_link("/admin", "Dashboard", "dashboard"),
        nav_link("/admin/items", "Items", "items"),
        nav_link("/admin/orders", "Orders", "orders"),
        nav_link("/admin/matches", "Matches", "matches"),
        nav_link("/admin/prices", "Prices", "prices"),
        A("Logout", href="/admin/logout"),
        A("← Back to Site", href="/"),
    )


# ============================================================================
# ADMIN ROUTE REGISTRATION
# ============================================================================

def register_admin_routes(rt, items, orders, matches, price_history, Item, Order, Match, PricePoint):
    """
    Register all admin routes with the FastHTML app.

    Args:
        rt: Route decorator from fast_app()
        items, orders, matches, price_history: FastLite tables
        Item, Order, Match, PricePoint: Dataclasses from tables
    """

    # ------------------------------------------------------------------
    # AUTHENTICATION
    # ------------------------------------------------------------------

    def check_admin(sess):
        """Check if user is authenticated as admin"""
        return sess.get("is_admin", False)

    @rt("/admin/login", methods=["GET"])
    def admin_login_get(sess):
        if check_admin(sess):
            return Redirect("/admin")
        return admin_page("Login",
            Div(cls="admin-card", style="max-width: 400px; margin: 100px auto;")(
                H2("Admin Login"),
                Form(cls="admin-form", method="post")(
                    Label("Password"),
                    Input(type="password", name="password", placeholder="Enter admin password", autofocus=True),
                    Button("Login", cls="btn btn-primary", style="width: 100%;"),
                ),
            ),
            active=None
        )

    @rt("/admin/login", methods=["POST"])
    def admin_login_post(password: str, sess):
        print(">>> POST handler called!")  # Debug
        admin_password = os.environ.get("ADMIN_PASSWORD", "changeme")
        if password == admin_password:
            sess["is_admin"] = True
            return RedirectResponse("/admin", status_code=303)
        return RedirectResponse("/admin/login?error=1", status_code=303)

    @rt("/admin/logout")
    def admin_logout(sess):
        sess.pop("is_admin", None)
        return RedirectResponse("/admin/login", status_code=303)

    # ------------------------------------------------------------------
    # DASHBOARD
    # ------------------------------------------------------------------

    @rt("/admin")
    def admin_dashboard(sess):
        if not check_admin(sess):
            return Redirect("/admin/login")

        # Gather stats
        total_items = len(list(items()))
        djia_items = len(list(items(where="is_djia = 1")))
        open_orders = len(list(orders(where="status = 'open'")))
        pending_matches = len(list(matches(where="status = 'pending'")))

        return admin_page("Dashboard",
            H1("Dashboard"),
            Div(cls="stats-grid")(
                Div(cls="stat-card")(
                    Div(str(total_items), cls="number"),
                    Div("Total Items", cls="label"),
                ),
                Div(cls="stat-card")(
                    Div(str(djia_items), cls="number"),
                    Div("DJIA Items", cls="label"),
                ),
                Div(cls="stat-card")(
                    Div(str(open_orders), cls="number"),
                    Div("Open Orders", cls="label"),
                ),
                Div(cls="stat-card")(
                    Div(str(pending_matches), cls="number"),
                    Div("Pending Matches", cls="label"),
                ),
            ),
            Div(cls="admin-card")(
                H2("Quick Actions"),
                Div(cls="actions")(
                    A("View Orders", href="/admin/orders", cls="btn btn-primary"),
                    A("Manage Items", href="/admin/items", cls="btn btn-secondary"),
                    A("View Matches", href="/admin/matches", cls="btn btn-secondary"),
                ),
            ),
            active="dashboard"
        )

    # ------------------------------------------------------------------
    # ITEMS CRUD
    # ------------------------------------------------------------------

    @rt("/admin/items")
    def admin_items_list(sess, q: str = None, page: int = 1):
        if not check_admin(sess):
            return Redirect("/admin/login")

        per_page = 50
        offset = (page - 1) * per_page

        # Filter by search query
        if q:
            all_items = list(items(where=f"name LIKE '%{q}%' OR item_id LIKE '%{q}%'"))
        else:
            all_items = list(items())

        total = len(all_items)
        page_items = all_items[offset:offset + per_page]
        total_pages = (total + per_page - 1) // per_page

        return admin_page("Items",
            H1("Items"),
            Div(cls="admin-card")(
                Form(cls="search-box", method="get")(
                    Input(name="q", placeholder="Search items...", value=q or ""),
                    Button("Search", cls="btn btn-primary"),
                    A("Clear", href="/admin/items", cls="btn btn-secondary"),
                ),
                Table(cls="admin-table")(
                    Thead(
                        Tr(
                            Th("ID"),
                            Th("Item ID"),
                            Th("Name"),
                            Th("Stack"),
                            Th("DJIA"),
                            Th("Farmable"),
                            Th("Actions"),
                        )
                    ),
                    Tbody(
                        *[Tr(
                            Td(str(item.id)),
                            Td(item.item_id),
                            Td(item.name),
                            Td(str(item.max_stack)),
                            Td(Span("Yes", cls="badge badge-green") if item.is_djia else Span("No", cls="badge badge-gray")),
                            Td(Span("Yes", cls="badge badge-blue") if item.is_farmable else Span("No", cls="badge badge-gray")),
                            Td(cls="actions")(
                                A("Edit", href=f"/admin/items/{item.id}/edit", cls="btn btn-sm btn-primary"),
                            ),
                        ) for item in page_items]
                    ),
                ),
                # Pagination
                Div(cls="pagination")(
                    *[A(str(p), href=f"/admin/items?page={p}&q={q or ''}", cls="active" if p == page else "")
                      for p in range(1, min(total_pages + 1, 10))]
                ) if total_pages > 1 else None,
                P(f"Showing {offset + 1}-{min(offset + per_page, total)} of {total} items"),
            ),
            active="items"
        )

    @rt("/admin/items/{id}/edit")
    def admin_items_edit(id: int, sess):
        if not check_admin(sess):
            return Redirect("/admin/login")

        item = items[id]

        return admin_page(f"Edit Item - {item.name}",
            H1(f"Edit Item: {item.name}"),
            Div(cls="admin-card")(
                Form(cls="admin-form", method="post")(
                    Input(type="hidden", name="id", value=str(item.id)),

                    Label("Item ID (minecraft)"),
                    Input(name="item_id", value=item.item_id, readonly=True),

                    Label("Display Name"),
                    Input(name="name", value=item.name),

                    Label("Max Stack Size"),
                    Input(type="number", name="max_stack", value=str(item.max_stack)),

                    Div(style="margin-bottom: 15px;")(
                        Input(type="checkbox", name="is_djia", id="is_djia", checked=item.is_djia),
                        Label("DJIA Item", **{"for": "is_djia"}, style="display: inline;"),
                    ),

                    Div(style="margin-bottom: 15px;")(
                        Input(type="checkbox", name="is_farmable", id="is_farmable", checked=item.is_farmable),
                        Label("Farmable", **{"for": "is_farmable"}, style="display: inline;"),
                    ),

                    Div(cls="actions")(
                        Button("Save Changes", cls="btn btn-primary"),
                        A("Cancel", href="/admin/items", cls="btn btn-secondary"),
                    ),
                ),
            ),
            active="items"
        )

    @rt("/admin/items/{id}/edit", methods=["POST"])
    def items_edit_post(id: int, sess, name: str, max_stack: int, is_djia: bool = False, is_farmable: bool = False):
        if not check_admin(sess):
            return RedirectResponse("/admin/login", status_code=303)

        items.update(
            id=id,
            name=name,
            max_stack=max_stack,
            is_djia=is_djia,
            is_farmable=is_farmable,
        )
        return RedirectResponse("/admin/items", status_code=303)

    # ------------------------------------------------------------------
    # ORDERS MANAGEMENT
    # ------------------------------------------------------------------

    @rt("/admin/orders")
    def admin_orders_list(sess, status: str = None, page: int = 1):
        if not check_admin(sess):
            return Redirect("/admin/login")

        per_page = 30
        offset = (page - 1) * per_page

        # Filter by status
        if status:
            all_orders = list(orders(where=f"status = '{status}'", order_by="created_at DESC"))
        else:
            all_orders = list(orders(order_by="created_at DESC"))

        total = len(all_orders)
        page_orders = all_orders[offset:offset + per_page]
        total_pages = (total + per_page - 1) // per_page

        # Status badge helper
        def status_badge(s):
            colors = {
                "open": "badge-green",
                "matched": "badge-yellow",
                "fulfilled": "badge-blue",
                "cancelled": "badge-red",
            }
            return Span(s, cls=f"badge {colors.get(s, 'badge-gray')}")

        def type_badge(t):
            return Span(t.upper(), cls="badge badge-green" if t == "buy" else "badge badge-yellow")

        return admin_page("Orders",
            H1("Orders"),
            Div(cls="admin-card")(
                Div(cls="actions", style="margin-bottom: 15px;")(
                    A("All", href="/admin/orders", cls=f"btn btn-sm {'btn-primary' if not status else 'btn-secondary'}"),
                    A("Open", href="/admin/orders?status=open", cls=f"btn btn-sm {'btn-primary' if status == 'open' else 'btn-secondary'}"),
                    A("Matched", href="/admin/orders?status=matched", cls=f"btn btn-sm {'btn-primary' if status == 'matched' else 'btn-secondary'}"),
                    A("Fulfilled", href="/admin/orders?status=fulfilled", cls=f"btn btn-sm {'btn-primary' if status == 'fulfilled' else 'btn-secondary'}"),
                    A("Cancelled", href="/admin/orders?status=cancelled", cls=f"btn btn-sm {'btn-primary' if status == 'cancelled' else 'btn-secondary'}"),
                ),
                Table(cls="admin-table")(
                    Thead(
                        Tr(
                            Th("ID"),
                            Th("Type"),
                            Th("Item"),
                            Th("Player"),
                            Th("Qty"),
                            Th("Rate"),
                            Th("Status"),
                            Th("Created"),
                            Th("Actions"),
                        )
                    ),
                    Tbody(
                        *[Tr(
                            Td(str(order.id)),
                            Td(type_badge(order.order_type)),
                            Td(items[order.item_id].name if order.item_id else "?"),
                            Td(order.player_name),
                            Td(str(order.quantity)),
                            Td(f"{order.items_per_diamond}/◆"),
                            Td(status_badge(order.status)),
                            Td(order.created_at[:10] if order.created_at else ""),
                            Td(cls="actions")(
                                A("Edit", href=f"/admin/orders/{order.id}/edit", cls="btn btn-sm btn-primary"),
                                A("Delete", href=f"/admin/orders/{order.id}/delete", cls="btn btn-sm btn-danger"),
                            ),
                        ) for order in page_orders]
                    ),
                ),
                Div(cls="pagination")(
                    *[A(str(p), href=f"/admin/orders?page={p}&status={status or ''}", cls="active" if p == page else "")
                      for p in range(1, min(total_pages + 1, 10))]
                ) if total_pages > 1 else None,
                P(f"Showing {offset + 1}-{min(offset + per_page, total)} of {total} orders"),
            ),
            active="orders"
        )

    @rt("/admin/orders/{id}/edit")
    def admin_orders_edit(id: int, sess):
        if not check_admin(sess):
            return Redirect("/admin/login")

        order = orders[id]
        item = items[order.item_id]

        return admin_page(f"Edit Order #{id}",
            H1(f"Edit Order #{id}"),
            Div(cls="admin-card")(
                Form(cls="admin-form", method="post")(
                    Label("Item"),
                    Input(value=f"{item.name} ({item.item_id})", disabled=True),

                    Label("Player"),
                    Input(name="player_name", value=order.player_name),

                    Label("Order Type"),
                    Select(name="order_type")(
                        Option("Buy", value="buy", selected=order.order_type == "buy"),
                        Option("Sell", value="sell", selected=order.order_type == "sell"),
                    ),

                    Label("Quantity"),
                    Input(type="number", name="quantity", value=str(order.quantity)),

                    Label("Items per Diamond"),
                    Input(type="number", name="items_per_diamond", value=str(order.items_per_diamond), step="0.1"),

                    Label("Status"),
                    Select(name="status")(
                        Option("Open", value="open", selected=order.status == "open"),
                        Option("Matched", value="matched", selected=order.status == "matched"),
                        Option("Fulfilled", value="fulfilled", selected=order.status == "fulfilled"),
                        Option("Cancelled", value="cancelled", selected=order.status == "cancelled"),
                    ),

                    Label("Notes"),
                    Textarea(name="notes", rows="3")(order.notes or ""),

                    Div(style="margin-bottom: 15px;")(
                        Input(type="checkbox", name="is_standing", id="is_standing", checked=order.is_standing),
                        Label("Standing Order", **{"for": "is_standing"}, style="display: inline;"),
                    ),

                    Div(cls="actions")(
                        Button("Save Changes", cls="btn btn-primary"),
                        A("Cancel", href="/admin/orders", cls="btn btn-secondary"),
                    ),
                ),
            ),
            active="orders"
        )

    @rt("/admin/orders/{id}/edit", methods=["POST"])
    def orders_edit_post(id: int, sess, player_name: str, order_type: str, quantity: int,
             items_per_diamond: float, status: str, notes: str = "", is_standing: bool = False):
        if not check_admin(sess):
            return RedirectResponse("/admin/login", status_code=303)

        orders.update(
            id=id,
            player_name=player_name,
            order_type=order_type,
            quantity=quantity,
            items_per_diamond=items_per_diamond,
            status=status,
            notes=notes,
            is_standing=is_standing,
        )
        return RedirectResponse("/admin/orders", status_code=303)

    @rt("/admin/orders/{id}/delete")
    def admin_orders_delete(id: int, sess):
        if not check_admin(sess):
            return Redirect("/admin/login")

        order = orders[id]
        item = items[order.item_id]

        return admin_page(f"Delete Order #{id}",
            H1(f"Delete Order #{id}?"),
            Div(cls="admin-card")(
                Div(cls="alert alert-error")(
                    P(Strong("Are you sure you want to delete this order?")),
                    P(f"Player: {order.player_name}"),
                    P(f"Item: {item.name}"),
                    P(f"Type: {order.order_type.upper()} {order.quantity} @ {order.items_per_diamond}/◆"),
                ),
                Form(method="post")(
                    Div(cls="actions")(
                        Button("Yes, Delete", cls="btn btn-danger"),
                        A("Cancel", href="/admin/orders", cls="btn btn-secondary"),
                    ),
                ),
            ),
            active="orders"
        )

    @rt("/admin/orders/{id}/delete", methods=["POST"])
    def orders_delete_post(id: int, sess):
        if not check_admin(sess):
            return RedirectResponse("/admin/login", status_code=303)

        orders.delete(id)
        return RedirectResponse("/admin/orders", status_code=303)

    # ------------------------------------------------------------------
    # MATCHES MANAGEMENT
    # ------------------------------------------------------------------

    @rt("/admin/matches")
    def admin_matches_list(sess, status: str = None, page: int = 1):
        if not check_admin(sess):
            return Redirect("/admin/login")

        per_page = 30
        offset = (page - 1) * per_page

        if status:
            all_matches = list(matches(where=f"status = '{status}'", order_by="created_at DESC"))
        else:
            all_matches = list(matches(order_by="created_at DESC"))

        total = len(all_matches)
        page_matches = all_matches[offset:offset + per_page]
        total_pages = (total + per_page - 1) // per_page

        def status_badge(s):
            colors = {"pending": "badge-yellow", "completed": "badge-green", "cancelled": "badge-red"}
            return Span(s, cls=f"badge {colors.get(s, 'badge-gray')}")

        return admin_page("Matches",
            H1("Matches"),
            Div(cls="admin-card")(
                Div(cls="actions", style="margin-bottom: 15px;")(
                    A("All", href="/admin/matches", cls=f"btn btn-sm {'btn-primary' if not status else 'btn-secondary'}"),
                    A("Pending", href="/admin/matches?status=pending", cls=f"btn btn-sm {'btn-primary' if status == 'pending' else 'btn-secondary'}"),
                    A("Completed", href="/admin/matches?status=completed", cls=f"btn btn-sm {'btn-primary' if status == 'completed' else 'btn-secondary'}"),
                    A("Cancelled", href="/admin/matches?status=cancelled", cls=f"btn btn-sm {'btn-primary' if status == 'cancelled' else 'btn-secondary'}"),
                ),
                Table(cls="admin-table")(
                    Thead(
                        Tr(
                            Th("ID"),
                            Th("Buy Order"),
                            Th("Sell Order"),
                            Th("Qty"),
                            Th("Rate"),
                            Th("Status"),
                            Th("Created"),
                            Th("Actions"),
                        )
                    ),
                    Tbody(
                        *[Tr(
                            Td(str(match.id)),
                            Td(f"#{match.buy_order_id}"),
                            Td(f"#{match.sell_order_id}"),
                            Td(str(match.quantity)),
                            Td(f"{match.items_per_diamond}/◆"),
                            Td(status_badge(match.status)),
                            Td(match.created_at[:10] if match.created_at else ""),
                            Td(cls="actions")(
                                A("Edit", href=f"/admin/matches/{match.id}/edit", cls="btn btn-sm btn-primary"),
                            ),
                        ) for match in page_matches]
                    ),
                ),
                Div(cls="pagination")(
                    *[A(str(p), href=f"/admin/matches?page={p}&status={status or ''}", cls="active" if p == page else "")
                      for p in range(1, min(total_pages + 1, 10))]
                ) if total_pages > 1 else None,
                P(f"Showing {offset + 1}-{min(offset + per_page, total)} of {total} matches"),
            ),
            active="matches"
        )

    @rt("/admin/matches/{id}/edit")
    def admin_matches_edit(id: int, sess):
        if not check_admin(sess):
            return Redirect("/admin/login")

        match = matches[id]

        return admin_page(f"Edit Match #{id}",
            H1(f"Edit Match #{id}"),
            Div(cls="admin-card")(
                Form(cls="admin-form", method="post")(
                    Label("Buy Order ID"),
                    Input(value=f"#{match.buy_order_id}", disabled=True),

                    Label("Sell Order ID"),
                    Input(value=f"#{match.sell_order_id}", disabled=True),

                    Label("Quantity"),
                    Input(type="number", name="quantity", value=str(match.quantity)),

                    Label("Items per Diamond"),
                    Input(type="number", name="items_per_diamond", value=str(match.items_per_diamond), step="0.1"),

                    Label("Status"),
                    Select(name="status")(
                        Option("Pending", value="pending", selected=match.status == "pending"),
                        Option("Completed", value="completed", selected=match.status == "completed"),
                        Option("Cancelled", value="cancelled", selected=match.status == "cancelled"),
                    ),

                    Div(cls="actions")(
                        Button("Save Changes", cls="btn btn-primary"),
                        A("Cancel", href="/admin/matches", cls="btn btn-secondary"),
                    ),
                ),
            ),
            active="matches"
        )

    @rt("/admin/matches/{id}/edit", methods=["POST"])
    def matches_edit_post(id: int, sess, quantity: int, items_per_diamond: float, status: str):
        if not check_admin(sess):
            return RedirectResponse("/admin/login", status_code=303)

        matches.update(
            id=id,
            quantity=quantity,
            items_per_diamond=items_per_diamond,
            status=status,
        )
        return RedirectResponse("/admin/matches", status_code=303)

    # ------------------------------------------------------------------
    # PRICE HISTORY (READ-ONLY)
    # ------------------------------------------------------------------

    @rt("/admin/prices")
    def admin_prices_list(sess, page: int = 1):
        if not check_admin(sess):
            return Redirect("/admin/login")

        per_page = 50
        offset = (page - 1) * per_page

        all_prices = list(price_history(order_by="created_at DESC"))
        total = len(all_prices)
        page_prices = all_prices[offset:offset + per_page]
        total_pages = (total + per_page - 1) // per_page

        return admin_page("Price History",
            H1("Price History"),
            Div(cls="admin-card")(
                P("Price history is recorded automatically when orders are created. This view is read-only."),
                Table(cls="admin-table")(
                    Thead(
                        Tr(
                            Th("ID"),
                            Th("Item"),
                            Th("Rate"),
                            Th("Quantity"),
                            Th("Source"),
                            Th("Created"),
                        )
                    ),
                    Tbody(
                        *[Tr(
                            Td(str(p.id)),
                            Td(items[p.item_id].name if p.item_id else "?"),
                            Td(f"{p.items_per_diamond}/◆"),
                            Td(str(p.quantity)),
                            Td(Span(p.source, cls="badge badge-blue")),
                            Td(p.created_at[:16] if p.created_at else ""),
                        ) for p in page_prices]
                    ),
                ),
                Div(cls="pagination")(
                    *[A(str(p), href=f"/admin/prices?page={p}", cls="active" if p == page else "")
                      for p in range(1, min(total_pages + 1, 10))]
                ) if total_pages > 1 else None,
                P(f"Showing {offset + 1}-{min(offset + per_page, total)} of {total} price records"),
            ),
            active="prices"
        )
