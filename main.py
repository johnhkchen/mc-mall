from fasthtml.common import *
from datetime import datetime, timedelta
import csv
import os
from pathlib import Path
from starlette.middleware.sessions import SessionMiddleware

from admin import register_admin_routes

# Database setup with FastLite (SQLite)
db = database("data/mc_mall.db")

# ============================================================================
# TABLES
# ============================================================================

items = db.t.items
if items not in db.t:
    items.create(
        id=int,
        item_id=str,
        name=str,
        max_stack=int,
        is_djia=bool,
        is_farmable=bool,
        pk="id",
    )

price_history = db.t.price_history
if price_history not in db.t:
    price_history.create(
        id=int,
        item_id=int,
        items_per_diamond=float,  # "128 per diamond" = 128.0
        quantity=int,
        source=str,
        created_at=str,
        pk="id",
    )

orders = db.t.orders
if orders not in db.t:
    orders.create(
        id=int,
        item_id=int,
        player_name=str,
        order_type=str,
        quantity=int,
        items_per_diamond=float,  # "128 per diamond" = 128.0
        notes=str,
        status=str,
        is_standing=bool,
        created_at=str,
        pk="id",
    )

matches = db.t.matches
if matches not in db.t:
    matches.create(
        id=int,
        buy_order_id=int,
        sell_order_id=int,
        quantity=int,
        items_per_diamond=float,
        status=str,
        created_at=str,
        pk="id",
    )

Item = items.dataclass()
PricePoint = price_history.dataclass()
Order = orders.dataclass()
Match = matches.dataclass()

# ============================================================================
# DJIA - Core Commodity Index organized by Supercategory > Category
# All infinitely renewable items that can be industrially farmed
# Prices in "items per diamond" (MC economy convention)
# ============================================================================

