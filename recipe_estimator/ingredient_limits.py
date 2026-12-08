"""Maximum quantities of ingredients that are always used in small amounts (additives, ferments, enzymes...).

get_quantity_max(ingredient_id) returns the maximum quantity of the ingredient in grams for 100 g of product,
or None if the ingredient can be used in any quantity.

The maximum comes from, in this order:
1. the percent_max:en property of the ingredient or of its parents in the ingredients taxonomy
   (the same property that Product Opener uses in set_percent_max_from_taxonomy, e.g. 5 for en:flavouring)
2. INGREDIENT_QUANTITY_MAX, for the ingredient or its parents (e.g. ferments, enzymes, additive classes like en:preservative)
3. for food additives (en:e<number>), E_NUMBER_QUANTITY_MAX, based on the E-number

The maximums are not applied to the first ingredient (e.g. a sweetener or a ferment sold as such), and are
dropped if they make the other constraints infeasible: see recipe_estimator_cvxpy.add_quantity_max_constraints()
"""

import re

from .nutrients import ingredients_taxonomy

# Maximum quantity (g for 100 g of product) for ingredients and their children in the ingredients taxonomy.
# None means no maximum: it stops the inheritance from the parents.
INGREDIENT_QUANTITY_MAX = {
    # Ferments and cultures: inoculation doses are well under 1%.
    # en:ferment is higher: it is also "fermento" (yeast or raising agent in Spanish and Portuguese), and "ferments 2%" in crème fraîche
    "en:ferment": 3,
    "en:microbial-culture": 1,
    # Kombucha culture is the fermented tea used as starter: median 10% on kombucha labels
    "en:kombucha-culture": 20,
    # Sourdough is a child of en:lactic-ferments, but it can be 10-30% of a bread
    "en:sourdough-starter": None,
    # Enzymes (rennet, lactase...)
    "en:enzyme": 0.5,
    # Baker's yeast is 1-3% of bread, but dried yeast is 8% of yeast-based spreads and 8-16% of dough mixes.
    # en:yeast is the parent of yeast extract, nutritional yeast etc. that can be used in larger quantities
    # (e.g. stock cubes), so they stop the inheritance
    "en:yeast": 20,
    "en:yeast-extract": None,
    "en:nutritional-yeast": None,
    "en:brewer-s-yeast": None,
    "en:deactivated-yeast": None,
    "en:yeast-powder": None,
    "en:torula-yeast": None,
    "en:vitamin-d-yeast": None,
    "en:red-yeast-rice": None,
    "en:natural-yeast": None,
    # Additive classes, when the label does not give the E-number (e.g. "preservative")
    "en:colour": 1,
    "en:concentrated-plant-colour": 2,
    "fr:denree-alimentaire-colorante": 2,
    "en:preservative": 0.5,
    "en:antioxidant": 3,
    "en:emulsifier": 3,
    # Thickeners and gelling agents are 17-30% of gelling sugars and thickening powders (pectin, locust bean gum)
    "en:thickener": 30,
    "en:stabiliser": 10,
    "en:gelling-agent": 30,
    "en:acidity-regulator": 3,
    "en:sequestrant": 3,
    # Acids: 20-25% in lime juice cordials, baking powders (tartrates), salt and vinegar seasonings (diacetate)
    "en:acid": 30,
    "en:anti-caking-agent": 2,
    "en:glazing-agent": 1,
    "en:firming-agent": 1,
    # Ingredients that the taxonomy parses as food additives:
    # "caramel" (caramel pieces, caramel sauce: median 6% on labels) is en:e150, "amaranth" (the grain) is en:e123
    "en:e150": None,
    "en:e123": None,
    # Vitamins and minerals added to fortify foods (e.g. iron, thiamin and niacin in UK flour) are used in mg per 100 g.
    # Calcium can be 0.1-0.5% in calcium enriched plant-based drinks, and minerals can be the main ingredient of food supplements
    # (the maximum is not applied to the first ingredient).
    "en:vitamins": 0.1,
    "en:niacin": 0.1,
    "en:riboflavin": 0.1,
    "en:folic-acid": 0.1,
    "en:minerals": 2,
    # No maximum for en:sweetener (often polyols), en:humectant (glycerol), en:raising-agent (baking powder),
    # en:flavour-enhancer (monosodium glutamate in seasonings), en:carrier
}

# Default maximum for food additives that are not in E_NUMBER_QUANTITY_MAX
DEFAULT_E_NUMBER_QUANTITY_MAX = 2

