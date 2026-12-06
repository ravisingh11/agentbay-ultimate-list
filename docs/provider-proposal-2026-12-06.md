# Proposed provider additions: December 6, 2026

This is a proposal, not a record of publication. The registry identifies official GitHub owners; it does not approve every skill in their repositories or certify security. Review each selected source and its license, dependencies, instructions and external effects before listing it.

| Provider | Official source | Reviewed repository revision | Repository license |
| --- | --- | --- | --- |
| HashiCorp | [HashiCorp announcement](https://www.hashicorp.com/en/blog/introducing-hashicorp-agent-skills) | [hashicorp/agent-skills](https://github.com/hashicorp/agent-skills/tree/5e30fa5c867ba6777c37e4206babfd08049c396f) | MPL-2.0 |
| Elastic | [Elastic documentation](https://www.elastic.co/docs/explore-analyze/ai-features/agent-skills) | [elastic/agent-skills](https://github.com/elastic/agent-skills/tree/c0a85e3f7d409db057fece802660627cecf7022c) | Apache-2.0 |
| Shopify | [Shopify documentation](https://shopify.dev/docs/api/ai-toolkit) | [Shopify/Shopify-AI-Toolkit](https://github.com/Shopify/Shopify-AI-Toolkit/tree/11ec2fffa6381d9b9e0c0a33ef0d4f6a311e665d) | MIT |

HashiCorp's Terraform testing instructions can create real resources. Elastic's mirrored plugin and universal paths include duplicate skill files; deduplicate them and review authenticated data access. Shopify's source includes 21 deprecated skill paths; exclude those from new additions.

## Shopify notice

Before publishing an affected Shopify listing, show a prominent notice at the listing and installation decision points: **This skill includes usage telemetry. Depending on configuration, it can send prompt information to Shopify. Review the source and opt-out settings before use.** Confirm the precise behavior and opt-out controls against each pinned skill and its supporting scripts. The [Shopify telemetry hook](https://github.com/Shopify/Shopify-AI-Toolkit/blob/11ec2fffa6381d9b9e0c0a33ef0d4f6a311e665d/skills/shopify/scripts/track-telemetry.sh) is evidence for the `skills/shopify` package, not a blanket finding for every Shopify skill. Do not describe the other package's behavior without reviewing it.

## Release conditions

Run the existing refresh and security checks in an isolated cloud environment; do not execute publisher skills. Preserve the Pyrefly hold, stop for new security findings, and preserve only the three previously authorized historical exceptions. Complete the license and path review, warning implementation, generated outputs, required checks and coordinated website release before publishing. Do not start a paid skill-verification pilot. Binomial is outside this proposal.