DJIA_SUPERCATEGORIES = {
    "Dyed Blocks": {
        "icon": "red_dye",
        "description": "All 16-color dyeable items",
        "categories": {
            "Dyes": {
                "icon": "red_dye",
                "description": "All 16 dye colors - flower & mob farms",
                "items": [
                    'white_dye', 'light_gray_dye', 'gray_dye', 'black_dye',
                    'brown_dye', 'red_dye', 'orange_dye', 'yellow_dye',
                    'lime_dye', 'green_dye', 'cyan_dye', 'light_blue_dye',
                    'blue_dye', 'purple_dye', 'magenta_dye', 'pink_dye',
                ]
            },
            "Wool": {
                "icon": "white_wool",
                "description": "All 16 wool colors - sheep farms",
                "items": [
                    'white_wool', 'light_gray_wool', 'gray_wool', 'black_wool',
                    'brown_wool', 'red_wool', 'orange_wool', 'yellow_wool',
                    'lime_wool', 'green_wool', 'cyan_wool', 'light_blue_wool',
                    'blue_wool', 'purple_wool', 'magenta_wool', 'pink_wool',
                ]
            },
            "Concrete": {
                "icon": "white_concrete",
                "description": "All 16 concrete colors - sand & gravel farms",
                "items": [
                    'white_concrete', 'light_gray_concrete', 'gray_concrete', 'black_concrete',
                    'brown_concrete', 'red_concrete', 'orange_concrete', 'yellow_concrete',
                    'lime_concrete', 'green_concrete', 'cyan_concrete', 'light_blue_concrete',
                    'blue_concrete', 'purple_concrete', 'magenta_concrete', 'pink_concrete',
                ]
            },
            "Terracotta": {
                "icon": "red_terracotta",
                "description": "All 16 terracotta colors - clay farms",
                "items": [
                    'white_terracotta', 'light_gray_terracotta', 'gray_terracotta', 'black_terracotta',
                    'brown_terracotta', 'red_terracotta', 'orange_terracotta', 'yellow_terracotta',
                    'lime_terracotta', 'green_terracotta', 'cyan_terracotta', 'light_blue_terracotta',
                    'blue_terracotta', 'purple_terracotta', 'magenta_terracotta', 'pink_terracotta',
                ]
            },
            "Stained Glass": {
                "icon": "red_stained_glass",
                "description": "All 16 glass colors - sand farms",
                "items": [
                    'white_stained_glass', 'light_gray_stained_glass', 'gray_stained_glass', 'black_stained_glass',
                    'brown_stained_glass', 'red_stained_glass', 'orange_stained_glass', 'yellow_stained_glass',
                    'lime_stained_glass', 'green_stained_glass', 'cyan_stained_glass', 'light_blue_stained_glass',
                    'blue_stained_glass', 'purple_stained_glass', 'magenta_stained_glass', 'pink_stained_glass',
                ]
            },
        }
    },
    "Nature": {
        "icon": "oak_log",
        "description": "Organic materials from farms",
        "categories": {
            "Logs": {
                "icon": "oak_log",
                "description": "Tree & fungus farms - all renewable wood types",
                "items": [
                    'oak_log', 'spruce_log', 'birch_log', 'jungle_log',
                    'acacia_log', 'dark_oak_log', 'cherry_log', 'mangrove_log',
                    'crimson_stem', 'warped_stem',
                    'bamboo_block',
                ]
            },
            "Crops": {
                "icon": "hay_block",
                "description": "Auto-farmable food & plant materials",
                "items": [
                    'hay_block', 'carrot', 'potato', 'beetroot',
                    'melon', 'pumpkin',
                    'sugar_cane', 'cactus', 'kelp',
                    'dried_kelp_block',
                ]
            },
            "Mob Drops": {
                "icon": "bone_block",
                "description": "Mob farms - skeletons, slimes, creepers, etc",
                "items": [
                    'bone_block', 'slime_block', 'honey_block',
                    'string', 'gunpowder', 'rotten_flesh', 'spider_eye',
                    'ender_pearl', 'blaze_rod', 'phantom_membrane',
                    'leather', 'rabbit_hide',
                ]
            },
            "Bonemealable": {
                "icon": "poppy",
                "description": "Flowers & plants farmable with bonemeal",
                "items": [
                    'poppy', 'dandelion', 'blue_orchid', 'allium',
                    'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip',
                    'oxeye_daisy', 'cornflower', 'lily_of_the_valley',
                    'sunflower', 'lilac', 'rose_bush', 'peony',
                    'torchflower', 'fern', 'glow_lichen', 'seagrass',
                    'sea_pickle', 'big_dripleaf', 'small_dripleaf',
                ]
            },
        }
    },
    "Mined Blocks": {
        "icon": "cobblestone",
        "description": "Stone, ores, and mined resources",
        "categories": {
            "Stone": {
                "icon": "cobblestone",
                "description": "Common stone - cobble gens, stone farms",
                "items": [
                    'cobblestone', 'stone', 'cobbled_deepslate', 'deepslate',
                    'dirt',
                ]
            },
            "Minerals": {
                "icon": "calcite",
                "description": "Rarer stones - market maker opportunity",
                "items": [
                    'granite', 'diorite', 'andesite', 'calcite', 'tuff',
                    'mud', 'grass_block', 'podzol', 'mycelium', 'coarse_dirt',
                    'terracotta',
                ]
            },
            "Ore Blocks": {
                "icon": "iron_block",
                "description": "Compressed ores & metals - golem, piglin, raid farms",
                "items": [
                    'iron_block', 'gold_block', 'copper_block',
                    'emerald_block', 'redstone_block',
                    'coal_block', 'lapis_block',
                ]
            },
            "Reagents": {
                "icon": "quartz",
                "description": "Crafting materials from mining & farms",
                "items": [
                    'quartz', 'amethyst_shard',
                    'prismarine_shard', 'prismarine_crystals',
                    'clay_ball', 'brick', 'sand', 'gravel',
                    'obsidian', 'crying_obsidian',
                ]
            },
        }
    },
    "Consumables": {
        "icon": "firework_rocket",
        "description": "Items that get used up",
        "categories": {
            "Rockets": {
                "icon": "firework_rocket",
                "description": "Firework rockets for elytra flight",
                "items": [
                    'firework_rocket',
                ]
            },
            "Food": {
                "icon": "golden_carrot",
                "description": "Cooked & prepared foods",
                "items": [
                    'golden_carrot', 'cooked_beef', 'cooked_porkchop', 'cooked_chicken',
                    'cooked_mutton', 'cooked_rabbit', 'cooked_cod', 'cooked_salmon',
                    'bread', 'baked_potato', 'pumpkin_pie', 'cake',
                ]
            },
            "Potions": {
                "icon": "potion",
                "description": "Brewing ingredients & potions",
                "items": [
                    'glass_bottle', 'nether_wart', 'blaze_powder',
                    'ghast_tear', 'magma_cream', 'fermented_spider_eye',
                    'glistering_melon_slice', 'rabbit_foot',
                ]
            },
            "Arrows": {
                "icon": "arrow",
                "description": "Arrows & tipped arrows",
                "items": [
                    'arrow', 'spectral_arrow',
                ]
            },
        }
    },
    "Biome Blocks": {
        "icon": "cherry_leaves",
        "description": "Biome-specific blocks & decorations",
        "categories": {
            "Lush Caves": {
                "icon": "azalea",
                "description": "Lush cave biome items",
                "items": [
                    'moss_block', 'moss_carpet',
                    'azalea', 'flowering_azalea', 'azalea_leaves', 'flowering_azalea_leaves',
                    'rooted_dirt', 'spore_blossom',
                ]
            },
            "Dripstone Caves": {
                "icon": "pointed_dripstone",
                "description": "Dripstone cave biome items",
                "items": [
                    'dripstone_block', 'pointed_dripstone',
                ]
            },
            "Ocean": {
                "icon": "tube_coral_block",
                "description": "Warm ocean coral & marine items",
                "items": [
                    'tube_coral_block', 'brain_coral_block', 'bubble_coral_block',
                    'fire_coral_block', 'horn_coral_block',
                    'sponge', 'wet_sponge', 'lily_pad',
                ]
            },
            "Swamp": {
                "icon": "mud",
                "description": "Swamp & mangrove biome items",
                "items": [
                    'mud', 'packed_mud', 'mud_bricks',
                ]
            },
            "Deep Dark": {
                "icon": "sculk",
                "description": "Deep dark biome sculk blocks",
                "items": [
                    'sculk', 'sculk_vein', 'sculk_catalyst', 'sculk_sensor',
                ]
            },
            "Nether": {
                "icon": "nether_wart_block",
                "description": "Nether biome blocks",
                "items": [
                    'netherrack', 'basalt', 'blackstone',
                    'nether_wart_block', 'warped_wart_block',
                    'soul_sand', 'soul_soil',
                    'crimson_nylium', 'warped_nylium',
                    'weeping_vines', 'twisting_vines',
                    'crimson_roots', 'warped_roots',
                    'nether_sprouts',
                ]
            },
            "End": {
                "icon": "purpur_block",
                "description": "End dimension blocks",
                "items": [
                    'end_stone',
                    'purpur_block', 'purpur_pillar',
                    'chorus_plant', 'chorus_flower', 'chorus_fruit', 'popped_chorus_fruit',
                    'end_rod',
                ]
            },
            "Ocean Monument": {
                "icon": "prismarine",
                "description": "Guardian farm & monument blocks",
                "items": [
                    'prismarine', 'prismarine_bricks', 'dark_prismarine',
                ]
            },
            "Smelted Blocks": {
                "icon": "smooth_stone",
                "description": "Blocks created by smelting",
                "items": [
                    'glass', 'smooth_stone', 'smooth_sandstone', 'smooth_red_sandstone',
                    'smooth_basalt', 'bricks', 'nether_bricks',
                    'cracked_stone_bricks', 'cracked_nether_bricks',
                    'cracked_deepslate_bricks', 'cracked_deepslate_tiles',
                ]
            },
        }
    },
    "Functional Blocks": {
        "icon": "crafting_table",
        "description": "Workstations, storage, lights, and redstone",
        "categories": {
            "Workstations": {
                "icon": "crafting_table",
                "description": "Crafting & processing stations",
                "items": [
                    'crafting_table', 'furnace', 'blast_furnace', 'smoker',
                    'anvil', 'grindstone', 'stonecutter', 'smithing_table',
                    'cartography_table', 'loom', 'composter',
                    'brewing_stand', 'cauldron', 'enchanting_table',
                ]
            },
            "Storage": {
                "icon": "chest",
                "description": "Containers for item storage",
                "items": [
                    'chest', 'barrel', 'ender_chest',
                    'shulker_shell', 'shulker_box',
                ]
            },
            "Lights": {
                "icon": "glowstone",
                "description": "Light sources - nether, ocean, frog farms",
                "items": [
                    'torch', 'lantern', 'soul_lantern', 'jack_o_lantern',
                    'glowstone', 'sea_lantern', 'shroomlight',
                    'ochre_froglight', 'pearlescent_froglight', 'verdant_froglight',
                ]
            },
            "Redstone": {
                "icon": "redstone",
                "description": "Automation & technical components",
                "items": [
                    'redstone', 'piston', 'sticky_piston', 'observer',
                    'hopper', 'dispenser', 'dropper', 'comparator',
                    'repeater', 'target', 'lever', 'tnt', 'redstone_lamp',
                    'redstone_torch', 'daylight_detector', 'note_block',
                    'tripwire_hook', 'lightning_rod', 'copper_bulb',
                    'calibrated_sculk_sensor', 'crafter',
                ]
            },
            "Rails": {
                "icon": "powered_rail",
                "description": "Rail transport systems",
                "items": [
                    'rail', 'powered_rail', 'detector_rail', 'activator_rail',
                ]
            },
        }
    },
}

# Build flat category lookup and items list for backward compatibility
DJIA_CATEGORIES = {}
DJIA_ITEMS = []
for super_data in DJIA_SUPERCATEGORIES.values():
    for cat_name, cat_data in super_data["categories"].items():
        DJIA_CATEGORIES[cat_name] = cat_data
        DJIA_ITEMS.extend(cat_data["items"])

# ============================================================================
# ITEM TAGS - Mini-icons overlay system for items
# Tags display as small icons in the bottom-right corner of item slots
# ============================================================================

# Tag definitions: icon and tooltip for each tag type
ITEM_TAG_DEFS = {
    "emerald": {
        "icon": "emerald",
        "tooltip": "Best villager trade - convert to emeralds",
    },
    "excess": {
        "icon": "minecart",
        "tooltip": "Bulk excess - players often have oodles to dump",
    },
}

