# License scope

AgentBay Ultimate List is sourced and maintained by [AgentBay](https://agentbay.io/). Its catalogue, original documentation, generated browsing pages, JSON/CSV exports and maintenance tooling are licensed under the [MIT License](LICENSE), to the extent the contributors hold the relevant rights.

You may use, copy, modify, distribute and sell covered material under the MIT terms. Retain the copyright and permission notice in copies or substantial portions. Linking back to AgentBay is welcome; there is no attribution requirement beyond the MIT terms.

## Listed software and skill instructions

The repository's MIT license does not relicense a listed project, skill, hosted product, trademark or publisher material. Linked software and instructions remain under their upstream licenses. The `license` and `license_scope` fields describe a listed source, not this catalogue. An empty license value means unknown; it does not mean MIT or unrestricted use.

Most listings link to upstream skills. The maintained AgentBay adaptations under `skills/agentbay-fboss-*/` and `skills/agentbay-openzl-benchmark-scenarios/` bundle adapted instructions and local helpers under their own retained upstream licenses and attribution notices. Before copying or running a skill, review that source's license, prerequisites and instructions. Neither an Official source label nor a public GitHub repository establishes permission to redistribute everything it contains.

## Catalogue-wide review (November 22, 2026)

The [dated review](data/catalogue-license-review-2026-11-22.json) covers every
accepted listing at its recorded base revision. Retained listings have
source-bound published terms; exclusions in `data/curation.json` prevent a later
import from silently restoring entries whose usable grant or scope was not
verified. An exclusion does not establish that a publisher offers no licence.
Historical source-restoration and addition reviews remain dated evidence, not
current acceptance decisions.

Clear restricted terms remain listed, including noncommercial, purchaser-only,
service-only and limited integration grants. Read `license_scope` and the linked
publisher terms before use. `LicenseRef-*` values are local identifiers for those
publisher texts or modified/split licences; they do not create permissions or
imply a standard open-source licence. Service access, subscription eligibility,
third-party assets, trademarks and runtime compatibility are separate questions.
The review records exact source commits and licence Git blobs; future changes
need a fresh review.

## Original summaries

Exported descriptions and use cases are locally authored templates applied to names, types, categories and recognized topic tags. Publisher description and use-case prose are excluded from that generation process. [Summary provenance](provenance/descriptions.json) records the policy, input/output fingerprints and unresolved topics for every retained record.

These metadata summaries describe the list's classification; they do not independently verify a project's capabilities, compatibility, maintenance or security. Names, factual metadata and trademarks retain their applicable rights.

## Contributions

By submitting original contributions for inclusion, you agree they may be distributed under the same MIT license. You retain your copyright; no assignment is requested. Identify third-party material and its permissions in the contribution. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Installed engineering toolkit

The Proof runtime, installed agent skills and workflow templates come from [AI Software Toolkit v2.3.2](https://github.com/ravisingh11/ai-software-toolkit/tree/v2.3.2), copyright (c) 2026 Ravi Singh, under MIT. Its full [license notice](docs/licenses/ai-software-toolkit-MIT.txt) is retained here. `toolkit.lock.json` records the installed source revision and managed-file hashes. Contribution/review guidance is adapted for AgentBay; no third-party provider certification is implied.

The [Meta Ad Reseller Checklist](skills/agentbay-meta-ad-reseller-checklist/SKILL.md) and [Flash Design Grid](skills/agentbay-flash-design-grid/SKILL.md) are AgentBay adaptations with per-package upstream MIT and Apache-2.0 licenses respectively. Each package includes its exact license, attribution and pinned provenance. The [download manifest](downloads/adapted-advisory-manifest.json) records both ZIP hashes.
