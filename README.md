# sase-research-artifacts

`sase-research-artifacts` is an installable Python plugin for
[sase](https://github.com/sase-org/sase) that ships the `research`
artifact-reference provider, the `research-highlights` file-hook provider, the
`#research*` macros, the on-demand `/mermaid_diagrams` skill, and default model/tribe
config for research workflows.
Durable research reports and generated media live in the
[`sase-org/sase--research`](https://github.com/sase-org/sase--research) sidecar; this
plugin supplies the SASE integrations that make those artifacts discoverable and
usable from agent workflows.

## Installation

Requires Python 3.12+, `sase>=0.18.0`, and `sase-core-rs>=0.35.0`. See
[docs/configuration.md](docs/configuration.md#requirements).

```bash
pip install sase-research-artifacts
```

Installing the distribution registers five entry points that sase discovers
automatically; a linked-repo clone alone does not install the package or register its
entry points.

## Entry points

| Group                | Name                      | Target                                                        |
| -------------------- | ------------------------- | ------------------------------------------------------------- |
| `sase_artifact_refs` | `research`                | `sase_research_artifacts.provider:RESEARCH_REF_PROVIDER`      |
| `sase_file_hooks`    | `research-highlights`     | `sase_research_artifacts.provider:RESEARCH_HIGHLIGHTS_HOOK`   |
| `sase_macros`        | `sase_research_artifacts` | `sase_research_artifacts`                                     |
| `sase_xprompts`      | `sase_research_artifacts` | `sase_research_artifacts` (legacy alias)                      |
| `sase_config`        | `sase_research_artifacts` | `sase_research_artifacts`                                     |

## Provider configuration

Point a project's `research` sidecar role at this plugin's ref provider with one line:

```yaml
repos:
  sidecar:
    custom:
      research:
        ref:
          use: sase-research-artifacts@research
```

Wire the file hook the same way, supplying the one field the provider deliberately
leaves unset -- the actual command is local to your machine:

```yaml
file_hooks:
  - use: sase-research-artifacts@research-highlights
    command: render-research-pdf
```

SASE appends the report’s absolute path as the command’s final argument and exports
the project display name in `SASE_FILE_HOOK_PROJECT`, so any local renderer works.

Both `use:` and a fully inline spec normalize to the same effective policy; overriding
individual fields (e.g. `inventory.globs`) deep-merges over the provider's base spec,
with list-valued fields replacing rather than concatenating.

### The `research` ref provider

Schema version 1, kind `research`. Inventory starts with `20*/**/*.md` (every dated
report, including `__cdx`/`__cld`/`__grk`/`__mus`/`__gem` swarm drafts) and excludes generated infographic
companion Markdown such as `*_infographic.md`, narration scripts such as
`*_narration.md`, diagram manifests such as `*.diagrams.md`, and disambiguated binary
pages such as `*.png.md`. Declared frontmatter properties: `create_time` and `updated_time`
(datetime), `status` (enum: `draft`, `review`, `final`, `archived`), `tags` (string
list). The provider also declares its Artifacts pane label, row fields, updated-time
descending sort, status/tags facets, status grouping, and Research-specific empty copy.
Publication links to the VCS permalink and writes a `Referenced By` table back into
cited reports.

### The `research-highlights` file hook

Renders new committed research reports into Highlights PDFs for the Obsidian reading
queue. Restricted to the `research` sidecar, producers `commit`, `sdd`, and
`finalizer`, `ADD` operations only, and path globs `20*/*.md` (month-root reports) and
`20*/*/*.md` (one-level topic-dir Markdown), plus vetoes for `__` drafts, generated
companions, and `!20*/**/*_assets/**` so swarm and solo `_assets` folders never fire
the hook. Distinguishing canonical `<name>/<name>.md` from other topic-dir notes is the
local capture command's job. Also excludes agents matching
`*.{cdx,cld,grk,mus,gem}` (the swarm's own researchers) plus
`__cdx`/`__cld`/`__grk`/`__mus`/`__gem` draft files, both where each researcher commits
them at the month-dir root (`<YYYYMM>/<stem>__<suffix>.md`) and after the lead agent
moves them into `<YYYYMM>/<name>/` -- a Highlights PDF is only wanted for the
consolidated report, not each researcher's draft.
`__final.md` intermediates are excluded by the same draft glob, so only the linker's
`<name>.md` gets a PDF. The agent veto intentionally never lists `final`: the lead
agent publishes `<name>.md` itself on swarms without the linker. A swarm's clan is named
after its bead or gets a bare auto name, so the veto goes by the suffix alone: an agent
you name `foo.cld` yourself gets no Highlights PDF either.
Artifact-copy events are deliberately excluded because detached artifact execution uses
durable content-addressed paths whose basenames may include digest suffixes. A renderer
that names output after the input basename would otherwise see those suffixes.

**The two glob sets differ on purpose.** The ref provider's inventory keeps swarm drafts
because citing a specific researcher's draft with `@research:...` is legitimate; the file
hook excludes them because a Highlights PDF per draft is noise. This is not a porting bug.

`command` is intentionally left unset in the packaged template and marked `required`, so
`use: sase-research-artifacts@research-highlights` without a local `command:` override fails soft with a
diagnostic rather than running someone else's command on your machine.

## Macros

- `#research` -- write research to a new dated file in the `research` artifact repo (`diagrams=true` adds render-checked Mermaid diagrams via `/mermaid_diagrams`).
- `#research/audio` -- narrate a research report as a chaptered MP3 audio edition
  (requires `sase plugin install listen`, or `uv tool install sase-listen`).
- `#research/image` -- generate an infographic from a research file's main points.
- `#research/diagrams` -- propose validated Mermaid diagrams that answer named reader
  questions about a swarm lead's report in a `<stem>.diagrams.md` manifest for
  the swarm linker to place (at most three, or up to five for a complex report; meant
  for the swarm's image segment); draws by the inlined `/mermaid_diagrams` skill guide
  and render-checks under its PDF-mirroring config with the pinned Mermaid CLI first,
  falling back to global `mmdc`; looks at and measures each figure, drops any below
  0.75 fit scale, and proposes nothing if neither CLI form is usable.
- `#research/more` -- extend a research file with further research, filling gaps.
- `#research/prompt` -- research prior art and alternatives for a prompt, then `#research`
  it.
- `#research/plan` -- read one research report, verify its recommendation against the
  target repository, and propose an implementation plan for human review.
- `#research_swarm` -- launch up to five per-provider independent researchers plus an
  always-run lead who consolidates their reports, with optional image, linker, audio,
  and planning agents (up to ten agents total); codex + claude researchers plus the
  lead by default (three agents), grok, muse, and gemini opt-in via `grok=true` /
  `muse=true` / `gemini=true`,
  or five agents with the default set when `image=true` or `diagrams=true` opts into
  the image segment. Under any flag combination (including default and solo runs),
  researchers leave figure creation and polish to the lead, and the lead chooses and
  checks the report's own visuals (reusing strong draft images, saving new image files
  beside the report, or authoring inline diagrams). Companion outputs are separate
  opt-in jobs: `image=true` generates an infographic and implies the linker (which opens
  the report with a research-query summary and embeds the infographic directly above the
  published report's bottom line); `diagrams=true` is off by default even when
  `image=true`, implies the image segment and the linker, and runs `#research/diagrams`
  without the infographic; pass `image=true, diagrams=true` to generate both the
  infographic and proposed Mermaid diagrams. Also supports an optional linker agent via
  `linker=true` (`linker_model`, default `@xlarge`), for example
  `#research_swarm(prompt="A research topic", linker=true)` (optional `tables_to_lists`,
  default `false`, has the linker convert tables into PDF-friendly lists),
  plus an optional audio
  edition agent via `audio=true` (`audio_model`, default `@audio`; `audio_edition`,
  default `brief`), which implies the linker. The image and audio agents are two
  independent lead-dependent media agents that run in parallel: each waits only on
  the lead, and the audio agent narrates the lead's `<name>__final.md` with a
  generated podcast title card, completing with `sase var set audio` even on a
  failed TTS render. The linker preserves every image and Mermaid diagram from the
  lead's report regardless of flags, joins all enabled companion outputs, places any
  accepted Mermaid diagrams from the image agent's companion manifest when
  `diagrams=true`, anchors each placed diagram, and references it with one in-text local
  link. It publishes `<name>.md`
  with a listen card plus `audio:` frontmatter when the render succeeded.
  The audio agent forks the lead to run `#research/audio(edition=<audio_edition>)`
  (requires `sase plugin install listen`, or `uv tool install sase-listen`).
  Newly authored narration defaults to `brief`; edition selection never enables audio
  by itself. An optional planning agent via `plan=true` reads the lead's registered
  report with `#research/plan` and proposes a plan through the human-reviewed plan gate;
  `plan_model` defaults to `@xlarge`. It waits only on the lead, never implies the linker,
  and never delays publication. When `bead_id` binds a bead, the planner owns it instead
  of the lead: an approved plan delivers the bead, and a published report never closes
  it. The planner is the only member that does not use the
  swarm's `w=0.25` queue weight; it uses the default weight `1.0` because the plan gate
  can continue into a coder session. A provider that is hard-disabled drops its researcher even when requested; a
  soft-disabled provider still runs its researcher (soft disables never refuse
  explicit model launches). Optional `wait` names agent(s) researchers should wait on
  before starting; quote the value when listing several (`wait="a,b"`). Research, lead,
  image, linker, and audio segments author `%q(1.5x, w=0.25)` by default: a `0.25` weight against a capacity
  budget of 1.5 times this machine's effective `max_running_agents` budget.
  `runners` is an optional positive-integer capacity budget with no default; when
  supplied, it replaces the `1.5x` multiplier with an absolute budget on every
  launched agent. SASE rejects an authored budget of `0`. Optional
  `priority` is an integer with no default override: a supplied value applies to every
  launched agent (lower values start first); omission uses SASE's implicit queue
  priority. Optional `codex_model`, `claude_model`, `grok_model`, `muse_model`,
  `gemini_model`,
  `lead_model`, `image_model`, `linker_model`, `audio_model`, and `plan_model` choose the
  `.cdx`, `.cld`, `.grk`, `.mus`, `.gem`, `.final`, `.image`, `.linker`, `.audio`, and
  `.plan` agent models (`audio_edition`,
  default `brief`, chooses the narration edition),
  defaulting to `codex/gpt-6.3-astra@xhigh`, `claude/opus@xhigh`, `grok/grok-4.7@xhigh`,
  `muse/muse-spark-1.3-contributor@xhigh` (carries SASE's `warn` advisory),
  `agy/gemini-4-neon-xhigh` (no `@effort` suffix; SASE's `agy` adapter rejects explicit effort),
  `@xlarge`, the `image` alias, `@xlarge`, the `audio` alias, and `@xlarge`.
  Example: `#research_swarm(codex_model=@codex, claude_model=@opus,
  lead_model=@xlarge): compare approaches`.
  Image example (infographic only):
  `#research_swarm(prompt="A research topic", image=true)`.
  Diagrams-only example:
  `#research_swarm(prompt="A research topic", diagrams=true)`.
  Combined infographic and diagrams example:
  `#research_swarm(prompt="A research topic", image=true, diagrams=true)`.
  Audio examples (brief by default):
  `#research_swarm(prompt="A research topic", audio=true)`.
  `#research_swarm(prompt="A research topic", audio=true, audio_edition=full)`.
  Planning example: `#research_swarm(prompt="A research topic", plan=true)`.
  Direct override: `#research/audio(edition=full)`.
  Provider gating needs a host sase that ships the mode-aware `provider_enabled("hard")` /
  `provider_disabled` prompt filters.

## Skill

The shared source is `src/sase_research_artifacts/skills/mermaid_diagrams.md`. SASE
discovers it from the plugin resources as the on-demand `/mermaid_diagrams` skill and
the inline `#skill/mermaid_diagrams` macro. The opt-in `#research/diagrams` pass
inlines the guide once, and `#research(diagrams=true)` loads it on demand. A
same-named home source at `~/sase/skills/mermaid_diagrams.md` overrides the plugin
default through SASE's first-source-wins skill discovery.

The guide's complete render procedure uses a short `TMPDIR`, a locked neutral PDF
config, pinned `@mermaid-js/mermaid-cli@12.0.0` before global `mmdc`, and one retained
CLI choice. It renders SVG and PNG with the same config, measures root SVG dimensions
or `viewBox` against the 652.8 × 892.8 px PDF box, and fails figures below 75% fit.
Render review allows two visual revisions; batch parse repair remains capped at five
rounds.

## Defaults

`default_config.yml` ships the `xxlarge`, `image`, and `audio` model aliases, the `researchers` bucket, and the
`research` tribe display config. By default, `#research_swarm` uses concrete
per-provider models for the codex, claude, grok, muse, and gemini researchers, this plugin's
`image` alias for the opt-in image agent (with `image_model` defaulting to the `image`
alias), this plugin's `audio` alias for the opt-in audio agent (with `audio_model`
defaulting to the `audio` alias), and SASE's built-in `@xlarge` alias for the
lead and linker segments, so the swarm works out of the box on a fresh install. Pass
`lead_model=@xxlarge` to consolidate with an equal Claude Fable / Gemini Carbon pool
(concrete Codex Astra last resort; Carbon needs paid Pro, Ultra, or eligible
Enterprise access). Project or user
config still overrides aliases by normal layer precedence, and callers can override
each researcher role model per invocation.

## Development

```bash
just install-venv    # Install in editable mode with dev deps
just lint       # ruff check + mypy
just fmt        # Auto-format
just test       # pytest (excludes the slow wheel contract test)
just test-wheel # Build a real wheel, install it fresh, verify entry points/resources
just check      # lint + test
```

`just install-venv` and CI both build against coordinated sibling `sase` and `sase-core`
source checkouts so prompt-template changes can exercise the matching host runtime. The
publish workflow also runs a clean wheel-only smoke against exact published SASE and
core floors before uploading this plugin.

## Documentation

- [Architecture](docs/architecture.md)
- [Configuration](docs/configuration.md)
- [Macros](docs/macros.md)

## License

MIT
