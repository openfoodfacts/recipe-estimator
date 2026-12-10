"""Expected quantity of ingredients used for 100 g of finished product, for categories of products that lose water
during their manufacture.

Without it, the cvxpy estimator has almost no water loss for most products: the pass 1 power-law prior sums to 100 g,
and pass 2 stays close to pass 1 or is not used (e.g. when the main ingredient has no nutrient data). The nutrition facts
and the percents on the label do not determine the water loss well either.

Dry-cured meats (dry sausages, salami, chorizo, dry-cured hams...) lose 30-40% of their weight when dried. Their labels
often state the quantity of meat used for 100 g of product (EU regulation 1169/2011 Annex VIII point 4(a)): in Open Food
Facts, the median is 153 g of meat for 100 g of dry sausage (171 products), 144 g for cured hams, 152 g for dried hams.

get_category_yield(product) returns the first entry of CATEGORY_YIELDS that matches the categories of the product:
- quantity: expected total quantity of ingredients (g) for 100 g of product
- min, max: bounds of the total quantity of ingredients, applied if feasible with the other constraints

See recipe_estimator_cvxpy.estimate_recipe() for how it is used, and the evaluation in docs/category-yields-evaluation-20261208.md
"""

CATEGORY_YIELDS = [
    {
        "name": "dry-cured meats",
        "categories": [
            "en:dry-sausages",
            "en:cured-sausages",
            "en:salami",
            "en:chorizo",
            "en:dried-meats",
            "en:dried-hams",
            "en:cured-hams",
        ],
        "quantity": 150,
        "min": 120,
        "max": 250,
    },
]


def get_category_yield(product):
    """Return the expected yield of the product (an entry of CATEGORY_YIELDS), or None"""
    categories = set(product.get("categories_tags") or [])
    for category_yield in CATEGORY_YIELDS:
        if categories.intersection(category_yield["categories"]):
            return category_yield
    return None


def add_water_loss_to_initial_estimates(initial_estimates, water_proportions, total_quantity):
    """Return the initial estimates (that sum to 100 g) increased so that they sum to total_quantity.

    As only water is lost, the extra quantity is distributed to the ingredients in proportion to the water they contain
    (initial estimate x water proportion). If no ingredient contains water, the initial estimates are returned unchanged."""
    water = sum(estimate * water_proportion for estimate, water_proportion in zip(initial_estimates, water_proportions))
    extra = total_quantity - sum(initial_estimates)
    if water <= 0 or extra <= 0:
        return list(initial_estimates)
    return [
        estimate + extra * estimate * water_proportion / water
        for estimate, water_proportion in zip(initial_estimates, water_proportions)
    ]
