# Changelog

## [0.3.5](https://github.com/danieleades/sphinx-graph/compare/v0.3.4...v0.3.5) (2026-12-22)


### Bug Fixes

* accept queries with arguments in the Query type ([#403](https://github.com/danieleades/sphinx-graph/issues/403)) ([bcc7310](https://github.com/danieleades/sphinx-graph/commit/bcc7310eb2695cd1ae21f7389250eff19aaf1376))
* **ci:** remove invalid renovate packageRule ([#358](https://github.com/danieleades/sphinx-graph/issues/358)) ([bb24165](https://github.com/danieleades/sphinx-graph/commit/bb24165dca1e7a5979d4846732197e39c17ac9c4))
* **deps:** update dependency rustworkx to ~=0.18.1 ([#377](https://github.com/danieleades/sphinx-graph/issues/377)) ([76e4f2a](https://github.com/danieleades/sphinx-graph/commit/76e4f2aed4b1bf353063d0605fd9df7f630cd72d))
* don't mutate the built-in queries registry ([#371](https://github.com/danieleades/sphinx-graph/issues/371)) ([ea1baf9](https://github.com/danieleades/sphinx-graph/commit/ea1baf9ba5ca074c2c0fa1ef0ac3d2ab90212a10))
* keep graph state correct in incremental and parallel builds ([#396](https://github.com/danieleades/sphinx-graph/issues/396)) ([7391552](https://github.com/danieleades/sphinx-graph/commit/73915524a9adc5a02f4de709e1dd9416d9cb7033)), refs [#390](https://github.com/danieleades/sphinx-graph/issues/390) [#391](https://github.com/danieleades/sphinx-graph/issues/391) [#392](https://github.com/danieleades/sphinx-graph/issues/392)
* support man and texinfo builders, and report unknown vertex types ([#395](https://github.com/danieleades/sphinx-graph/issues/395)) ([0cf3511](https://github.com/danieleades/sphinx-graph/commit/0cf35119f6dabb931e76ba96e325f94a550ebc24)), refs [#394](https://github.com/danieleades/sphinx-graph/issues/394)
* use custom css for 'subtle' layout instead of susbcript ([#354](https://github.com/danieleades/sphinx-graph/issues/354)) ([922efa6](https://github.com/danieleades/sphinx-graph/commit/922efa63e52f5f36beeeac105eafd600158e1eb0))

## [0.3.4](https://github.com/danieleades/sphinx-graph/compare/v0.3.3...v0.3.4) (2026-04-09)


### Bug Fixes

* **ci:** add missing quotes to renovate config ([#302](https://github.com/danieleades/sphinx-graph/issues/302)) ([c9e1c25](https://github.com/danieleades/sphinx-graph/commit/c9e1c25f9f0bd5d82ea250a437016315f5924be9))
* **docs:** update nitpick config to suppress upstream issue ([#296](https://github.com/danieleades/sphinx-graph/issues/296)) ([d2a4e40](https://github.com/danieleades/sphinx-graph/commit/d2a4e40647656f0bf231243ca43125acf919209e))
* move py.typed marker into the package directory ([#349](https://github.com/danieleades/sphinx-graph/issues/349)) ([4e7f621](https://github.com/danieleades/sphinx-graph/commit/4e7f621801afb07b45ee2d64a8744d0cf32ea1da))


### Documentation

* fix documentation for 'queries' ([#328](https://github.com/danieleades/sphinx-graph/issues/328)) ([a38b762](https://github.com/danieleades/sphinx-graph/commit/a38b762a192f00f3926e30353eb8d7d3c58bd429))
* improve documentation for 'queries' ([#318](https://github.com/danieleades/sphinx-graph/issues/318)) ([2e4c46b](https://github.com/danieleades/sphinx-graph/commit/2e4c46bd7bce3b4e72893e01372fb2646ffce9f1))

## [0.3.3](https://github.com/danieleades/sphinx-graph/compare/v0.3.2...v0.3.3) (2026-01-16)


### Miscellaneous Chores

* release 0.3.3 ([00445f7](https://github.com/danieleades/sphinx-graph/commit/00445f75592a75c14214afbf45f8acf65e7a0b6c))

## [0.3.2](https://github.com/danieleades/sphinx-graph/compare/v0.3.1...v0.3.2) (2025-11-24)


### Bug Fixes

* trigger release ([f60391a](https://github.com/danieleades/sphinx-graph/commit/f60391a8ba23df015990838215fea9e2a05d59f1))

## [0.3.1](https://github.com/danieleades/sphinx-graph/compare/v0.3.0...v0.3.1) (2025-11-23)


### Bug Fixes

* **deps:** update dependency rustworkx to ~=0.17.1 ([#225](https://github.com/danieleades/sphinx-graph/issues/225)) ([1dabab3](https://github.com/danieleades/sphinx-graph/commit/1dabab30c19d42462407d7d08e94baac66e76096))

## [0.3.0](https://github.com/danieleades/sphinx-graph/compare/v0.2.4...v0.3.0) (2025-08-10)


### Features

* optionally enforce that vertices must have at least one parent ([#181](https://github.com/danieleades/sphinx-graph/issues/181)) ([15bc43f](https://github.com/danieleades/sphinx-graph/commit/15bc43f3b70d11fd5713e669d8427f6f2bf42f7f))


### Bug Fixes

* **ci:** update pre-commit autoupdate script ([#198](https://github.com/danieleades/sphinx-graph/issues/198)) ([de5a7d4](https://github.com/danieleades/sphinx-graph/commit/de5a7d4f1562401a724cf8326f233a35480cdd42))
* repair lockfile ([#199](https://github.com/danieleades/sphinx-graph/issues/199)) ([5ad63b9](https://github.com/danieleades/sphinx-graph/commit/5ad63b9e0c0ba8c8ac73449812f75fd315725488))

## [0.2.4](https://github.com/danieleades/sphinx-graph/compare/v0.2.3...v0.2.4) (2024-09-14)

### Documentation

* improve entry point ([#175](https://github.com/danieleades/sphinx-graph/issues/175)) ([67a1955](https://github.com/danieleades/sphinx-graph/commit/67a19556dab563714660a5bee25c95dd84be93f5))
* remove stale references to Poetry ([#170](https://github.com/danieleades/sphinx-graph/issues/170)) ([3767fec](https://github.com/danieleades/sphinx-graph/commit/3767fec2c9b29c63fc7a72e3d6c5c525f82e01f3))
