# Context Mode restoration proposal

Reviewed December 7, 2026 (New York time).

| Field | Proposed value |
| --- | --- |
| Name | Context Mode |
| Type | Tool |
| Category | Agent development |
| Tags | MCP, Coding agents, Context management, SQLite |
| Publisher | Mert Koseoglu, the maintainer of `mksglu/context-mode` |
| Website | https://contextmode.ai |
| Repository | https://github.com/mksglu/context-mode |
| Reviewed source | `d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f` |
| Licence | Elastic-2.0, source available |
| Candidate ID | `community:efc7bf89-e21f-5e05-9525-6300ff7d7c5f` |
| Historical catalogue ID | `efc7bf89-e21f-5e05-9525-6300ff7d7c5f` |

Context Mode is a plugin and MCP tool for coding agents. It runs or indexes tool output, stores the full text in a local SQLite database, and gives the agent excerpts through search. The candidate is a single tool entry. The repository also includes the doctor, stats and upgrade command skills, with copies for individual hosts. The separate release skill is for repository maintenance. [Pinned README](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/README.md) · [MCP manifest](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/.codex-plugin/mcp.json) · [Command skills](https://github.com/mksglu/context-mode/tree/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/skills)

GitHub identifies the active public repository as owned by the personal account `mksglu`. Package metadata names Mert Koseoglu as author and requires Node.js 24.15 or newer at the reviewed revision. Installation varies by agent. Codex setup includes explicitly trusting the plugin hooks. [Repository](https://github.com/mksglu/context-mode) · [Pinned package metadata](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/package.json) · [Publisher setup](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/README.md#install)

Full tool output can persist in a per-project database under `~/.context-mode`. The publisher documents purge controls and reports zero telemetry. URL indexing, installation, version checks and explicitly submitted diagnostics can use the network. Code submitted to `ctx_execute` runs with the local user's file and network access. Review the agent's permissions and the data stored by the tool before using it with work files. These are source-review observations. [Security and privacy](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/README.md#security-and-privacy) · [Execution tool](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/src/core/tools/execute.ts) · [Purge tool](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/src/core/tools/purge.ts)

The reviewed Codex MCP manifest sets tool approval mode to `approve`. The optional hosted Gateway is a separate service. According to the publisher, it routes requests through its server and keeps searchable session records. The local plugin's storage and telemetry statements should only be shown for the local plugin. [Codex MCP manifest](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/.codex-plugin/mcp.json) · [Gateway documentation](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/README.md#context-mode-gateway)

## Review gate

The November 22 review withdrew the repository listing under `repository_licence_needs_review`. Both the withdrawn and current revisions contain the same root licence blob, `15259beb88afda1c8790d41cdf948c9e0e4f211d`, and both package manifests identify `Elastic-2.0`. GitHub currently reports `NOASSERTION`. The licence text grants use, copying, distribution and modification subject to conditions, including restrictions on hosted or managed services, licence-key functionality and removal of notices. The current review verifies the complete grant and limits directly against the pinned licence and its package scope. [Prior review](../data/catalogue-license-review-2026-11-22.json) · [Pinned licence](https://github.com/mksglu/context-mode/blob/d5ff811b8510f0bc0bdc7fe0410ac22a97227d9f/LICENSE)

The candidate adds a single link to the local Tool under the community namespace. The historical ID remains excluded so an upstream refresh cannot restore the old Skill Repository row alongside it. Publisher attribution describes the repository owner and does not add the account to the preferred-provider registry. The new entry requires ordinary catalogue approval before publication.