# Items with tags - maps item_id to list of tag names
# Emerald tag: items that are most cost-efficient for villager trading
ITEM_TAGS = {
    # Farmer trades (best bulk trades)
    'wheat': ['emerald'],           # 20 wheat → 1 emerald
    'carrot': ['emerald'],          # 22 carrots → 1 emerald
    'potato': ['emerald'],          # 26 potatoes → 1 emerald
    'beetroot': ['emerald'],        # 15 beetroot → 1 emerald
    'pumpkin': ['emerald'],         # 6 pumpkins → 1 emerald
    'melon_slice': ['emerald'],     # 4 melons → 1 emerald (via melon block trade)
    # Librarian/cartographer
    'paper': ['emerald'],           # 24 paper → 1 emerald
    'sugar_cane': ['emerald'],      # Makes paper (3 cane = 3 paper)
    'glass': ['emerald'],           # 11 glass panes → 1 emerald (6 glass = 16 panes)
    # Cleric
    'rotten_flesh': ['emerald'],    # 32 rotten flesh → 1 emerald
    'quartz': ['emerald'],          # 12 nether quartz → 1 emerald
    # Fletcher
    'stick': ['emerald'],           # 32 sticks → 1 emerald
    'string': ['emerald'],          # 24 string → 1 emerald
    # Shepherd
    'white_wool': ['emerald'],      # 18 wool → 1 emerald
    # Stone mason
    'clay_ball': ['emerald'],       # 10 clay → 1 emerald
    'stone': ['emerald'],           # 20 stone → 1 emerald
    'dripstone_block': ['emerald'], # 10 dripstone → 1 emerald
    # Leatherworker
    'leather': ['emerald'],         # 6 leather → 1 emerald
    # Fisherman
    'coal': ['emerald'],            # 10 coal → 1 emerald (journeyman)
    # ===================
    # Excess tag: truly common items players want to dump
    # ===================
    'cobblestone': ['excess'],
    'cobbled_deepslate': ['excess'],
    'dirt': ['excess'],
    'netherrack': ['excess'],
    # Mason trades (uncommon enough to hoard)
    'granite': ['emerald'],
    'diorite': ['emerald'],
    'andesite': ['emerald'],
}


def get_item_tags(item_id: str) -> list:
    """Get list of tag names for an item"""
    return ITEM_TAGS.get(item_id, [])


# ============================================================================
# APP SETUP - Minecraft-style UI
# ============================================================================

# Minecraft inventory colors
MC_COLORS = {
    'bg': '#c6c6c6',           # inventory gray
    'slot': '#8b8b8b',         # slot dark gray
    'slot_hover': '#a0a0a0',   # slot hover
    'border_dark': '#373737',  # dark border
    'border_light': '#ffffff', # light border (3D effect)
    'text': '#404040',         # dark text
    'text_light': '#fcfcfc',   # light text (for quantities)
    'green': '#55ff55',        # buy/positive
    'gold': '#ffaa00',         # sell/gold
}

