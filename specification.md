# MC Mall - Database & Admin Refactor Specification

## Problem Statement

The current system has two critical issues:

1. **Data Loss on Restart**: The `import_items_from_csv()` function only runs when the items table is empty, meaning any code changes that require a fresh DB wipe all user data (orders, price history, matches).

2. **No Admin UI for Non-Technical Users**: The 3 admin/ops need to edit items, manage orders, and view data without using SQL or technical tools.

## Constraints

- **$0 recurring cost** - This serves community members, not paying customers
- **Python/FastHTML ecosystem** - No Node.js dependencies
- **Self-hosted** - No external services that can terminate inactive projects
- **Non-technical admin friendly** - Simple forms for ops who aren't developers

---

## Solution: Native FastHTML Admin

### Why This Approach

| Requirement | Native FastHTML Admin |
|-------------|----------------------|
| Cost | Free |
| Language | Python only |
| Admin UI | Built with same stack as app |
| Maintenance | You own it, no upstream breaking changes |
| Hosting | Single process, no compatibility issues |

External admin libraries (SQLAdmin, etc.) have compatibility issues with FastHTML's routing. Instead, we use FastHTML's built-in guardrails for CRUD:

| Pattern | FastHTML Utility | What it handles |
|---------|------------------|-----------------|
| DB → Form | `fill_form(form, obj)` | Populates inputs from dataclass |
| Form → Dataclass | Type annotations | `def update(item: Item)` auto-deserializes |
| Dataclass → DB | FastLite | `items.update(item)` |
| Schema contract | `items.dataclass()` | Single source of truth |

---

## Data Models

### Schema (FastLite)

```
items
  id: int (PK)
  item_id: str (minecraft item ID, e.g., "cobblestone")
  name: str
  max_stack: int
  is_djia: bool
  is_farmable: bool

orders
  id: int (PK)
  item_id: int (FK → items)
  player_name: str
  order_type: str ("buy" | "sell")
  quantity: int
  items_per_diamond: float
  notes: str
  status: str ("open" | "matched" | "fulfilled" | "cancelled")
  is_standing: bool
  created_at: str (ISO timestamp)

price_history
  id: int (PK)
  item_id: int (FK → items)
  items_per_diamond: float
  quantity: int
  source: str ("listing" | "trade")
  created_at: str (ISO timestamp)

matches
  id: int (PK)
  buy_order_id: int (FK → orders)
  sell_order_id: int (FK → orders)
  quantity: int
  items_per_diamond: float
  status: str ("pending" | "completed" | "cancelled")
  created_at: str (ISO timestamp)
```

### Dataclass Generation

FastLite auto-generates dataclasses from tables:

```python
Item = items.dataclass()
Order = orders.dataclass()
PricePoint = price_history.dataclass()
Match = matches.dataclass()
```

These dataclasses are the contract between DB, forms, and route handlers.

---

## Data Persistence: Upsert Pattern

### Problem
Current `import_items_from_csv()` only runs on empty DB → data loss on schema changes.

### Solution
Replace with upsert that preserves existing data:

```python
def sync_items_from_csv():
    """Upsert items from CSV - preserves existing orders/prices"""
    existing_ids = {item.item_id for item in items()}

    for row in csv_data:
        if row['item_id'] in existing_ids:
            # Update existing item
            item = items(where=f"item_id = '{row['item_id']}'", limit=1)[0]
            items.update(id=item.id, name=row['name'],
                        is_djia=row['item_id'] in DJIA_ITEMS, ...)
        else:
            # Insert new item
            items.insert(**row)
```

---

## Admin UI: Native FastHTML Routes

### Design Principles

1. **Same patterns as main app** - No new concepts to learn
2. **Dataclass as contract** - Form fields match dataclass fields
3. **`fill_form` for population** - No manual field-by-field assignment
4. **Type annotations for parsing** - `def post(item: Item)` handles deserialization

### Admin Route Pattern

