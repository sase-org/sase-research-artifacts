# sase-research-artifacts - Agent Instructions

## Overview

Research artifact-reference, file-hook, config, and macro provider plugin for sase.
It integrates the `sase-org/sase--research` sidecar by contributing the `research`
artifact-reference provider, `research-highlights` file hook, default research model
aliases, and `#research*` macros.

## Build & Run

```bash
just install-venv    # Install in editable mode with dev deps
just lint       # ruff check + mypy
just fmt        # Auto-format
just test       # pytest (excludes the slow wheel contract test)
just test-wheel # Build a real wheel, install it fresh, verify entry points/resources
just check      # lint + test
```

## Architecture

- `src/sase_research_artifacts/provider.py` — the `research` artifact-ref provider spec
  (`RESEARCH_REF_PROVIDER`) and the `research-highlights` file-hook provider spec
  (`RESEARCH_HIGHLIGHTS_HOOK`), each a pluggy hookimpl object registered under its own
  `sase_artifact_refs` / `sase_file_hooks` entry point.
- `src/sase_research_artifacts/xprompts/` — the `#research`, `#research/audio`,
  `#research/image`, `#research/diagrams`, `#research/plan`, `#research/more`,
  `#research/prompt`, and `#research_swarm`
  macros; `#research/diagrams` render-checks Mermaid by the shared skill recipe and
  fails open when no usable CLI is available. They are discovered through the `sase_macros`
  entry point (`sase_xprompts` stays registered as a legacy alias; the packaged
  directory keeps its `xprompts/` name).
- `src/sase_research_artifacts/skills/mermaid_diagrams.md` — the plugin skill source,
  discovered as `/mermaid_diagrams` and inlineable as `#skill/mermaid_diagrams`. The
  diagrams image segment expands it once; the lead gets an on-demand pointer whenever
  it may author or carry over Mermaid, regardless of image or diagrams flags, and
  `#research(diagrams=true)` is another on-demand consumer. If the
  skill is not deployed, the lead checks `sase macro show skill/mermaid_diagrams --format raw`
  or the slash form and uses the one this host supports. A same-named
  `~/sase/skills/mermaid_diagrams.md` home source overrides the plugin default. Its
  render recipe uses a short `TMPDIR`, locked neutral PDF settings, pinned CLI-first
  selection with a retained fallback, same-config SVG/PNG output, root-dimension or
  `viewBox` measurement against 652.8 × 892.8 px, a 75% fit floor, two visual revisions,
  and a five-round producer parse cap.
- `src/sase_research_artifacts/default_config.yml` — the `image` default model alias,
  the `researchers` bucket, and the `research` tribe display config, discovered
  through the `sase_config` entry point. The research-swarm researchers default to
  concrete per-provider models and the lead defaults to SASE's built-in `@xlarge`
  alias; the optional linker agent, like the lead, defaults to SASE's built-in
  `@xlarge` alias. Provider gating uses the mode-aware `provider_enabled("hard")` /
  `provider_disabled` prompt filters shipped in sase 0.18.0.
- Depends on `sase>=0.18.0` and `sase-core-rs>=0.35.0`; the `sase` floor is
  the first published release with weighted queue support, the `sase.macro`
  APIs, and those mode-aware provider filters.
  The core requirement is floor-only: sase owns the core ceiling, and this
  plugin only raises the floor when it needs newer core capabilities.

## Code Conventions

- Absolute imports: `from sase_research_artifacts.provider import RESEARCH_REF_PROVIDER`
- Target Python 3.12+
- Follow ruff rules matching sase core
- Register a hookimpl object under exactly one of `sase_artifact_refs` /
  `sase_file_hooks` even if a class implements both hookspec methods — the registry
  calls both hooks on every discovered plugin regardless of which group found it, so
  dual-registration double-collects specs.

## sase tool runs

Agents run `sase tool run check` here, not bare `just check`: `check` is
guarded and a raw agent invocation is refused with the wrapped and bypass
forms. To run raw on purpose: `SASE_TOOL_BYPASS='<why>' just check`.