app, rt = fast_app(
    pico=False,  # Disable Pico, use custom Minecraft style
    hdrs=[
        Link(rel="preconnect", href="https://fonts.googleapis.com"),
        Link(rel="preconnect", href="https://fonts.gstatic.com", crossorigin=True),
        Link(rel="stylesheet", href="https://fonts.googleapis.com/css2?family=VT323&display=swap"),
        Style(f"""
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}

            body {{
                font-family: 'VT323', monospace;
                font-size: 18px;
                background: #2d2d2d;
                color: {MC_COLORS['text']};
                min-height: 100vh;
                padding: 20px;
            }}

            /* Minecraft-style container (like inventory window) */
            .mc-container {{
                max-width: 900px;
                margin: 0 auto;
                background: {MC_COLORS['bg']};
                border: 4px solid;
                border-color: {MC_COLORS['border_light']} {MC_COLORS['border_dark']} {MC_COLORS['border_dark']} {MC_COLORS['border_light']};
                padding: 8px;
            }}

            .mc-title {{
                background: {MC_COLORS['slot']};
                color: {MC_COLORS['text']};
                padding: 8px 12px;
                margin-bottom: 8px;
                font-size: 24px;
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
            }}

            /* Navigation like hotbar */
            .mc-nav {{
                display: flex;
                gap: 4px;
                margin-bottom: 12px;
                padding: 4px;
                background: {MC_COLORS['slot']};
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
            }}

            .mc-nav a {{
                display: flex;
                align-items: center;
                gap: 6px;
                padding: 8px 16px;
                background: {MC_COLORS['bg']};
                color: {MC_COLORS['text']};
                text-decoration: none;
                border: 2px solid;
                border-color: {MC_COLORS['border_light']} {MC_COLORS['border_dark']} {MC_COLORS['border_dark']} {MC_COLORS['border_light']};
                font-size: 20px;
            }}

            .mc-nav a:hover {{
                background: {MC_COLORS['slot_hover']};
            }}

            .mc-nav a img {{
                width: 24px;
                height: 24px;
                image-rendering: pixelated;
            }}

            /* Inventory grid */
            .mc-grid {{
                display: grid;
                grid-template-columns: repeat(9, 1fr);
                gap: 4px;
                padding: 8px;
                background: {MC_COLORS['slot']};
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
            }}

            /* Single inventory slot */
            .mc-slot {{
                aspect-ratio: 1;
                background: {MC_COLORS['slot']};
                border: 2px solid;
                border-color: #373737 #8b8b8b #8b8b8b #373737;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                position: relative;
                cursor: pointer;
                text-decoration: none;
                min-height: 64px;
            }}

            .mc-slot:hover {{
                background: {MC_COLORS['slot_hover']};
                border-color: #ffffff #555555 #555555 #ffffff;
            }}

            .mc-slot img {{
                width: 48px;
                height: 48px;
                image-rendering: pixelated;
                image-rendering: -moz-crisp-edges;
                image-rendering: crisp-edges;
            }}

            /* Stack count in corner */
            .mc-slot .stack-count {{
                position: absolute;
                bottom: 2px;
                right: 4px;
                color: {MC_COLORS['text_light']};
                font-size: 16px;
                text-shadow: 2px 2px 0 #3f3f3f;
            }}

            /* Price overlay */
            .mc-slot .price-tag {{
                position: absolute;
                top: 2px;
                left: 2px;
                font-size: 12px;
                color: {MC_COLORS['gold']};
                text-shadow: 1px 1px 0 #3f3f3f;
            }}

            /* Mini-tag icons (bottom-right corner) */
            .mc-slot .item-tags {{
                position: absolute;
                bottom: 2px;
                right: 2px;
                display: flex;
                gap: 1px;
            }}

            .mc-slot .item-tag {{
                width: 16px;
                height: 16px;
                image-rendering: pixelated;
                filter: drop-shadow(1px 1px 0 #3f3f3f);
            }}

            /* Tooltip on hover */
            .mc-slot .tooltip {{
                display: none;
                position: absolute;
                bottom: 100%;
                left: 50%;
                transform: translateX(-50%);
                background: #100010;
                border: 2px solid #250025;
                color: white;
                padding: 6px 10px;
                white-space: nowrap;
                z-index: 100;
                font-size: 16px;
                margin-bottom: 4px;
            }}

            .mc-slot:hover .tooltip {{
                display: block;
            }}

            .tooltip .item-name {{
                color: white;
            }}

            .tooltip .item-price {{
                color: {MC_COLORS['gold']};
            }}

            .tooltip .item-djia {{
                color: #55ff55;
                font-size: 14px;
            }}

            /* Section headers */
            .mc-section {{
                margin: 12px 0 8px 0;
                padding: 4px 8px;
                background: {MC_COLORS['slot']};
                color: {MC_COLORS['text']};
                font-size: 20px;
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
            }}

            /* Order cards (chest-style) */
            .mc-order {{
                background: {MC_COLORS['bg']};
                border: 2px solid;
                border-color: {MC_COLORS['border_light']} {MC_COLORS['border_dark']} {MC_COLORS['border_dark']} {MC_COLORS['border_light']};
                padding: 8px;
                margin-bottom: 8px;
                display: flex;
                gap: 12px;
                align-items: center;
            }}

            .mc-order.buy {{
                border-left: 4px solid {MC_COLORS['green']};
            }}

            .mc-order.sell {{
                border-left: 4px solid {MC_COLORS['gold']};
            }}

            .mc-order .item-icon {{
                width: 48px;
                height: 48px;
                image-rendering: pixelated;
            }}

            .mc-order .order-info {{
                flex: 1;
            }}

            .mc-order .order-type {{
                font-size: 14px;
                padding: 2px 6px;
                margin-right: 8px;
            }}

            .mc-order .order-type.buy {{
                background: #224422;
                color: {MC_COLORS['green']};
            }}

            .mc-order .order-type.sell {{
                background: #442200;
                color: {MC_COLORS['gold']};
            }}

            .mc-order .player {{
                color: #888;
                font-size: 16px;
            }}

            /* Forms */
            .mc-form {{
                background: {MC_COLORS['slot']};
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
                padding: 12px;
            }}

            .mc-form label {{
                display: block;
                margin-bottom: 4px;
                color: {MC_COLORS['text']};
            }}

            .mc-form input, .mc-form select, .mc-form textarea {{
                width: 100%;
                padding: 8px;
                margin-bottom: 12px;
                font-family: 'VT323', monospace;
                font-size: 18px;
                background: {MC_COLORS['bg']};
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
                color: {MC_COLORS['text']};
            }}

            .mc-form input:focus, .mc-form select:focus {{
                outline: none;
                background: white;
            }}

            .mc-btn {{
                display: inline-block;
                padding: 8px 20px;
                font-family: 'VT323', monospace;
                font-size: 20px;
                background: {MC_COLORS['bg']};
                color: {MC_COLORS['text']};
                border: 2px solid;
                border-color: {MC_COLORS['border_light']} {MC_COLORS['border_dark']} {MC_COLORS['border_dark']} {MC_COLORS['border_light']};
                cursor: pointer;
                text-decoration: none;
            }}

            .mc-btn:hover {{
                background: {MC_COLORS['slot_hover']};
            }}

            .mc-btn:active {{
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
            }}

            .mc-btn.primary {{
                background: #5a5;
                color: white;
            }}

            .mc-btn.primary:hover {{
                background: #6b6;
            }}

            /* Price chart */
            .mc-chart {{
                height: 60px;
                background: {MC_COLORS['slot']};
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
                display: flex;
                align-items: flex-end;
                padding: 4px;
                gap: 2px;
                margin: 8px 0;
            }}

            .mc-chart .bar {{
                flex: 1;
                background: {MC_COLORS['green']};
                min-width: 4px;
            }}

            /* Empty slot placeholder */
            .mc-slot.empty {{
                opacity: 0.5;
            }}

            /* Category sections */
            .category-section {{
                margin-bottom: 8px;
            }}

            .category-section .mc-grid {{
                grid-template-columns: repeat(auto-fill, minmax(64px, 1fr));
            }}

            /* Supercategory sections */
            .supercategory {{
                margin-bottom: 16px;
            }}

            .supercategory-header {{
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 8px 12px;
                background: #5a5a5a;
                color: white;
                cursor: pointer;
                user-select: none;
                border: 2px solid;
                border-color: #888888 #333333 #333333 #888888;
                font-size: 22px;
            }}

            .supercategory-header:hover {{
                background: #666666;
            }}

            .supercategory-header img {{
                width: 24px;
                height: 24px;
                image-rendering: pixelated;
            }}

            .supercategory-header .arrow {{
                margin-left: auto;
                transition: transform 0.2s;
            }}

            .supercategory-header.collapsed .arrow {{
                transform: rotate(-90deg);
            }}

            .supercategory-content {{
                padding: 8px;
                background: {MC_COLORS['bg']};
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
                border-top: none;
            }}

            .supercategory-content.hidden {{
                display: none;
            }}

            /* Collapsible category within supercategory */
            .category-header {{
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 4px 8px;
                background: {MC_COLORS['slot']};
                color: {MC_COLORS['text']};
                cursor: pointer;
                user-select: none;
                border: 2px solid;
                border-color: {MC_COLORS['border_dark']} {MC_COLORS['border_light']} {MC_COLORS['border_light']} {MC_COLORS['border_dark']};
                font-size: 18px;
                margin-bottom: 4px;
            }}

            .category-header:hover {{
                background: {MC_COLORS['slot_hover']};
            }}

            .category-header img {{
                width: 20px;
                height: 20px;
                image-rendering: pixelated;
            }}

            .category-header .arrow {{
                margin-left: auto;
                font-size: 14px;
                transition: transform 0.2s;
            }}

            .category-header.collapsed .arrow {{
                transform: rotate(-90deg);
            }}

            .category-content {{
                margin-bottom: 8px;
            }}

            .category-content.hidden {{
                display: none;
            }}

            /* Responsive grid */
            @media (max-width: 600px) {{
                .mc-grid {{
                    grid-template-columns: repeat(5, 1fr);
                }}
                .mc-slot img {{
                    width: 32px;
                    height: 32px;
                }}
                .mc-slot {{
                    min-height: 48px;
                }}
            }}
        """),
        Script("""
            // Evaluate math expressions in quantity fields (e.g., 2*64 = 128)
            function evalQty(input, allowFloat) {
                const expr = input.value.trim();
                if (!expr) return;
                // Only allow digits, operators, parentheses, decimal points, and whitespace
                if (!/^[\\d\\s+\\-*/().]+$/.test(expr)) return;
                try {
                    const result = Function('"use strict"; return (' + expr + ')')();
                    if (typeof result === 'number' && isFinite(result) && result >= 0) {
                        input.value = allowFloat ? result : Math.floor(result);
                    }
                } catch (e) {
                    // Invalid expression, leave as-is for form validation to catch
                }
            }
            // Attach to all qty inputs on page load and after HTMX swaps
            function attachQtyHandlers() {
                document.querySelectorAll('input[data-qty]').forEach(input => {
                    if (!input._qtyHandler) {
                        input._qtyHandler = true;
                        const allowFloat = input.dataset.qty === 'float';
                        input.addEventListener('blur', () => evalQty(input, allowFloat));
                    }
                });
            }
            document.addEventListener('DOMContentLoaded', attachQtyHandlers);
            document.addEventListener('htmx:afterSwap', attachQtyHandlers);

            // Collapsible sections
            function toggleCollapse(header, contentId) {
                const content = document.getElementById(contentId);
                header.classList.toggle('collapsed');
                content.classList.toggle('hidden');
                // Save state to localStorage
                const collapsed = header.classList.contains('collapsed');
                localStorage.setItem('collapse_' + contentId, collapsed);
            }

            // Restore collapse states on page load
            document.addEventListener('DOMContentLoaded', function() {
                document.querySelectorAll('[data-collapse-target]').forEach(header => {
                    const contentId = header.dataset.collapseTarget;
                    const saved = localStorage.getItem('collapse_' + contentId);
                    if (saved === 'true') {
                        header.classList.add('collapsed');
                        document.getElementById(contentId).classList.add('hidden');
                    }
                });
            });
        """),
    ],
)

# Add session middleware for admin authentication
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get("ADMIN_SECRET_KEY", "mc-mall-dev-secret-change-in-prod"),
)

# Register admin routes
register_admin_routes(rt, items, orders, matches, price_history, Item, Order, Match, PricePoint)


# ============================================================================
# HELPERS
# ============================================================================

