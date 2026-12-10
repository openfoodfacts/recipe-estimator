from .nutrients import get_ciqual_code, prepare_product

def test_prepare_product_populates_nutrients():
    product = {
        'code' : 1234567890123,
        'ingredients': [{'id':'en:tomato', 'ciqual_food_code': '20047'}],
    }
    prepare_product(product)

    ingredient_nutrients = product['ingredients'][0].get('nutrients')
    assert ingredient_nutrients is not None
    carbs = ingredient_nutrients.get('carbohydrates')
    assert carbs is not None
    assert carbs['percent_min'] > 2.4
    assert 2.6 < carbs['percent_max'] < 5.2

    # Check that units are normalised
    calcium = ingredient_nutrients.get('calcium')
    # en:tomato is CIQUAL 20385 "Tomato, raw -average-" (6.8 mg of calcium per 100 g)
    assert 0.001 < calcium['percent_min'] < 0.010
    assert 0.005 < calcium['percent_max'] < 0.020

    # Includes water content
    water = ingredient_nutrients.get('water')
    assert 90 < water['percent_min'] < 97

def test_prepare_product_looks_up_ciqual_code():
    product = {'ingredients': [{'id':'en:tomato'}]}
    prepare_product(product)
    nutrients = product['ingredients'][0].get('nutrients')
    assert nutrients is not None


def test_prepare_product_creates_an_unknown_entry_if_ingredient_not_found():
    product = {
        'code' : 1234567890123,
        'ingredients': [{'id':'en:does_not_exist'}],
    }
    prepare_product(product)
    ingredient = product['ingredients'][0]
    assert ingredient.get('alim_nom_eng') == 'Unknown'
    nutrients = ingredient.get('nutrients')
    assert nutrients is not None
    carbs = nutrients.get('carbohydrates')
    assert carbs is None

def test_prepare_product_adds_up_sugars_if_not_specified():
    product = {'code' : 1234567890123, 'ingredients': [{'id':'en:fructose'}]}
    prepare_product(product)
    nutrients = product['ingredients'][0].get('nutrients')
    assert nutrients is not None
    sugars = nutrients.get('sugars')
    assert sugars is not None
    assert sugars['percent_min'] >= 90
    assert sugars['percent_max'] <= 100

def test_get_ciqual_code_should_use_proxy_if_no_main_code():
    ciqual_code, ciqual_proxy_code = get_ciqual_code('en:tomato-sauce')
    assert ciqual_code is None
    assert ciqual_proxy_code == '11107'


def test_get_ciqual_code_undef_does_not_inherit_from_parent():
    # en:pork has a CIQUAL proxy code (raw pork shoulder), en:pork-rind is a child of en:pork with an "undef" proxy code
    assert get_ciqual_code('en:pork') != (None, None)
    assert get_ciqual_code('en:pork-rind') == (None, None)