```python
# Form definition (once per model)
def item_form(item=None):
    form = Form(
        Hidden(id="id"),
        Input(id="item_id", placeholder="minecraft:cobblestone"),
        Input(id="name", placeholder="Cobblestone"),
        Input(id="max_stack", type="number", value="64"),
        CheckboxX(id="is_djia", label="DJIA Item"),
        CheckboxX(id="is_farmable", label="Farmable"),
        Button("Save"),
        method="post"
    )
    return fill_form(form, item) if item else form

# List view
@rt("/admin/items")
def get():
    return Page(
        admin_nav(),
        H2("Items"),
        Table(
            Thead(Tr(Th("ID"), Th("Name"), Th("DJIA"), Th("Actions"))),
            Tbody(*[Tr(
                Td(i.item_id),
                Td(i.name),
                Td("✓" if i.is_djia else ""),
                Td(A("Edit", href=f"/admin/items/{i.id}"))
            ) for i in items()])
        ),
        A("+ New Item", href="/admin/items/new")
    )

# Edit view - fill_form handles population
@rt("/admin/items/{id}")
def get(id: int):
    return Page(admin_nav(), H2("Edit Item"), item_form(items[id]))

# Update - type annotation handles parsing
@rt("/admin/items/{id}")
def post(item: Item):
    items.update(item)
    return Redirect("/admin/items")

# Create view
@rt("/admin/items/new")
def get():
    return Page(admin_nav(), H2("New Item"), item_form())

# Insert
@rt("/admin/items/new")
def post(item: Item):
    items.insert(item)
    return Redirect("/admin/items")
```

### Admin Authentication

Simple session-based password check:

```python
def admin_auth(req, sess):
    """Beforeware to protect /admin/* routes"""
    if req.url.path.startswith('/admin'):
        if not sess.get('is_admin'):
            return Redirect('/admin/login')

@rt("/admin/login")
def get():
    return Form(
        Input(id="password", type="password", placeholder="Password"),
        Button("Login"),
        method="post"
    )

@rt("/admin/login")
def post(password: str, sess):
    if password == os.environ.get("ADMIN_PASSWORD", "changeme"):
        sess['is_admin'] = True
        return Redirect("/admin")
    return Redirect("/admin/login")
```

---

## File Structure

```
mc-mall/
├── main.py              # FastHTML app + public routes
├── admin.py             # Admin routes (NEW - native FastHTML)
├── config.py            # DJIA categories, item tags
├── components.py        # UI components
├── utils.py             # Helpers (parse_qty, format_rate, etc.)
├── data/
│   └── mc_mall.db       # SQLite database
├── assets/
│   └── items_1.21.8/    # Item icons
└── pyproject.toml
```

---

## Dependencies

```toml
[project]
dependencies = [
    "python-fasthtml>=0.12.0",
]
```

No additional dependencies needed - FastHTML includes everything for admin CRUD.

---

## Success Criteria

1. **Data Persistence**: Restart app with existing DB → all orders, prices, matches preserved
2. **Item Sync**: Add new item to DJIA config → appears in DB on restart, existing data unchanged
3. **Admin Access**: Non-technical user can log into `/admin`, view orders, edit item properties
4. **No Regressions**: All existing functionality (buy/sell forms, matching, bulk listing) works unchanged

---

## Implementation Checklist

### Phase 1: Data Persistence (Complete)
- [x] Implement `sync_items_from_csv()` with upsert logic
- [x] Call sync on startup after initial import
- [ ] Test: Delete DB, restart → items imported
- [ ] Test: Restart with existing DB → data preserved

### Phase 2: Admin Routes
- [ ] Create `admin.py` with native FastHTML routes
- [ ] Implement admin authentication (session-based)
- [ ] Items: List, Create, Edit, Delete
- [ ] Orders: List, Edit status, Delete
- [ ] Matches: List, Edit status
- [ ] Price History: List only (read-only)

### Phase 3: Polish
- [ ] Admin navigation component
- [ ] Search/filter on list views
- [ ] Confirmation dialogs for delete
- [ ] Flash messages for success/error

### Phase 4: Verify No Regressions
- [ ] Home page loads with categories
- [ ] Item detail pages work
- [ ] Buy/Sell forms submit correctly
- [ ] Bulk listing works
- [ ] Order matching works

### Environment Variables
```bash
ADMIN_PASSWORD=<secure-password>
```

---

## Open Questions

1. Should categories/supercategories also move to DB, or stay in config?
   - **Recommendation**: Stay in config. They change rarely and are code-coupled.

2. Should item tags (emerald, excess) move to DB?
   - **Recommendation**: Stay in config. Simple lookup, rarely changes.

3. Future: User accounts and auth?
   - **Recommendation**: Defer. Current player_name system works. Add later if needed.