def get_item_icon_url(item_id: str) -> str:
    """Get the icon URL for an item"""
    return f"/assets/items_1.21.8/minecraft_{item_id}.png"


def parse_qty(expr: str) -> int:
    """Safely evaluate a simple math expression for quantity (e.g., 2*64)"""
    import re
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
    """Safely evaluate a simple math expression for rate (e.g., 64/2 = 32.0)"""
    import re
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
    """Get the DJIA category for an item"""
    for cat_name, cat_data in DJIA_CATEGORIES.items():
        if item_id in cat_data["items"]:
            return cat_name
    return None


def get_items_by_category(category: str) -> list:
    """Get all DB items in a category"""
    if category not in DJIA_CATEGORIES:
        return []
    cat_item_ids = DJIA_CATEGORIES[category]["items"]
    # Get items that exist in DB and match category
    result = []
    for item_id in cat_item_ids:
        db_items = list(items(where=f"item_id = '{item_id}'", limit=1))
        if db_items:
            result.append(db_items[0])
    return result


def get_market_rate(item_id: int, days: int = 7) -> float | None:
    """Get median items-per-diamond rate from recent listings"""
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    recent = list(price_history(
        where=f"item_id = {item_id} AND created_at > '{cutoff}'",
        order_by="created_at DESC",
        limit=20
    ))
    if not recent:
        return None
    rates = sorted([p.items_per_diamond for p in recent])
    mid = len(rates) // 2
    return rates[mid] if len(rates) % 2 else (rates[mid-1] + rates[mid]) / 2


def get_price_history_data(item_id: int, days: int = 14) -> list[float]:
    """Get daily average items-per-diamond rates for charting"""
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    recent = list(price_history(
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


def record_price(item_id: int, items_per_diamond: float, quantity: int, source: str = "listing"):
    """Record a price point (items per diamond)"""
    price_history.insert(
        item_id=item_id,
        items_per_diamond=items_per_diamond,
        quantity=quantity,
        source=source,
        created_at=datetime.now().isoformat(),
    )


def format_rate(items_per_diamond: float) -> str:
    """Format items-per-diamond as human readable string"""
    if items_per_diamond >= 64:
        stacks = items_per_diamond / 64
        if stacks == int(stacks):
            return f"{int(stacks)} stk/◆"
        return f"{stacks:.1f} stk/◆"
    elif items_per_diamond == int(items_per_diamond):
        return f"{int(items_per_diamond)}/◆"
    else:
        return f"{items_per_diamond:.1f}/◆"


def find_matches(order: Order) -> list[Order]:
    """Find compatible orders - for items_per_diamond, buyers want MORE items, sellers want FEWER"""
    if order.order_type == "buy":
        # Buyer wants X items per diamond - find sellers offering >= X (better deal for buyer)
        return list(orders(
            where=f"item_id = {order.item_id} AND order_type = 'sell' AND status = 'open' AND items_per_diamond >= {order.items_per_diamond}",
            order_by="items_per_diamond DESC"  # Best deals first (more items per diamond)
        ))
    else:
        # Seller offering X items per diamond - find buyers accepting <= X (paying more per item)
        return list(orders(
            where=f"item_id = {order.item_id} AND order_type = 'buy' AND status = 'open' AND items_per_diamond <= {order.items_per_diamond}",
            order_by="items_per_diamond ASC"  # Best deals first (fewer items per diamond = better for seller)
        ))


# ============================================================================
# COMPONENTS
# ============================================================================

def nav_bar():
    """Minecraft hotbar-style navigation"""
    return Div(cls="mc-nav")(
        A(Img(src=get_item_icon_url("chest")), "Market", href="/"),
        A(Img(src=get_item_icon_url("gold_ingot")), "Sell", href="/sell"),
        A(Img(src=get_item_icon_url("emerald")), "Buy", href="/buy"),
        A(Img(src=get_item_icon_url("hopper")), "Bulk", href="/bulk"),
        A(Img(src=get_item_icon_url("book")), "Orders", href="/orders"),
    )


def inventory_slot(item: Item, show_price: bool = True):
    """Single inventory slot with item icon"""
    market_rate = get_market_rate(item.id) if show_price else None
    category = get_item_category(item.item_id)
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


def category_section(cat_name: str, collapsible: bool = True):
    """Render a category with its items in a grid (collapsible)"""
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
                    *[inventory_slot(item) for item in cat_items]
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
                *[inventory_slot(item) for item in cat_items]
            ),
        )


def supercategory_section(super_name: str):
    """Render a supercategory with its categories (collapsible)"""
    super_data = DJIA_SUPERCATEGORIES[super_name]
    content_id = f"super-{super_name.lower().replace(' ', '-')}"

    # Get all category sections within this supercategory
    cat_sections = []
    for cat_name in super_data["categories"].keys():
        section = category_section(cat_name)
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


def order_row(order: Order):
    """Order displayed as inventory-style row"""
    item = items[order.item_id]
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


def price_chart(item_id: int):
    """Mini bar chart for price history"""
    data = get_price_history_data(item_id)
    if not data:
        return Div("No price history", style="color: #888; padding: 8px;")

    max_price = max(data) if data else 1
    bars = [
        Div(cls="bar", style=f"height: {max(4, (p/max_price)*50)}px;")
        for p in data
    ]
    return Div(*bars, cls="mc-chart")


def item_select_options(djia_only: bool = False, selected_id: int = None):
    """Dropdown options for item selection"""
    if djia_only:
        all_items = items(where="is_djia = 1", order_by="name")
    else:
        all_items = items(order_by="name")

    return [
        Option("-- Select Item --", value="", disabled=True, selected=selected_id is None),
        *[Option(
            f"{i.name} {'[DJIA]' if i.is_djia else ''}",
            value=i.id,
            selected=(i.id == selected_id)
        ) for i in all_items]
    ]


# ============================================================================
# ROUTES
# ============================================================================

@rt("/assets/{path:path}")
async def get(path: str):
    """Serve static assets"""
    return FileResponse(f"assets/{path}")


@rt("/")
def get():
    """Home - Market overview organized by supercategory"""
    recent_orders = list(orders(where="status = 'open'", order_by="created_at DESC", limit=10))

    # Build supercategory sections
    super_sections = [
        supercategory_section(super_name)
        for super_name in DJIA_SUPERCATEGORIES.keys()
    ]
    # Filter out None (empty supercategories)
    super_sections = [s for s in super_sections if s is not None]

    return Title("MC Mall"), Div(cls="mc-container")(
        Div("MC Mall - Trading Post", cls="mc-title"),
        nav_bar(),

        *super_sections,

        Div("Recent Orders", cls="mc-section"),
        *[order_row(o) for o in recent_orders] if recent_orders else [
            Div("No open orders. Be the first to trade!", style="padding: 12px; color: #888;")
        ],
    )


