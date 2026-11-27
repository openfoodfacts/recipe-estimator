import pytest

from recipe_estimator.ingredient_limits import get_quantity_max


@pytest.mark.parametrize('ingredient_id, quantity_max', [
    ('en:flavouring', 5),  # percent_max:en in the ingredients taxonomy
    ('en:natural-flavouring', 5),  # inherited from en:flavouring
    ('en:streptococcus-thermophilus', 1),  # inherited from en:lactic-ferments, en:microbial-culture, en:ferment
    ('en:sourdough-starter', None),  # child of en:lactic-ferments, but no maximum
    ('en:rennet', 0.5),  # inherited from en:enzyme
    ('en:baker-s-yeast', 20),
    ('en:yeast-extract', None),  # child of en:yeast, but used in large quantities in stock cubes
    ('en:e101a', 1),  # letters after the E-number are ignored
    ('en:e960a', 10),  # intense sweetener
    ('en:e150', None),  # also the parsing of "caramel"
    ('en:e150d', 2),
    ('en:e123', None),  # also the parsing of "amaranth"
    ('en:e330', 30),
    ('en:e250', 0.5),
    ('en:e968', None),  # polyol
    ('en:e1422', None),  # modified starch
    ('en:e9999', 2),  # unknown E-number: default maximum
    ('en:sweetener', None),
    ('en:milk', None),
    ('unknown', None),
    ('', None),
])
def test_get_quantity_max(ingredient_id, quantity_max):
    assert get_quantity_max(ingredient_id) == quantity_max
