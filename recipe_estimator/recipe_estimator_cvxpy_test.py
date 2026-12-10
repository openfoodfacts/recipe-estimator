import pytest


from recipe_estimator.recipe_estimator_cvxpy import estimate_recipe


def test_estimate_recipe_simple_recipe():
    # 15A + 3B = 10
    # A + B = 1
    # 15A + 3(1 - A) = 10
    # A = 7 / 12 = 58.3%

    product = {
        'code': 'test', 
        'ingredients': [
            {
                'id':'A',
                'nutrients': {
                    'fiber': {'percent_nom': 15, 'percent_min': 15, 'percent_max': 15},
                }
            },
            {
                'id':'B',
                'nutrients': {
                    'fiber': {'percent_nom': 3, 'percent_min': 3, 'percent_max': 3},
                }
            }
        ],
        'nutriments': {
            'fiber_100g': 10,
        }}

    # Without the pass 1 prior term, the nutrients determine the recipe
    estimate_recipe(product, prior_weighting=0)

    metrics = product.get('recipe_estimator')
    assert metrics is not None

    # Status is valid
    #assert metrics['status'] == 0

    assert abs(58.3 - product['ingredients'][0]['percent_estimate']) < 2
    assert abs(41.7 - product['ingredients'][1]['percent_estimate']) < 2


def test_estimate_recipe_subingredient_limits():
    product = {
        'code': 'subingredients',
        'ingredients': [
            {
                'id':'en:dummy-ingredients',
                'ingredients': [
                    {
                        'id':'en:one',
                        'nutrients': {
                            'proteins': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
                        }
                    },
                    {
                        'id':'en:two',
                        'nutrients': {
                            'proteins': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
                        }
                    }
                ]
            },
            {
                'id':'en:proteins',
                'nutrients': {
                    'proteins': {'percent_nom': 1, 'percent_min': 100, 'percent_max': 100},
                }
            },
        ],
        'nutriments': {
            'proteins_100g': 1
        }}

    # For the above there is no way to reach the proteins limit as the only ingredient with proteins is in second place
    # so can be at most 50%. Note use low values so that the nutrient variance is not too high which would cause it to switch to the simple approach
    # Without the pass 1 prior term, so that the nutrients determine the recipe
    estimate_recipe(product, prior_weighting=0)

    metrics = product.get('recipe_estimator')
    assert metrics is not None

    proteins = product['ingredients'][1]
    # Percent estimate is as high a possible
    assert abs(50 - proteins.get('percent_estimate')) < 2


def test_ingredients_sum_to_at_least_100():
    product = {
        'code': 'test',
        'ingredients': [
            {
                'id':'A',
                'nutrients': {
                    'fiber': {'percent_nom': 15, 'percent_min': 15, 'percent_max': 15},
                }
            },
            {
                'id':'B',
                'nutrients': {
                    'fiber': {'percent_nom': 10, 'percent_min': 10, 'percent_max': 10},
                }
            }
        ],
        'nutriments': {
            'fiber_100g': 10,
        }}

    estimate_recipe(product)

    total_quantity = sum(ingredient['quantity_estimate'] for ingredient in product['ingredients'])
    assert total_quantity >= 100

    # percent_estimate is the share in the recipe, so it sums to 100% even if more than 100 g of ingredients are used
    total_percent = sum(ingredient['percent_estimate'] for ingredient in product['ingredients'])
    assert abs(total_percent - 100) < 0.1


def test_specified_percent_is_kept_as_recipe_share_with_evaporation():
    # Crisps-like product: potatoes (80% water) fried in oil, most of the water evaporates.
    # The label says potatoes 62%: it is the share of potatoes in the recipe, so percent_estimate
    # must be 62% even if more than 100 g of ingredients are used for 100 g of product
    product = {
        'code': 'test',
        'ingredients': [
            {
                'id': 'en:potato',
                'percent': 62,
                'nutrients': {
                    'water': {'percent_nom': 80, 'percent_min': 80, 'percent_max': 80},
                    'carbohydrates': {'percent_nom': 18, 'percent_min': 18, 'percent_max': 18},
                    'fat': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
                }
            },
            {
                'id': 'en:sunflower-oil',
                'nutrients': {
                    'water': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
                    'carbohydrates': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
                    'fat': {'percent_nom': 100, 'percent_min': 100, 'percent_max': 100},
                }
            }
        ],
        'nutriments': {
            'carbohydrates_100g': 50,
            'fat_100g': 35,
        }}

    estimate_recipe(product)

    potato, oil = product['ingredients']
    assert abs(potato['percent_estimate'] - 62) <= 0.5
    assert abs(potato['percent_estimate'] + oil['percent_estimate'] - 100) < 0.1
    # Water was lost after the mixing bowl
    assert potato['quantity_estimate'] + oil['quantity_estimate'] > 100


