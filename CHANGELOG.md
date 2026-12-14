# Changelog

## [0.5.1](https://github.com/openfoodfacts/recipe-estimator/compare/v0.5.0...v0.5.1) (2026-12-14)


### Technical

* add the AGPL v3 licence, as for the Open Food Facts server ([#190](https://github.com/openfoodfacts/recipe-estimator/issues/190)) ([0fc21c0](https://github.com/openfoodfacts/recipe-estimator/commit/0fc21c05400f926b09a52f8b037aed411eadc8ec))

## [0.5.0](https://github.com/openfoodfacts/recipe-estimator/compare/v0.4.2...v0.5.0) (2026-12-10)


### Features

* expected yield of dry-cured meats in cvxpy ([#188](https://github.com/openfoodfacts/recipe-estimator/issues/188)) ([615f339](https://github.com/openfoodfacts/recipe-estimator/commit/615f339f99dfac057ffcb64bd500998b579007e8))
* keep cvxpy pass 2 close to the pass 1 solution ([#187](https://github.com/openfoodfacts/recipe-estimator/issues/187)) ([dc7d14c](https://github.com/openfoodfacts/recipe-estimator/commit/dc7d14c9362ebf06e00d8c679157fc8fed6c2cc0))
* use quantities of specific ingredients for 100 g of product ([#186](https://github.com/openfoodfacts/recipe-estimator/issues/186)) ([0f7eb0b](https://github.com/openfoodfacts/recipe-estimator/commit/0f7eb0bc300ff397c077abb4694797e437004adb))


### Bug Fixes

* add missing ingredient_limits module for cvxpy estimator ([#184](https://github.com/openfoodfacts/recipe-estimator/issues/184)) ([cdb1438](https://github.com/openfoodfacts/recipe-estimator/commit/cdb143810f79691aef9dcaf39c1473115dd52e26))
* cvxpy percent_estimate is the recipe share, quantity_estimate the quantity per 100 g ([#177](https://github.com/openfoodfacts/recipe-estimator/issues/177)) ([50c1a4c](https://github.com/openfoodfacts/recipe-estimator/commit/50c1a4cd2b5fddbe188f0d65153effaf81b8ece9))
* refresh the ingredients taxonomy with the CIQUAL 2025 codes, handle "undef" codes ([#189](https://github.com/openfoodfacts/recipe-estimator/issues/189)) ([7175ad5](https://github.com/openfoodfacts/recipe-estimator/commit/7175ad514872c1fbdb9cd391cb2c634f8f417d53))


### Technical

* pin GitHub Actions using workflow lockfile ([#178](https://github.com/openfoodfacts/recipe-estimator/issues/178)) ([8a5a8b8](https://github.com/openfoodfacts/recipe-estimator/commit/8a5a8b8d68c861bb78e95c20bdd6e98731deb278))
* replace pull_request_target with pull_request ([#181](https://github.com/openfoodfacts/recipe-estimator/issues/181)) ([607bc1e](https://github.com/openfoodfacts/recipe-estimator/commit/607bc1ec82ed501238234d6d2b11e15777f3c796))
* update labeler.yml for new files and labels ([#179](https://github.com/openfoodfacts/recipe-estimator/issues/179)) ([f1592bb](https://github.com/openfoodfacts/recipe-estimator/commit/f1592bb12c91424d0d38ea91f721013de242911a))

## [0.4.2](https://github.com/openfoodfacts/recipe-estimator/compare/v0.4.1...v0.4.2) (2026-08-19)


### Bug Fixes

* add a hard constraint in cvxpy to have at least 100g of ingredients ([#174](https://github.com/openfoodfacts/recipe-estimator/issues/174)) ([a752219](https://github.com/openfoodfacts/recipe-estimator/commit/a75221957a5e5e1681be97ee76a00ca4cbf27297))

## [0.4.1](https://github.com/openfoodfacts/recipe-estimator/compare/v0.4.0...v0.4.1) (2026-08-17)


### Bug Fixes

* add salt/sugar/fat + small quantity ingredient in cvxpy simple estimates ([#172](https://github.com/openfoodfacts/recipe-estimator/issues/172)) ([2f2ede6](https://github.com/openfoodfacts/recipe-estimator/commit/2f2ede69acb3ebac44617fdbeb330be28753e989))

## [0.4.0](https://github.com/openfoodfacts/recipe-estimator/compare/v0.3.1...v0.4.0) (2026-06-05)


### Features

* Add CVXPY based solver ([#165](https://github.com/openfoodfacts/recipe-estimator/issues/165)) ([06ec00e](https://github.com/openfoodfacts/recipe-estimator/commit/06ec00eb7d51561084cc5ee523974c6b176a30cc))


### Bug Fixes

* new nutrition support, cvxpy as default, remove use of percent_hidden ([#167](https://github.com/openfoodfacts/recipe-estimator/issues/167)) ([3faa86e](https://github.com/openfoodfacts/recipe-estimator/commit/3faa86eac3c72da554a0a6d0c8cf6f35cacbf169))
* Put product data in product field, return API v3 errors ([#168](https://github.com/openfoodfacts/recipe-estimator/issues/168)) ([1b8011a](https://github.com/openfoodfacts/recipe-estimator/commit/1b8011a082f09a291bcd02fc6b5e54f9a428eb4f))
* use new API v3 format in frontend ([#169](https://github.com/openfoodfacts/recipe-estimator/issues/169)) ([d61e879](https://github.com/openfoodfacts/recipe-estimator/commit/d61e879dc29f736493abfb6cdd96cf4973d57457))

## [0.3.1](https://github.com/openfoodfacts/recipe-estimator/compare/v0.3.0...v0.3.1) (2026-05-04)


### Bug Fixes

* Add user-agent to requests ([#164](https://github.com/openfoodfacts/recipe-estimator/issues/164)) ([ba964c6](https://github.com/openfoodfacts/recipe-estimator/commit/ba964c60ece48940002095db6eb5c10fef365c9d))


### Technical

* Create comprehensive GitHub Copilot instructions for recipe-estimator repository ([#116](https://github.com/openfoodfacts/recipe-estimator/issues/116)) ([7d209cd](https://github.com/openfoodfacts/recipe-estimator/commit/7d209cd2aaf40a8e220bb2f94b2f096097b8a932))
* **deps:** bump the frontend group in /frontend with 16 updates ([#129](https://github.com/openfoodfacts/recipe-estimator/issues/129)) ([7959e52](https://github.com/openfoodfacts/recipe-estimator/commit/7959e527069b832fbb4bdbdccbb3fd7ce683304a))
* **deps:** bump urllib3 from 2.5.0 to 2.6.0 ([#137](https://github.com/openfoodfacts/recipe-estimator/issues/137)) ([ea414d7](https://github.com/openfoodfacts/recipe-estimator/commit/ea414d757f9488d8a4b6b2a895d9b20ed403161c))
* Improve onboarding documentation with fragmented structure and community resources ([#114](https://github.com/openfoodfacts/recipe-estimator/issues/114)) ([aff6f4b](https://github.com/openfoodfacts/recipe-estimator/commit/aff6f4bf2da29213250ab4c9c3a06c05a81c8122))
* Switch to Ciqual 2025 ([#148](https://github.com/openfoodfacts/recipe-estimator/issues/148)) ([e4b6e7d](https://github.com/openfoodfacts/recipe-estimator/commit/e4b6e7d1bc60407d63c1e5fd2db7472f52a49f3c))

## [0.3.0](https://github.com/openfoodfacts/recipe-estimator/compare/v0.2.0...v0.3.0) (2025-11-03)


### Features

* Add nnls version ([#112](https://github.com/openfoodfacts/recipe-estimator/issues/112)) ([d5b3bee](https://github.com/openfoodfacts/recipe-estimator/commit/d5b3beebec83289f88e94ce6ca29c8017d427e46))


### Bug Fixes

* Attempting to get dependabot to work for npm ([6f22256](https://github.com/openfoodfacts/recipe-estimator/commit/6f222566566041803552d2d2f9510bd8a76e37f8))
* input checks + put max constraints on salt / fat / sugar ingredients only if corresponding nutrient is provided ([#96](https://github.com/openfoodfacts/recipe-estimator/issues/96)) ([cb8d03c](https://github.com/openfoodfacts/recipe-estimator/commit/cb8d03c5ca07eada3bfcbe9773aa318bb27368f7))
* Simplify penalty format ([#123](https://github.com/openfoodfacts/recipe-estimator/issues/123)) ([f6e789d](https://github.com/openfoodfacts/recipe-estimator/commit/f6e789d91d42fe860fd9a23442bb81a10058b8e2))


### Technical

* Configure Release Please ([#127](https://github.com/openfoodfacts/recipe-estimator/issues/127)) ([39c3db9](https://github.com/openfoodfacts/recipe-estimator/commit/39c3db9fd2056e4090bd63f968f3e5772319cdee))
* **deps:** bump the github-actions group with 3 updates ([#124](https://github.com/openfoodfacts/recipe-estimator/issues/124)) ([7370442](https://github.com/openfoodfacts/recipe-estimator/commit/7370442a218390950441e4f5074512087237f4ce))
* **deps:** bump the npm_and_yarn group across 1 directory with 22 updates ([#126](https://github.com/openfoodfacts/recipe-estimator/issues/126)) ([e286ad0](https://github.com/openfoodfacts/recipe-estimator/commit/e286ad0207061500f0ea633fbc1038d3e095befd))
* **deps:** bump the python group with 2 updates ([#128](https://github.com/openfoodfacts/recipe-estimator/issues/128)) ([102fe35](https://github.com/openfoodfacts/recipe-estimator/commit/102fe35de051eb16ff547d0436793e5531b77dac))
* **deps:** bump the python group with 26 updates ([#125](https://github.com/openfoodfacts/recipe-estimator/issues/125)) ([c3c1299](https://github.com/openfoodfacts/recipe-estimator/commit/c3c129940accafb71442b47ac7f6677ce90df201))

## [0.2.0](https://github.com/openfoodfacts/recipe-estimator/compare/v0.1.0...v0.2.0) (2025-09-03)


### Features

* Remove specific water loss per ingredient for SciPy and improve accuracy ([#104](https://github.com/openfoodfacts/recipe-estimator/issues/104)) ([c06de1a](https://github.com/openfoodfacts/recipe-estimator/commit/c06de1ab41b197f5d915df8983e691d7298a162b))
* Update SciPy to always return success and use penalties rather than constraints ([#92](https://github.com/openfoodfacts/recipe-estimator/issues/92)) ([3d3bdbf](https://github.com/openfoodfacts/recipe-estimator/commit/3d3bdbf460d3da239ec4a696189c9ab23b8875b4))

## [0.1.0](https://github.com/openfoodfacts/recipe-estimator/compare/v0.0.1...v0.1.0) (2025-07-07)


### Features

* add max constraints on some high sugar/salt/fat ingredients ([2ffed59](https://github.com/openfoodfacts/recipe-estimator/commit/2ffed596fc7cc86f92ec72c00dbf0d110aabcfca))
* add max constraints on some high sugar/salt/fat ingredients ([5a0d604](https://github.com/openfoodfacts/recipe-estimator/commit/5a0d60464b7e2929f3033516b69b0cc1d42b0820))
* Create deployable version ([#91](https://github.com/openfoodfacts/recipe-estimator/issues/91)) ([9670a9c](https://github.com/openfoodfacts/recipe-estimator/commit/9670a9cdafc528ebffcec4ea747efc135ce04eae))
* script to compute ingredients distributions ([4a982fb](https://github.com/openfoodfacts/recipe-estimator/commit/4a982fb6d733f92cef035364d0c0c3ff177f49a8))
* script to compute ingredients distributions ([e0bb98c](https://github.com/openfoodfacts/recipe-estimator/commit/e0bb98cca31e409b71338b109e942380f0a84176))
* Switch to using SciPy optimize ([263a566](https://github.com/openfoodfacts/recipe-estimator/commit/263a56669e20a7b19f92c8df3eb54c07fd445de3))


### Bug Fixes

* some fixes and experiments ([fb7a756](https://github.com/openfoodfacts/recipe-estimator/commit/fb7a756f0140b7c22e1378a7e912b4d707b2c522))
* some fixes and experiments ([1b93420](https://github.com/openfoodfacts/recipe-estimator/commit/1b93420f78afcae51a5713cb72b107da61193d37))
* sub ingredients check ([45e5b06](https://github.com/openfoodfacts/recipe-estimator/commit/45e5b064cadd43b1a0b1ec86767d0961034f3f36))
* sub ingredients check ([#84](https://github.com/openfoodfacts/recipe-estimator/issues/84)) ([d700f74](https://github.com/openfoodfacts/recipe-estimator/commit/d700f74d163217063801b54039c8299812e527c5))
* use ciqual_proxy_food_code ([568420d](https://github.com/openfoodfacts/recipe-estimator/commit/568420da3949b55e5bb3165603121a94de039f12))
* use ciqual_proxy_food_code ([4285188](https://github.com/openfoodfacts/recipe-estimator/commit/4285188f8ec5dd2ea6eb2b09a73d7838824fde20))
* vitamin-b1_unit to vitamin-b1 ([5d1641f](https://github.com/openfoodfacts/recipe-estimator/commit/5d1641f0deefad1975566a8da1b0963322dc2d8f))
