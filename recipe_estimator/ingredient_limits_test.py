import pytest

from recipe_estimator.ingredient_limits import get_quantity_max


@pytest.mark.parametrize("ingredient_id, expected", [
    ("en:ferment", 1),
    ("en:microbial-culture", 1),
    ("en:lactic-ferments", 1),
    ("en:preservative", 0.5),
    ("en:fruit-preservative", 0.5),
    ("en:e202", 0.5),
    ("en:e330", 0.5),
    ("en:flavouring", 5),
    ("en:natural-flavouring", 5),
    ("en:e965", None),
    ("en:e965i", None),
    ("en:e420", None),
    ("en:sugar", None),
    ("en:unknown-ingredient", None),
    ("", None),
    (None, None),
])
def test_get_quantity_max(ingredient_id, expected):
    assert get_quantity_max(ingredient_id) == expected
