# Changelog

## [1.1.0](https://github.com/ailuracollective/standards/compare/v1.0.0...v1.1.0) (2026-12-18)


### Features

* add adoption manifest and sync tooling ([6239b1f](https://github.com/ailuracollective/standards/commit/6239b1f70dceb4e7fc3f4130d83d5fdcf2adab97))
* consolidate shared standard and sync labels from files ([#53](https://github.com/ailuracollective/standards/issues/53)) ([55ee2db](https://github.com/ailuracollective/standards/commit/55ee2db99a251210e6771de540984e21bfa6c626))
* define standards adoption manifest and minimal lockfile ([#45](https://github.com/ailuracollective/standards/issues/45)) ([58c7f4b](https://github.com/ailuracollective/standards/commit/58c7f4bf8ed4aaac74ccae0611fa871a33120019))
* install the standard without GitHub Actions ([#57](https://github.com/ailuracollective/standards/issues/57)) ([a99dc26](https://github.com/ailuracollective/standards/commit/a99dc26b670efa83abbbe6888f512025fc78ee7a))


### Bug Fixes

* emit JSON from the label merge ([674d2e7](https://github.com/ailuracollective/standards/commit/674d2e7f2a9d1bd14b86e29dc6ba69ad921370e4))
* remove internal contract references from agent skills ([17e058d](https://github.com/ailuracollective/standards/commit/17e058dee27614d4c9b605dca456624fe9148fc1))

## [1.0.0](https://github.com/ailuracollective/standards/releases/tag/v1.0.0) (2026-12-03)


### ⚠ BREAKING CHANGES

* fifteen labels leave the shared manifest. A copy still carrying them is no longer an exact copy, and the unused ones belong in a customization record if they are kept.
* every consuming repository's labels.yml, template labels, policy inputs, and remote label names must move to the `:` separator.

### Features

* adopt ai and priority as core label families ([874dddb](https://github.com/ailuracollective/standards/commit/874dddb27df9475fd0ac9e39db70c0d6cbc31318))
* mark core label descriptions with the [Ailura] prefix ([8c93084](https://github.com/ailuracollective/standards/commit/8c930849f203a30dafbfdc7b2f16a806f8a91623))
* ship the agent handoff prompt that finishes an adoption
* standardize issue complexity classification ([#39](https://github.com/ailuracollective/standards/issues/39)) ([07aebe5](https://github.com/ailuracollective/standards/commit/07aebe56724bf95438e869bb6d24fad7d740ec97))
* use ":" as the label family separator ([ef194ce](https://github.com/ailuracollective/standards/commit/ef194ce7898eeb70883515e2794b07275aa5ea76))


### Code Refactoring

* drop 15 labels that no mechanism or rule consumes ([1418f9e](https://github.com/ailuracollective/standards/commit/1418f9ec6aa141c43a574cb1f9d6c9acaf877f58))

## 0.5.0 (2026-10-08)


### Features

* configure CodeRabbit advisory reviews ([#29](https://github.com/ailuracollective/standards/issues/29)) ([85882a0](https://github.com/ailuracollective/standards/commit/85882a04ebfab7cdb2976d2cb1ea8eb63d69de26))

## 0.4.0 (2026-10-08)


### Features

* add canonical issue and PR contract with drift detection ([#26](https://github.com/ailuracollective/standards/issues/26)) ([77e22cf](https://github.com/ailuracollective/standards/commit/77e22cf912f66905ebc7aa5a02b2180fd0b0077b))

## 0.3.0 (2026-10-08)


### Features

* add the repository AGENTS.md template ([#19](https://github.com/ailuracollective/standards/issues/19)) ([ff1d0bc](https://github.com/ailuracollective/standards/commit/ff1d0bcd37eee88d78a6e3d8b647ca7b91ae485c))

## 0.2.0 (2026-10-05)


### Features

* a policy and a schema for customizing the standard ([#14](https://github.com/ailuracollective/standards/issues/14)) ([388011b](https://github.com/ailuracollective/standards/commit/388011be514c14c1a2e1d265302536ebb55e6e83)), closes [#13](https://github.com/ailuracollective/standards/issues/13)
* add CODEOWNERS and document what actually enforces it ([b8d5b59](https://github.com/ailuracollective/standards/commit/b8d5b5903d0b0821d8df735884fb8f8daa3cd904))
* add the 12 pull request templates the body-structure gate resolves against ([48ca581](https://github.com/ailuracollective/standards/commit/48ca58120822a7d9115385b3ce480eea7ab4ec4b))
* publish GitHub issue standard, label set, and 7 issue templates ([4a85b34](https://github.com/ailuracollective/standards/commit/4a85b34ddc409e5ff88d6e97076c16ddd6309c57))


### Bug Fixes

* apply existing labels in all seven templates, add the full projection ([#5](https://github.com/ailuracollective/standards/issues/5)) ([c600d7a](https://github.com/ailuracollective/standards/commit/c600d7aafe7b29515c905229f49ce40b098360ff)), closes [#4](https://github.com/ailuracollective/standards/issues/4)
* correct the sync model, which described the consumers backwards ([9b4fead](https://github.com/ailuracollective/standards/commit/9b4fead6b54f9eba34a7af6bce40fac1903de19c))
* record how branch protection actually applies, and what stayed unverified ([480f470](https://github.com/ailuracollective/standards/commit/480f470b4592228fc9e628a9a7320d1d909331e0))
* use '*' rather than '/**' so CODEOWNERS actually resolves an owner ([d883a58](https://github.com/ailuracollective/standards/commit/d883a585422f7caf104b122494543cbd7c6a4b3f))