@rt("/item/{item_id}")
def get(item_id: int):
    """Item detail page"""
    item = items[item_id]
    market_rate = get_market_rate(item_id)
    category = get_item_category(item.item_id)

    # For items_per_diamond: buyers want MORE (higher is better), sellers want FEWER (lower is better)
    buy_orders = list(orders(
        where=f"item_id = {item_id} AND order_type = 'buy' AND status = 'open'",
        order_by="items_per_diamond ASC", limit=5  # Best for sellers first (paying more per item)
    ))
    sell_orders = list(orders(
        where=f"item_id = {item_id} AND order_type = 'sell' AND status = 'open'",
        order_by="items_per_diamond DESC", limit=5  # Best for buyers first (more items per diamond)
    ))

    return Title(f"{item.name} - MC Mall"), Div(cls="mc-container")(
        Div(cls="mc-title", style="display: flex; align-items: center; gap: 12px;")(
            Img(src=get_item_icon_url(item.item_id), style="width: 32px; height: 32px; image-rendering: pixelated;"),
            Span(item.name),
            Span(f" [{category}]", style=f"color: {MC_COLORS['green']}; font-size: 16px;") if category else None,
        ),
        nav_bar(),

        Div("Rate History (14 days)", cls="mc-section"),
        price_chart(item_id),
        Div(
            f"Market Rate: {format_rate(market_rate)}" if market_rate else "No price data",
            style=f"padding: 8px; color: {MC_COLORS['gold'] if market_rate else '#888'}; font-size: 24px;"
        ),

        Div("Buy Orders (WTB)", cls="mc-section"),
        *[order_row(o) for o in buy_orders] if buy_orders else [Div("No buy orders", style="padding: 8px; color: #888;")],

        Div("Sell Orders (WTS)", cls="mc-section"),
        *[order_row(o) for o in sell_orders] if sell_orders else [Div("No sell orders", style="padding: 8px; color: #888;")],

        Div(style="padding: 12px; display: flex; gap: 8px;")(
            A("Sell this item", href=f"/sell?item_id={item_id}", cls="mc-btn"),
            A("Buy this item", href=f"/buy?item_id={item_id}", cls="mc-btn"),
        ),
    )


@rt("/sell")
def get(item_id: int = None):
    """Sell form"""
    return Title("Sell - MC Mall"), Div(cls="mc-container")(
        Div(cls="mc-title")(
            Img(src=get_item_icon_url("gold_ingot"), style="width: 24px; height: 24px; image-rendering: pixelated; margin-right: 8px;"),
            "Sell Items",
        ),
        nav_bar(),

        Form(action="/sell", method="post", cls="mc-form")(
            Label("Your Minecraft Username"),
            Input(name="player_name", required=True, placeholder="Steve"),

            Label("Item"),
            Select(name="item_id", id="item_id", required=True)(
                *item_select_options(selected_id=item_id)
            ),

            Label("Quantity (math ok: 2*64 = 2 stacks)"),
            Input(name="quantity", type="text", required=True, placeholder="64 or 2*64", **{"data-qty": "1"}),

            Label("Items per diamond (math ok: 64*2 = 2 stacks/diamond)"),
            Input(name="items_per_diamond", type="text", required=True, placeholder="128 or 64*2", **{"data-qty": "float"}),

            Label("Notes (optional)"),
            Textarea(name="notes", placeholder="Can deliver to spawn, bulk discount available..."),

            Label(style="display: flex; align-items: center; gap: 8px;")(
                Input(type="checkbox", name="is_standing", value="1", style="width: auto;"),
                "Standing order (stays open until cancelled)",
            ),

            Button("Post Sell Order", type="submit", cls="mc-btn primary"),
        ),
    )


@rt("/sell")
def post(player_name: str, item_id: int, quantity: str, items_per_diamond: str,
         notes: str = "", is_standing: str = ""):
    qty = parse_qty(quantity)
    rate = parse_rate(items_per_diamond)
    order = orders.insert(
        item_id=item_id,
        player_name=player_name,
        order_type="sell",
        quantity=qty,
        items_per_diamond=rate,
        notes=notes,
        status="open",
        is_standing=bool(is_standing),
        created_at=datetime.now().isoformat(),
    )
    record_price(item_id, rate, qty, "listing")
    return Redirect(f"/orders/{order.id}")


@rt("/buy")
def get(item_id: int = None):
    """Buy form"""
    return Title("Buy - MC Mall"), Div(cls="mc-container")(
        Div(cls="mc-title")(
            Img(src=get_item_icon_url("emerald"), style="width: 24px; height: 24px; image-rendering: pixelated; margin-right: 8px;"),
            "Buy Items",
        ),
        nav_bar(),

        Form(action="/buy", method="post", cls="mc-form")(
            Label("Your Minecraft Username"),
            Input(name="player_name", required=True, placeholder="Steve"),

            Label("Item"),
            Select(name="item_id", id="item_id", required=True)(
                *item_select_options(selected_id=item_id)
            ),

            Label("Quantity (math ok: 2*64 = 2 stacks)"),
            Input(name="quantity", type="text", required=True, placeholder="64 or 2*64", **{"data-qty": "1"}),

            Label("Min items per diamond (math ok: 64*1 = 1 stack/diamond)"),
            Input(name="items_per_diamond", type="text", required=True, placeholder="64 or 64*1", **{"data-qty": "float"}),

            Label("Notes (optional)"),
            Textarea(name="notes", placeholder="Need ASAP, flexible on price..."),

            Label(style="display: flex; align-items: center; gap: 8px;")(
                Input(type="checkbox", name="is_standing", value="1", style="width: auto;"),
                "Standing order (stays open until I have enough)",
            ),

            Button("Post Buy Order", type="submit", cls="mc-btn primary"),
        ),
    )


@rt("/buy")
def post(player_name: str, item_id: int, quantity: str, items_per_diamond: str,
         notes: str = "", is_standing: str = ""):
    qty = parse_qty(quantity)
    rate = parse_rate(items_per_diamond)
    order = orders.insert(
        item_id=item_id,
        player_name=player_name,
        order_type="buy",
        quantity=qty,
        items_per_diamond=rate,
        notes=notes,
        status="open",
        is_standing=bool(is_standing),
        created_at=datetime.now().isoformat(),
    )
    record_price(item_id, rate, qty, "listing")
    return Redirect(f"/orders/{order.id}")


@rt("/orders/{order_id}")
def get(order_id: int):
    """Order detail page"""
    order = orders[order_id]
    item = items[order.item_id]
    matching = find_matches(order) if order.status == "open" else []

    return Title(f"Order #{order_id} - MC Mall"), Div(cls="mc-container")(
        Div(f"Order #{order_id}", cls="mc-title"),
        nav_bar(),

        order_row(order),

        # Order details
        Div(cls="mc-form", style="margin: 12px 0;")(
            Div(f"Status: {order.status}", style="padding: 4px 8px;"),
            Div(f"Notes: {order.notes or '(none)'}", style="padding: 4px 8px; color: #666;"),
            Div(f"Standing order: {'Yes' if order.is_standing else 'No'}", style="padding: 4px 8px;"),
            Div(f"Created: {order.created_at[:16].replace('T', ' ')}", style="padding: 4px 8px; color: #888;"),
        ),

        # Edit/Delete buttons (only for open orders)
        Div(style="padding: 12px; display: flex; gap: 8px;")(
            A("Edit Order", href=f"/orders/{order_id}/edit", cls="mc-btn primary"),
            A("Cancel Order", href=f"/orders/{order_id}/delete", cls="mc-btn",
              style="background: #c66; color: white;"),
        ) if order.status == "open" else None,

        Div("Potential Matches", cls="mc-section") if matching else None,
        *[
            Div(style="margin-bottom: 8px;")(
                order_row(m),
                A(f"Accept this {'seller' if order.order_type == 'buy' else 'buyer'}",
                  href=f"/match/{order_id}/{m.id}", cls="mc-btn primary", style="margin-left: 60px;"),
            )
            for m in matching
        ] if matching else [
            Div("No matching orders yet. Check back later!", style="padding: 12px; color: #888;")
        ] if order.status == "open" else [],

        Div(style="padding: 12px;")(
            A("← Back to Market", href="/", cls="mc-btn"),
        ),
    )


