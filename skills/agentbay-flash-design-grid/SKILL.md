---
name: agentbay-flash-design-grid
description: Compare distinct design options side by side in chat and revise selected variants.
license: Apache-2.0
---

# Flash Design Grid

AgentBay adaptation of [Google LLC upstream](https://github.com/GoogleCloudPlatform/devrel-demos/blob/9ac3f9ba1778fa31a191af0407ffde10ef5b01df/agents/flash-design-grid/SKILL.md). Independently maintained by AgentBay.

Use only when the user explicitly requests a design comparison, multiple design options side by side, or a design grid. Ordinary design tasks do not activate this workflow.

1. Establish the goal, audience, constraints and comparison criteria. If the requested comparison is clear, start with three directions or the number requested.
2. Give each direction a stable label (A, B, C). Compare layout, visual hierarchy, typography, color, accessibility and the main trade-off in a compact table. Change meaningful design choices between variants and keep the task constraints consistent.
3. Ask which labels to keep or revise. Preserve kept options. Revise the selected options using their existing labels and summarize the changes.
4. If explicitly requested, show optional self-contained static HTML or SVG as a code block in chat. Use inline styles and local shapes or text. Exclude scripts, event handlers, executable content, remote assets and outbound requests.

Keep every step in chat. Do not call tools or external APIs, delegate, install anything, run a shell or server, create or replace files, or suggest execution.

**High upstream risk.** Broad design requests can start parallel agents and write or replace generated files. Optional standalone Gemini mode sends prompts to an external API and can incur usage charges. This adaptation stays in chat and includes no automation or runtime.