def test_specified_percents_over_100_are_quantities_for_100g_of_product():
    # Dried sausage: "pork 140%" can only be the quantity of pork used for 100 g of product
    # (EU regulation 1169/2011 Annex VIII point 4(a))
    product = {
        'code': 'test',
        'ingredients': [
            {
                'id': 'en:pork',
                'percent': 140,
                'nutrients': {
                    'water': {'percent_nom': 60, 'percent_min': 60, 'percent_max': 60},
                    'proteins': {'percent_nom': 20, 'percent_min': 20, 'percent_max': 20},
                    'fat': {'percent_nom': 20, 'percent_min': 20, 'percent_max': 20},
                }
            },
            {
                'id': 'en:salt',
                'nutrients': {
                    'salt': {'percent_nom': 100, 'percent_min': 100, 'percent_max': 100},
                }
            }
        ],
        'nutriments': {
            'proteins_100g': 28,
            'fat_100g': 28,
            'salt_100g': 4,
        }}

    estimate_recipe(product)

    pork = product['ingredients'][0]
    assert abs(pork['quantity_estimate'] - 140) <= 0.5
    assert abs(sum(ingredient['percent_estimate'] for ingredient in product['ingredients']) - 100) < 0.1


def test_ingredients_after_an_ingredient_under_2_percent_can_be_in_any_order():
    # "A 96%, B 1%, C": C is after B but can be bigger than B, as ingredients under 2% can be listed in any order.
    # With the order constraint (C <= B), the specified percents could not sum to 100%
    def ingredient(id, percent, fiber):
        ingredient = {
            'id': id,
            'nutrients': {
                'water': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
                'fiber': {'percent_nom': fiber, 'percent_min': fiber, 'percent_max': fiber},
            }
        }
        if percent is not None:
            ingredient['percent'] = percent
        return ingredient

    product = {
        'code': 'test',
        'ingredients': [ingredient('A', 96, 0), ingredient('B', 1, 0), ingredient('C', None, 100)],
        'nutriments': {
            'fiber_100g': 2.5,
        }}

    estimate_recipe(product)

    a, b, c = product['ingredients']
    assert product['recipe_estimator']['specified_percents_basis'] == 'recipe_share'
    assert abs(a['percent_estimate'] - 96) <= 0.5
    assert abs(b['percent_estimate'] - 1) <= 0.5
    assert c['percent_estimate'] > b['percent_estimate']
    assert c['percent_estimate'] <= 2.01


def test_sub_ingredients_of_an_ingredient_under_2_percent_can_be_in_any_order():
    # "A 99%, B 1% (B1, B2)": B1 and B2 are under 2% of the product, so B2 can be bigger than B1
    def ingredient(id, fiber, percent=None):
        ingredient = {
            'id': id,
            'nutrients': {
                'water': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
                'fiber': {'percent_nom': fiber, 'percent_min': fiber, 'percent_max': fiber},
            }
        }
        if percent is not None:
            ingredient['percent'] = percent
        return ingredient

    b = {'id': 'B', 'percent': 1, 'ingredients': [ingredient('B1', 0), ingredient('B2', 100)]}
    product = {
        'code': 'test',
        'ingredients': [ingredient('A', 0, 99), b],
        'nutriments': {
            'fiber_100g': 0.8,
        }}

    estimate_recipe(product)

    b1, b2 = product['ingredients'][1]['ingredients']
    assert b2['percent_estimate'] > b1['percent_estimate']
    assert abs(b2['percent_estimate'] - 0.8) <= 0.1


def fiber_ingredient(id, fiber, percent=None):
    ingredient = {
        'id': id,
        'nutrients': {
            'water': {'percent_nom': 0, 'percent_min': 0, 'percent_max': 0},
            'fiber': {'percent_nom': fiber, 'percent_min': fiber, 'percent_max': fiber},
        }
    }
    if percent is not None:
        ingredient['percent'] = percent
    return ingredient


@pytest.mark.parametrize('ingredient_id, quantity_max', [
    ('en:lactic-ferments', 1),  # ferments
    ('en:e202', 0.5),  # preservative E-number
    ('en:preservative', 0.5),  # additive class without E-number
    ('en:flavouring', 5),  # percent_max:en in the ingredients taxonomy
    ('en:e965', None),  # maltitol: polyols can be used in large quantities
])
def test_quantity_max_of_additives_and_ferments(ingredient_id, quantity_max):
    # The nutrients would give 40 g of the second ingredient, unless it has a maximum quantity
    product = {
        'code': 'test',
        'ingredients': [fiber_ingredient('A', 0), fiber_ingredient(ingredient_id, 100)],
        'nutriments': {
            'fiber_100g': 40,
        }}

    estimate_recipe(product)

    quantity_estimate = product['ingredients'][1]['quantity_estimate']
    if quantity_max is None:
        assert abs(quantity_estimate - 40) < 1
    else:
        assert quantity_estimate <= quantity_max + 0.01
    assert 'skipped_quantity_max' not in product['recipe_estimator']