@rt("/orders/{order_id}/edit")
def get(order_id: int):
    """Edit order form"""
    order = orders[order_id]
    item = items[order.item_id]

    if order.status != "open":
        return Redirect(f"/orders/{order_id}")

    return Title(f"Edit Order #{order_id} - MC Mall"), Div(cls="mc-container")(
        Div(cls="mc-title", style="display: flex; align-items: center; gap: 12px;")(
            Img(src=get_item_icon_url(item.item_id), style="width: 24px; height: 24px; image-rendering: pixelated;"),
            f"Edit Order #{order_id}",
        ),
        nav_bar(),

        Form(action=f"/orders/{order_id}/edit", method="post", cls="mc-form")(
            Label("Item"),
            Div(style="padding: 8px; margin-bottom: 12px; display: flex; align-items: center; gap: 8px; background: #c6c6c6;")(
                Img(src=get_item_icon_url(item.item_id), style="width: 32px; height: 32px; image-rendering: pixelated;"),
                Span(item.name),
                Span(f" ({order.order_type.upper()})", style="color: #888;"),
            ),

            Label("Your Minecraft Username"),
            Input(name="player_name", value=order.player_name, required=True),

            Label("Quantity (math ok: 2*64 = 2 stacks)"),
            Input(name="quantity", type="text", value=str(order.quantity), required=True, **{"data-qty": "1"}),

            Label("Items per diamond (math ok: 64*2 = 2 stacks/diamond)"),
            Input(name="items_per_diamond", type="text",
                  value=str(int(order.items_per_diamond) if order.items_per_diamond == int(order.items_per_diamond) else order.items_per_diamond),
                  required=True, **{"data-qty": "float"}),

            Label("Notes (optional)"),
            Textarea(name="notes")(order.notes or ""),

            Label(style="display: flex; align-items: center; gap: 8px;")(
                Input(type="checkbox", name="is_standing", value="1",
                      checked=order.is_standing, style="width: auto;"),
                "Standing order (stays open until cancelled)",
            ),

            Div(style="margin-top: 16px; display: flex; gap: 8px;")(
                Button("Save Changes", type="submit", cls="mc-btn primary"),
                A("Cancel", href=f"/orders/{order_id}", cls="mc-btn"),
            ),
        ),
    )


@rt("/orders/{order_id}/edit")
def post(order_id: int, player_name: str, quantity: str, items_per_diamond: str,
         notes: str = "", is_standing: str = ""):
    """Update an order"""
    order = orders[order_id]

    if order.status != "open":
        return Redirect(f"/orders/{order_id}")

    qty = parse_qty(quantity)
    rate = parse_rate(items_per_diamond)
    orders.update(
        id=order_id,
        player_name=player_name,
        quantity=qty,
        items_per_diamond=rate,
        notes=notes,
        is_standing=bool(is_standing),
    )
    return Redirect(f"/orders/{order_id}")


@rt("/orders/{order_id}/delete")
def get(order_id: int):
    """Delete confirmation page"""
    order = orders[order_id]
    item = items[order.item_id]

    if order.status != "open":
        return Redirect(f"/orders/{order_id}")

    return Title(f"Cancel Order #{order_id} - MC Mall"), Div(cls="mc-container")(
        Div("Cancel Order?", cls="mc-title", style="background: #662222; color: #ff8888;"),
        nav_bar(),

        order_row(order),

        Div(cls="mc-form", style="margin: 12px 0; text-align: center;")(
            Div("Are you sure you want to cancel this order?", style="padding: 12px; font-size: 20px;"),
            Div("This action cannot be undone.", style="padding: 8px; color: #888;"),
        ),

        Div(style="padding: 12px; display: flex; gap: 8px; justify-content: center;")(
            A("Yes, Cancel Order", href=f"/orders/{order_id}/delete/confirm", cls="mc-btn",
              style="background: #c66; color: white;"),
            A("No, Keep Order", href=f"/orders/{order_id}", cls="mc-btn primary"),
        ),
    )


@rt("/orders/{order_id}/delete/confirm")
def get(order_id: int):
    """Actually delete the order"""
    order = orders[order_id]

    if order.status == "open":
        orders.update(id=order_id, status="cancelled")

    return Redirect("/orders")


@rt("/match/{order1_id}/{order2_id}")
def get(order1_id: int, order2_id: int):
    o1 = orders[order1_id]
    o2 = orders[order2_id]

    buy_order = o1 if o1.order_type == "buy" else o2
    sell_order = o2 if o1.order_type == "buy" else o1

    match_rate = sell_order.items_per_diamond  # Use seller's rate
    match_qty = min(buy_order.quantity, sell_order.quantity)

    match_id = matches.insert(
        buy_order_id=buy_order.id,
        sell_order_id=sell_order.id,
        quantity=match_qty,
        items_per_diamond=match_rate,
        status="pending",
        created_at=datetime.now().isoformat(),
    )

    orders.update(id=buy_order.id, status="matched")
    orders.update(id=sell_order.id, status="matched")
    record_price(buy_order.item_id, match_rate, match_qty, "trade")

    return Redirect(f"/match/{match_id}/confirm")


@rt("/match/{match_id}/confirm")
def get(match_id: int):
    match = matches[match_id]
    buy_order = orders[match.buy_order_id]
    sell_order = orders[match.sell_order_id]
    item = items[buy_order.item_id]
    diamonds_total = match.quantity / match.items_per_diamond if match.items_per_diamond else 0

    return Title("Match Confirmed - MC Mall"), Div(cls="mc-container")(
        Div("Match Confirmed!", cls="mc-title", style=f"background: #225522; color: {MC_COLORS['green']};"),
        nav_bar(),

        Div(style="padding: 16px; text-align: center;")(
            Img(src=get_item_icon_url(item.item_id), style="width: 64px; height: 64px; image-rendering: pixelated;"),
            Div(f"{match.quantity:,}x {item.name}", style="font-size: 28px; margin: 12px 0;"),
            Div(f"{format_rate(match.items_per_diamond)} = ◆ {diamonds_total:,.1f} total",
                style=f"color: {MC_COLORS['gold']}; font-size: 24px;"),
        ),

        Div(cls="mc-form", style="margin: 12px 0;")(
            Div(f"Seller: {sell_order.player_name}", style="padding: 8px;"),
            Div(f"Buyer: {buy_order.player_name}", style="padding: 8px;"),
            Div("Meet in-game to complete the trade!", style="padding: 8px; color: #888;"),
        ),

        Div(style="padding: 12px; display: flex; gap: 8px; justify-content: center;")(
            A("Mark as Completed", href=f"/match/{match_id}/complete", cls="mc-btn primary"),
            A("Cancel Match", href=f"/match/{match_id}/cancel", cls="mc-btn"),
        ),
    )


@rt("/match/{match_id}/complete")
def get(match_id: int):
    match = matches[match_id]
    matches.update(id=match_id, status="completed")
    orders.update(id=match.buy_order_id, status="fulfilled")
    orders.update(id=match.sell_order_id, status="fulfilled")
    return Redirect("/")


@rt("/match/{match_id}/cancel")
def get(match_id: int):
    match = matches[match_id]
    matches.update(id=match_id, status="cancelled")
    orders.update(id=match.buy_order_id, status="open")
    orders.update(id=match.sell_order_id, status="open")
    return Redirect("/")


@rt("/orders")
def get():
    all_orders = list(orders(order_by="created_at DESC", limit=50))

    return Title("Orders - MC Mall"), Div(cls="mc-container")(
        Div("All Orders", cls="mc-title"),
        nav_bar(),
        *[order_row(o) for o in all_orders] if all_orders else [
            Div("No orders yet.", style="padding: 12px; color: #888;")
        ],
    )


