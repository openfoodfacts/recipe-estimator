from .nutrients import ensure_float, ingredients_taxonomy

# Maximum quantities (in g per 100 g of finished product) for ingredients
# that are always used in small amounts.
FERMENT_QUANTITY_MAX = 1
ADDITIVE_QUANTITY_MAX = 0.5

# Additive classes in the ingredients taxonomy (used when no E-number is specified).
ADDITIVE_CLASSES = {
    "en:antioxidant",
    "en:carrier",
    "en:coagulant",
    "en:colour",
    "en:emulsifier",
    "en:flavour-enhancer",
    "en:humectant",
    "en:preservative",
    "en:propellent-gas",
    "en:sequestrant",
    "en:stabiliser",
    "en:sweetener",
    "en:thickener",
}

# Polyols and other bulk additives can be used in large quantities (e.g. > 0.5 g / 100 g).
UNLIMITED_ADDITIVE_IDS = {
    "en:e420",  # sorbitol
    "en:e421",  # mannitol
    "en:e953",  # isomalt
    "en:e964",  # polyglycitol syrup
    "en:e965",  # maltitol
    "en:e966",  # lactitol
    "en:e967",  # xylitol
    "en:e968",  # erythritol
}

CATEGORY_QUANTITY_MAX = {
    "en:ferment": FERMENT_QUANTITY_MAX,
    **{additive_class: ADDITIVE_QUANTITY_MAX for additive_class in ADDITIVE_CLASSES},
}


def _is_unlimited_additive(ingredient_id, visited=None):
    if ingredient_id in UNLIMITED_ADDITIVE_IDS:
        return True
    if visited is None:
        visited = set()
    if ingredient_id in visited:
        return False
    visited.add(ingredient_id)
    entry = ingredients_taxonomy.get(ingredient_id)
    if not entry:
        return False
    return any(_is_unlimited_additive(parent_id, visited) for parent_id in entry.get("parents", []))


def get_quantity_max(ingredient_id, visited=None):
    """Return the maximum quantity (in g per 100 g of product) for an ingredient, or None if unlimited.

    Checks, in order:
    1. Polyols / bulk additives that have no quantity cap (`None`).
    2. Category limits (ferments, additive classes) on the ingredient or its ancestors.
    3. Explicit `percent_max.en` in the ingredients taxonomy (or ancestors).
    4. Food additives identified by an `e_number` or `additives_classes` in the taxonomy.
    """
    if not ingredient_id:
        return None

    if visited is None:
        if _is_unlimited_additive(ingredient_id):
            return None
        visited = set()
    if ingredient_id in visited:
        return None
    visited.add(ingredient_id)

    if ingredient_id in CATEGORY_QUANTITY_MAX:
        return CATEGORY_QUANTITY_MAX[ingredient_id]

    entry = ingredients_taxonomy.get(ingredient_id)
    if not entry:
        return None

    percent_max = entry.get("percent_max", {}).get("en")
    if percent_max is not None:
        return ensure_float(percent_max)

    for parent_id in entry.get("parents", []):
        parent_max = get_quantity_max(parent_id, visited)
        if parent_max is not None:
            return parent_max

    if "e_number" in entry or "additives_classes" in entry:
        return ADDITIVE_QUANTITY_MAX

    return None