def test_quantity_max_does_not_apply_to_the_first_ingredient():
    product = {
        'code': 'test',
        'ingredients': [fiber_ingredient('en:lactic-ferments', 100), fiber_ingredient('A', 0)],
        'nutriments': {
            'fiber_100g': 60,
        }}

    estimate_recipe(product)

    assert abs(product['ingredients'][0]['quantity_estimate'] - 60) < 1


def test_quantity_max_is_skipped_if_infeasible_with_the_label():
    # "A, preservative, B 10%": the preservative is listed before B, so it is at least 10%
    product = {
        'code': 'test',
        'ingredients': [fiber_ingredient('A', 0), fiber_ingredient('en:preservative', 0), fiber_ingredient('B', 0, 10)],
        'nutriments': {
            'fiber_100g': 0,
        }}

    estimate_recipe(product)

    a, preservative, b = product['ingredients']
    assert product['recipe_estimator']['skipped_quantity_max'] == ['en:preservative']
    assert abs(b['percent_estimate'] - 10) <= 0.5
    assert preservative['percent_estimate'] >= b['percent_estimate'] - 0.01


def get_lentils_product():
    # Red and yellow lentils have almost the same nutrients: the nutrients do not tell how much there is of each.
    # The nutrient fit (pass 2) can reach the product proteins exactly with red lentils only.
    def nutrients(proteins, carbohydrates):
        return {
            'proteins': {'percent_nom': proteins, 'percent_min': proteins, 'percent_max': proteins},
            'carbohydrates': {'percent_nom': carbohydrates, 'percent_min': carbohydrates, 'percent_max': carbohydrates},
        }
    return {
        'code': 'lentils',
        'ingredients': [
            {'id': 'en:red-lentils', 'nutrients': nutrients(24, 48)},
            {'id': 'en:yellow-lentils', 'nutrients': nutrients(23.5, 48.5)},
        ],
        'nutriments': {'proteins_100g': 24, 'carbohydrates_100g': 48},
    }


def test_estimate_recipe_prior_keeps_ingredients_with_similar_nutrients():
    # With the pass 1 prior term (default), pass 2 stays close to pass 1 when the nutrients cannot tell
    # the ingredients apart, instead of removing the yellow lentils
    product = get_lentils_product()

    # Without the prior term, pass 2 reaches the product proteins exactly with red lentils only
    estimate_recipe(product, prior_weighting=0)
    assert product['ingredients'][1]['percent_estimate'] < 0.1

    product = get_lentils_product()
    estimate_recipe(product)
    assert product['ingredients'][1]['percent_estimate'] > 10


def meat(id, water=60):
    return {
        'id': id,
        'nutrients': {
            'water': {'percent_nom': water, 'percent_min': water, 'percent_max': water},
            'proteins': {'percent_nom': 20, 'percent_min': 20, 'percent_max': 20},
            'fat': {'percent_nom': 100 - water - 20, 'percent_min': 100 - water - 20, 'percent_max': 100 - water - 20},
        }
    }


def salt():
    return {
        'id': 'en:salt',
        'nutrients': {
            'salt': {'percent_nom': 100, 'percent_min': 100, 'percent_max': 100},
        }
    }


def dried_sausage(ingredients, specific_ingredients):
    return {
        'code': 'test',
        'ingredients': ingredients,
        'specific_ingredients': specific_ingredients,
        'nutriments': {
            'proteins_100g': 28,
            'fat_100g': 28,
            'salt_100g': 4,
        }}


def test_specific_ingredient_quantity_for_100g_of_product():
    # "Viande de porc, sel. 100 g de rosette sont élaborés à partir de 135 g de viande de porc"
    product = dried_sausage(
        [meat('en:pork-meat'), salt()],
        [{'id': 'en:pork-meat', 'ingredient': 'viande de porc', 'quantity_g': 135,
          'text': '100 g de rosette sont élaborés à partir de 135 g de viande de porc'}],
    )

    estimate_recipe(product)

    pork = product['ingredients'][0]
    assert abs(pork['quantity_estimate'] - 135) <= 0.5
    assert abs(sum(ingredient['percent_estimate'] for ingredient in product['ingredients']) - 100) < 0.1
    assert 'skipped_specific_ingredients' not in product['recipe_estimator']