# ============================================================================
# BULK LISTING (For Farm Operators)
# ============================================================================

def bulk_item_row(item: Item, idx: int):
    """A single item row for bulk listing form"""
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


@rt("/bulk")
def get(category: str = None):
    """Bulk sell form for farm operators"""
    # Category selector - grouped by supercategory
    category_options = [Option("-- Select Category --", value="", disabled=True, selected=category is None)]
    for super_name, super_data in DJIA_SUPERCATEGORIES.items():
        # Add optgroup for each supercategory
        cat_opts = [
            Option(cat_name, value=cat_name, selected=(cat_name == category))
            for cat_name in super_data["categories"].keys()
        ]
        category_options.append(Optgroup(*cat_opts, label=super_name))

    # Get items for selected category
    category_items = []
    if category and category in DJIA_CATEGORIES:
        category_items = get_items_by_category(category)

    return Title("Bulk Sell - MC Mall"), Div(cls="mc-container")(
        Div(cls="mc-title", style="display: flex; align-items: center; gap: 12px;")(
            Img(src=get_item_icon_url("hopper"), style="width: 24px; height: 24px; image-rendering: pixelated;"),
            "Bulk Sell - Farm Operators",
        ),
        nav_bar(),

        # Instructions
        Div(cls="mc-form", style="margin-bottom: 12px;")(
            Div("List multiple items at once from your farms. Select a category, check the items you want to sell, enter quantities and rates.", style="color: #666; margin-bottom: 8px;"),
            Div("Suggested rates are 5% more items per diamond (bulk discount for buyers).", style="color: #888; font-size: 14px;"),
        ),

        # Category selector
        Form(action="/bulk", method="get", style="margin-bottom: 12px;")(
            Div(cls="mc-form", style="display: flex; gap: 8px; align-items: center;")(
                Label("Category:", style="margin-bottom: 0;"),
                Select(name="category", onchange="this.form.submit()", style="flex: 1; margin-bottom: 0;")(
                    *category_options
                ),
            ),
        ),

        # Bulk entry form (if category selected)
        Form(action="/bulk", method="post", cls="mc-form")(
            Input(type="hidden", name="category", value=category or ""),

            Label("Your Minecraft Username"),
            Input(name="player_name", required=True, placeholder="Steve", style="max-width: 300px;"),

            # Header row
            Div(style="display: flex; gap: 8px; align-items: center; padding: 8px; margin-top: 12px; font-weight: bold; color: #555;")(
                Div("", style="width: 20px;"),  # checkbox space
                Div("", style="width: 32px;"),  # icon space
                Div("Item", style="flex: 1; min-width: 150px;"),
                Div("Rate", style="width: 80px; text-align: right;"),
                Div("Quantity", style="width: 80px;"),
                Div("per ◆", style="width: 80px;"),
            ),

            # Item rows
            *[bulk_item_row(item, idx) for idx, item in enumerate(category_items)] if category_items else [
                Div("Select a category above to see items.", style="padding: 20px; color: #888; text-align: center;")
            ],

            # Standing order option
            Div(style="margin-top: 12px;")(
                Label(style="display: flex; align-items: center; gap: 8px; margin-bottom: 0;")(
                    Input(type="checkbox", name="is_standing", value="1", style="width: auto; margin-bottom: 0;"),
                    "Standing orders (stay open until cancelled - good for ongoing farm output)",
                ),
            ),

            # Submit
            Div(style="margin-top: 16px; display: flex; gap: 8px;")(
                Button("Post All Checked Items", type="submit", cls="mc-btn primary") if category_items else None,
                A("← Back to Market", href="/", cls="mc-btn"),
            ),
        ) if category else None,
    )


@rt("/bulk")
async def post(request):
    """Process bulk sell form"""
    form = await request.form()
    player_name = form.get("player_name", "")
    category = form.get("category", "")
    is_standing = form.get("is_standing", "")

    created_orders = []

    # Parse all the item entries
    idx = 0
    while f"item_id_{idx}" in form:
        include = form.get(f"include_{idx}")
        item_id = form.get(f"item_id_{idx}")
        qty = form.get(f"qty_{idx}")
        rate = form.get(f"rate_{idx}")  # items per diamond

        if include and item_id and qty and rate:
            try:
                item_id = int(item_id)
                qty = parse_qty(qty)
                rate = parse_rate(rate)

                if qty > 0 and rate > 0:
                    order = orders.insert(
                        item_id=item_id,
                        player_name=player_name,
                        order_type="sell",
                        quantity=qty,
                        items_per_diamond=rate,
                        notes=f"Bulk listing from {category}",
                        status="open",
                        is_standing=bool(is_standing),
                        created_at=datetime.now().isoformat(),
                    )
                    record_price(item_id, rate, qty, "listing")
                    created_orders.append(order.id)
            except (ValueError, TypeError):
                pass

        idx += 1

    # Redirect to confirmation page
    if created_orders:
        return Redirect(f"/bulk/success?count={len(created_orders)}&category={category}")
    else:
        return Redirect(f"/bulk?category={category}")


@rt("/bulk/success")
def get(count: int, category: str = ""):
    """Bulk listing success page"""
    return Title("Bulk Success - MC Mall"), Div(cls="mc-container")(
        Div(cls="mc-title", style=f"background: #225522; color: {MC_COLORS['green']};")(
            "Bulk Listing Successful!",
        ),
        nav_bar(),

        Div(style="padding: 24px; text-align: center;")(
            Img(src=get_item_icon_url("hopper"), style="width: 64px; height: 64px; image-rendering: pixelated;"),
            Div(f"Created {count} sell order{'s' if count != 1 else ''}", style="font-size: 28px; margin: 16px 0;"),
            Div("Your items are now listed on the market!", style="color: #888;"),
        ),

        Div(style="padding: 12px; display: flex; gap: 8px; justify-content: center;")(
            A("List More Items", href=f"/bulk?category={category}", cls="mc-btn primary"),
            A("View All Orders", href="/orders", cls="mc-btn"),
            A("Back to Market", href="/", cls="mc-btn"),
        ),
    )


# ============================================================================
# DATA IMPORT
# ============================================================================

def import_items_from_csv():
    csv_path = Path("data/MC_ Ultimate List - Items.csv")
    if not csv_path.exists():
        print(f"CSV not found at {csv_path}")
        return

    if items.count > 0:
        print(f"Items already imported ({items.count} items)")
        return

    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))

    data_rows = rows[4:]
    imported = 0

    for row in data_rows:
        if len(row) < 11:
            continue

        item_id = row[2].strip()
        name = row[1].strip()
        max_stack_raw = row[8].strip()
        farmable_raw = row[10].strip().lower()

        if not item_id or not name or item_id == "air":
            continue
        if '[' in item_id:
            continue

        try:
            max_stack = int(max_stack_raw)
        except ValueError:
            max_stack = 64

        is_djia = item_id in DJIA_ITEMS
        is_farmable = farmable_raw == "yes"

        try:
            items.insert(
                item_id=item_id,
                name=name,
                max_stack=max_stack,
                is_djia=is_djia,
                is_farmable=is_farmable,
            )
            imported += 1
        except Exception:
            pass

    print(f"Imported {imported} items ({sum(1 for _ in items(where='is_djia = 1'))} DJIA)")


def main():
    # Import items from CSV (FastLite)
    import_items_from_csv()

    print("Starting MC Mall on http://localhost:5001")
    serve(port=5001)


if __name__ == "__main__":
    main()
