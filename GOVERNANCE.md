# Governance

This is a small, open project. These rules keep it trustworthy as more people contribute.

## Roles

- **Stewards** set the project's direction, review suggestions, merge changes and publish releases. They are the `stewards` team in the [Open Housing organisation](https://github.com/openhousing-uk) on GitHub. Where this document says "maintainers", it means the stewards.
- **Contributors** are anyone who suggests, discusses or edits. Regular contributors can join the `contributors` team, which lets them label and tidy issues.
- **Organisation owners** manage the GitHub organisation itself: its members, teams and settings. There should always be at least two, so the project never depends on one person.

The project was started by Richard Sage, who was its first steward and organisation owner.

## Stewards

Stewards should come from across the sector: housing associations and councils, residents and tenant groups, suppliers, and people with specialist knowledge such as regulation, data or accessibility. No single organisation should make up most of the stewards.

To become a steward, contribute for a while, then ask, or be invited by an existing steward. The stewards agree new stewards between them. Stewards who are no longer active for six months are thanked and moved to an emeritus list, and can come back at any time.

Stewards can look after particular parts of the project, such as one layer. `.github/CODEOWNERS` records who reviews what.

## How decisions are made

| Change | How it's decided |
|---|---|
| Typos, wording, descriptions, references | Any maintainer can merge |
| New, renamed or moved activities or requests | Merged after at least one review, open for comment for 7 days |
| New, merged or removed functions or services | Open for comment for at least 14 days, with a short rationale |
| Changes to function areas, domains, service groups or interaction patterns | Proposed in Discussions first, open for at least 30 days, then decided by the maintainers |

Maintainers aim for consensus. When views differ, the deciding question is: *does this reflect how most housing providers actually work, and how residents actually see them, and does it make the model more useful to the sector?* Decisions are explained in the issue or pull request.

## Versions and releases

The model uses [semantic versioning](https://semver.org/):

- **Patch** (0.1.**1**): wording, descriptions and references only
- **Minor** (0.**2**.0): activities, functions, requests or services added, moved or retired
- **Major** (**1**.0.0): changes to function areas, domains, service groups or patterns, or to the file format

Each release updates `version` in `model/meta.yaml`, adds an entry to `CHANGELOG.md`, and is published as a GitHub release with the CSV and JSON attached. Version 1.0.0 should mark the point where the model has had broad review from people across the sector.

## Optional layers

Layers (in `layers/`) are points of view on top of the model, such as AI impact. They:
- never change the model's structure, names or codes
- have their own version, which doesn't change the model's version
- must state their basis, sources and caveats in `layer.yaml`
- are off by default in the atlas

Changes to an existing layer follow the same review times as changes to activities. A new layer is proposed in Discussions first.

## Independence

The model is vendor-neutral. Suggestions that promote a specific product, supplier or consultancy method won't be accepted. Optional layers that map products or methods to the model can live in separate repositories that reference its codes.

## Protecting the main branch

Every change reaches `main` through a pull request that:
- is approved by at least one steward, who isn't its author
- passes the automatic checks (the **validate** workflow, which checks the model and the site's accessibility)

Nobody can force-push to `main`. Organisation owners can bypass these rules in an emergency, such as to fix a broken site, and should say why in the pull request.

## Accounts and the domain

| What | Who holds it |
|---|---|
| The GitHub organisation [openhousing-uk](https://github.com/openhousing-uk) | The organisation owners |
| The domain `openhousing.org.uk` | Registered by Richard Sage, on the project's behalf |

The domain is held for the project, not for any person. Whoever holds it keeps it renewed, and will transfer it to another steward, or to a body that takes the project on, if they step back.