def test_specific_ingredients_quantities_for_several_ingredients():
    # "100 g de salami sont élaborés à partir de 92 g de viande de porc et 46 g de viande de bœuf"
    product = dried_sausage(
        [meat('en:pork-meat'), meat('en:beef-meat'), salt()],
        [{'id': 'en:pork-meat', 'quantity_g': 92}, {'id': 'en:beef-meat', 'quantity_g': 46}],
    )

    estimate_recipe(product)

    pork, beef, _ = product['ingredients']
    assert abs(pork['quantity_estimate'] - 92) <= 0.5
    assert abs(beef['quantity_estimate'] - 46) <= 0.5


def test_specific_ingredient_quantity_of_a_parent_applies_to_the_sum_of_its_children():
    # "100 g de produit fini préparé à partir de 130 g de viande"
    product = dried_sausage(
        [meat('en:pork-meat'), meat('en:beef-meat'), salt()],
        [{'id': 'en:meat', 'quantity_g': 130}],
    )

    estimate_recipe(product)

    pork, beef, _ = product['ingredients']
    assert abs(pork['quantity_estimate'] + beef['quantity_estimate'] - 130) <= 0.5


def test_specific_ingredient_quantity_of_a_compound_ingredient():
    product = dried_sausage(
        [{'id': 'en:meat', 'ingredients': [meat('en:pork-meat'), meat('en:beef-meat')]}, salt()],
        [{'id': 'en:meat', 'quantity_g': 130}],
    )

    estimate_recipe(product)

    meat_ingredient = product['ingredients'][0]
    pork, beef = meat_ingredient['ingredients']
    assert abs(pork['quantity_estimate'] + beef['quantity_estimate'] - 130) <= 0.5


def test_specific_ingredient_quantities_that_cannot_be_applied_are_skipped():
    product = dried_sausage(
        [meat('en:pork-meat'), salt()],
        [
            # no matching ingredient in the list
            {'id': 'en:turkey-meat', 'quantity_g': 120},
            # more than what the water loss allows (60% water: at most 250 g for 100 g of product)
            {'id': 'en:pork-meat', 'quantity_g': 400},
            # applied
            {'id': 'en:pork-meat', 'quantity_g': 140},
        ],
    )

    estimate_recipe(product)

    assert product['recipe_estimator']['skipped_specific_ingredients'] == ['en:turkey-meat', 'en:pork-meat']
    assert abs(product['ingredients'][0]['quantity_estimate'] - 140) <= 0.5


def test_specific_ingredient_quantity_is_not_used_if_the_label_specifies_a_percent():
    pork = meat('en:pork-meat')
    pork['percent'] = 140
    product = dried_sausage([pork, salt()], [{'id': 'en:pork-meat', 'quantity_g': 120}])

    estimate_recipe(product)

    assert product['recipe_estimator']['skipped_specific_ingredients'] == ['en:pork-meat']
    assert abs(product['ingredients'][0]['quantity_estimate'] - 140) <= 0.5


def test_dry_cured_meats_lose_water():
    # Dry sausages are made with about 150 g of meat for 100 g of product (category yield)
    product = dried_sausage([meat('en:pork-meat'), salt()], [])
    product['categories_tags'] = ['en:meats', 'en:prepared-meats', 'en:sausages', 'en:dry-sausages']

    estimate_recipe(product)

    pork = product['ingredients'][0]
    total_quantity = sum(ingredient['quantity_estimate'] for ingredient in product['ingredients'])
    assert product['recipe_estimator']['category_yield'] == {'name': 'dry-cured meats', 'quantity': 150}
    assert 120 <= total_quantity <= 250
    assert pork['quantity_estimate'] > 115
    assert abs(sum(ingredient['percent_estimate'] for ingredient in product['ingredients']) - 100) < 0.1


def test_category_yield_is_not_used_for_other_categories():
    product = dried_sausage([meat('en:pork-meat'), salt()], [])
    product['categories_tags'] = ['en:meats', 'en:prepared-meats', 'en:hams', 'en:white-hams']

    estimate_recipe(product)

    assert 'category_yield' not in product['recipe_estimator']


def test_category_yield_is_not_used_if_the_label_gives_quantities_for_100g_of_product():
    product = dried_sausage(
        [meat('en:pork-meat'), salt()],
        [{'id': 'en:pork-meat', 'quantity_g': 110}],
    )
    product['categories_tags'] = ['en:dry-sausages']

    estimate_recipe(product)

    assert 'category_yield' not in product['recipe_estimator']
    assert abs(product['ingredients'][0]['quantity_estimate'] - 110) <= 0.5
