import pytest

from recipe_estimator.category_yields import get_category_yield, add_water_loss_to_initial_estimates


@pytest.mark.parametrize('categories, name', [
    (['en:meats', 'en:prepared-meats', 'en:sausages', 'en:dry-sausages'], 'dry-cured meats'),
    (['en:meats', 'en:prepared-meats', 'en:hams', 'en:cured-hams'], 'dry-cured meats'),
    (['en:meats', 'en:prepared-meats', 'en:hams', 'en:white-hams'], None),
    (['en:crisps'], None),
    ([], None),
])
def test_get_category_yield(categories, name):
    category_yield = get_category_yield({'categories_tags': categories})
    assert (category_yield and category_yield['name']) == name


def test_get_category_yield_without_categories():
    assert get_category_yield({}) is None


def test_water_loss_is_added_to_the_ingredients_that_contain_water():
    # 80 g of meat with 60% water, 20 g of a dry ingredient: the extra 50 g all go to the meat
    estimates = add_water_loss_to_initial_estimates([80, 20], [0.6, 0], 150)
    assert estimates == pytest.approx([130, 20])


def test_water_loss_is_distributed_in_proportion_to_the_water_of_the_ingredients():
    # water: 50 x 0.6 = 30 g and 50 x 0.2 = 10 g, so 3/4 of the extra 40 g go to the first ingredient
    estimates = add_water_loss_to_initial_estimates([50, 50], [0.6, 0.2], 140)
    assert estimates == pytest.approx([80, 60])


def test_initial_estimates_are_unchanged_if_no_ingredient_contains_water():
    assert add_water_loss_to_initial_estimates([80, 20], [0, 0], 150) == [80, 20]