# Maximum quantity (g for 100 g of product) for ranges of E-numbers: (first number, last number, maximum).
# The first matching range is used, so exceptions are listed before the ranges that contain them.
# The letters after the number are ignored (e.g. en:e150d is E150, en:e960a is E960).
E_NUMBER_QUANTITY_MAX = [
    # Colours
    (150, 150, 2),  # caramel colours E150a-d (en:e150 itself is in INGREDIENT_QUANTITY_MAX)
    (164, 164, None),  # saffron: 3-4% in rice mixes
    (160, 160, 5),  # carotenes, paprika extract (oleoresin in seasonings)
    (170, 170, None),  # calcium carbonate: filler, fortification
    (100, 199, 1),
    # Preservatives and acids
    (260, 263, 30),  # acetic acid and acetates: sodium diacetate is 19% of salt and vinegar seasonings
    (270, 270, 30),  # lactic acid
    (290, 290, 1),  # carbon dioxide: 4-9 g/L in carbonated drinks
    (296, 297, 30),  # malic and fumaric acids: sour sweets
    (200, 299, 0.5),
    # Antioxidants, acids and their salts
    (300, 321, 3),  # ascorbic acid is 2-3% of some herbal tea blends
    (322, 322, 5),  # lecithins: 3% in oil sprays
    (325, 327, 5),  # lactates: up to 3% in meat products
    (330, 330, 30),  # citric acid: 25% in lime juice cordials, sour sweets, drink powders
    (334, 337, 30),  # tartrates: 25% of baking powders
    (331, 399, 3),
    # Thickeners, gelling agents, emulsifiers, stabilisers
    (414, 414, None),  # gum arabic: pastilles, coatings
    (420, 422, None),  # sorbitol, mannitol, glycerol
    (425, 425, 10),  # konjac: 3-4% in konjac noodles and pearls
    (428, 428, None),  # gelatine: 6-13% in jelly dessert mixes
    (460, 460, None),  # cellulose
    (481, 495, 1),  # lactylates, sorbitan esters
    (400, 499, 3),
    # Acidity regulators, anti-caking agents
    (500, 504, None),  # carbonates: raising agents
    (509, 509, 1),  # calcium chloride
    (510, 510, 10),  # ammonium chloride: 4-8% in salty liquorice
    (551, 559, 2),  # silicates
    (585, 585, 0.5),  # ferrous lactate
    (500, 599, 3),
    # Flavour enhancers
    (620, 625, None),  # glutamates: seasonings
    (640, 641, None),  # glycine, leucine: amino acids in sports nutrition
    (600, 699, 0.5),
    # Glazing agents, gases, sweeteners
    (938, 949, 0.5),  # gases
    (953, 953, None),  # isomalt
    (965, 968, None),  # maltitol, lactitol, xylitol, erythritol
    (950, 969, 10),  # intense sweeteners: 2-6% in tabletop and liquid sweeteners (with a carrier listed first)
    (900, 999, 1),
    # Enzymes, polydextrose, modified starches, carriers
    (1100, 1199, 0.5),
    (1200, 1200, None),  # polydextrose: fibre
    (1510, 1510, None),  # ethanol: vanilla extracts, liqueurs
    (1400, 1499, None),  # modified starches
    (1500, 1599, 2),
]

E_NUMBER_REGEX = re.compile(r"^en:e(\d+)")


def get_inherited_taxonomy_property(ingredient_id, property_name):
    """Return the value of a property for the ingredient, or for its nearest parent that has it
    (breadth-first, like Product Opener's get_inherited_property)"""
    queue = [ingredient_id]
    seen = set()
    while queue:
        current_id = queue.pop(0)
        if current_id in seen:
            continue
        seen.add(current_id)
        entry = ingredients_taxonomy.get(current_id)
        if entry is None:
            continue
        value = entry.get(property_name, {}).get("en")
        if value is not None:
            return value
        queue.extend(entry.get("parents", []))
    return None


def get_inherited_value(ingredient_id, values):
    """Return (found, value) for the ingredient or its nearest parent in the values dict"""
    queue = [ingredient_id]
    seen = set()
    while queue:
        current_id = queue.pop(0)
        if current_id in seen:
            continue
        seen.add(current_id)
        if current_id in values:
            return True, values[current_id]
        queue.extend(ingredients_taxonomy.get(current_id, {}).get("parents", []))
    return False, None


def get_e_number_quantity_max(ingredient_id):
    """Return (is_e_number, maximum) for a food additive id like en:e330"""
    match = E_NUMBER_REGEX.match(ingredient_id)
    if not match:
        return False, None
    number = int(match.group(1))
    for first, last, quantity_max in E_NUMBER_QUANTITY_MAX:
        if first <= number <= last:
            return True, quantity_max
    return True, DEFAULT_E_NUMBER_QUANTITY_MAX


def get_quantity_max(ingredient_id):
    """Return the maximum quantity of the ingredient in grams for 100 g of product, or None if there is no maximum"""
    if not ingredient_id:
        return None

    taxonomy_percent_max = get_inherited_taxonomy_property(ingredient_id, "percent_max")
    if taxonomy_percent_max is not None:
        try:
            return float(taxonomy_percent_max)
        except ValueError:
            pass

    found, quantity_max = get_inherited_value(ingredient_id, INGREDIENT_QUANTITY_MAX)
    if found:
        return quantity_max

    _, quantity_max = get_e_number_quantity_max(ingredient_id)
    return quantity_max
