"""
MC Mall Configuration
=====================
Static configuration data extracted from main.py:
- DJIA supercategories, categories, and items
- Item tags (emerald, excess)
- UI color constants
"""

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
DJIA_CATEGORIES: dict[str, dict] = {}
DJIA_ITEMS: list[str] = []
for super_data in DJIA_SUPERCATEGORIES.values():
    for cat_name, cat_data in super_data["categories"].items():
        DJIA_CATEGORIES[cat_name] = cat_data
        DJIA_ITEMS.extend(cat_data["items"])


# ============================================================================
# ITEM TAGS - Mini-icons overlay system for items
# Tags display as small icons in the bottom-right corner of item slots
# ============================================================================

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
    'wheat': ['emerald'],           # 20 wheat -> 1 emerald
    'carrot': ['emerald'],          # 22 carrots -> 1 emerald
    'potato': ['emerald'],          # 26 potatoes -> 1 emerald
    'beetroot': ['emerald'],        # 15 beetroot -> 1 emerald
    'pumpkin': ['emerald'],         # 6 pumpkins -> 1 emerald
    'melon_slice': ['emerald'],     # 4 melons -> 1 emerald (via melon block trade)
    # Librarian/cartographer
    'paper': ['emerald'],           # 24 paper -> 1 emerald
    'sugar_cane': ['emerald'],      # Makes paper (3 cane = 3 paper)
    'glass': ['emerald'],           # 11 glass panes -> 1 emerald (6 glass = 16 panes)
    # Cleric
    'rotten_flesh': ['emerald'],    # 32 rotten flesh -> 1 emerald
    'quartz': ['emerald'],          # 12 nether quartz -> 1 emerald
    # Fletcher
    'stick': ['emerald'],           # 32 sticks -> 1 emerald
    'string': ['emerald'],          # 24 string -> 1 emerald
    # Shepherd
    'white_wool': ['emerald'],      # 18 wool -> 1 emerald
    # Stone mason
    'clay_ball': ['emerald'],       # 10 clay -> 1 emerald
    'stone': ['emerald'],           # 20 stone -> 1 emerald
    'dripstone_block': ['emerald'], # 10 dripstone -> 1 emerald
    # Leatherworker
    'leather': ['emerald'],         # 6 leather -> 1 emerald
    # Fisherman
    'coal': ['emerald'],            # 10 coal -> 1 emerald (journeyman)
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


def get_item_tags(item_id: str) -> list[str]:
    """Get list of tag names for an item"""
    return ITEM_TAGS.get(item_id, [])


# ============================================================================
# UI COLOR CONSTANTS - Minecraft inventory colors
# ============================================================================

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
