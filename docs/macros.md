# Macros

## `#research` -- Write Research to a Dated File

Opens the research repo with `sase repo open research` at agent run time, then writes
the current research to a new markdown file under the printed checkout's
`$(date +%Y%m)/` directory.

### Input

| Name            | Type | Description                                                                 |
| --------------- | ---- | --------------------------------------------------------------------------- |
| `report_target` | path | Optional month-relative markdown path to write exactly                      |
| `suffix`        | word | Optional filename suffix requiring `<stem>__<suffix>.md` when used by itself |
| `diagrams`      | bool | Default `false`. When `true`, adds render-checked Mermaid diagrams to the report via the `/mermaid_diagrams` skill |

When both are supplied, `report_target` wins and names the report file exactly.

After a successful write, `#research` registers the report as a durable snapshot with
`sase artifact create -p "<absolute-report-path>" -l "research:<repo-relative-report-path>"`
(no `--move`). This is the producer contract `#research_swarm`'s lead consumes through
the runtime `wait.artifacts` namespace instead of reading transcripts.

### Diagrams

With `#research(diagrams=true)`, the writing agent loads the on-demand
`/mermaid_diagrams` skill before drafting any figure (falling back to
`sase macro show skill/mermaid_diagrams --format raw`, or the `/mermaid_diagrams`
form, when the skill is not deployed) and adds at least one useful diagram,
usually one to three and never more than five. Each figure goes directly after
the paragraph or list whose question it answers, followed by its one-sentence
caption as one italic line. Render scratch files stay outside the research
checkout; each fence in the report is byte-identical to the source that passed
the skill's render check. Diagrams finish before registration so the snapshot
includes them, and diagram trouble never blocks the report: with no usable
Mermaid CLI the agent registers without figures and says so. Example:
`#research(diagrams=true)`. Note that `#research_swarm` never forwards this
input; the swarm's own `diagrams=true` runs `#research/diagrams` plus the
linker instead.

## `#research/image` -- Generate an Infographic

Generates an infographic illustrating a research markdown file's main points, writing
`<stem>_infographic.png` alongside the source file, where `<stem>` is the source
file's stem with any trailing `__final` removed (so `topic__final.md` becomes
`topic_infographic.png`). Standalone `#research/image` stays PNG-only and never
produces diagrams.

## `#research/diagrams` -- Propose Mermaid Diagrams

Names the reader question each figure answers, then proposes the figures that
help a reader understand a swarm lead's research report, drawing and validating them
into one companion manifest for the swarm linker to place. It takes no inputs and is
meant for the swarm's image segment, where it runs after `#research/image` and reads the
lead's report from the registered lead entry. The agent never edits the report and never
publishes; the linker is the only publisher.

The infographic is the overview; its panels are candidate hints, not the frame. The
agent writes a candidate list first (one entry per report `##` section, plus each
infographic panel when one exists; with no infographic, one entry per report section
that describes a mechanism), recording each candidate's reader question, source
passages, and fitting diagram type. It then proposes every passing candidate, best
first: at most three diagrams for most reports, and up to five for a complex report
that explains four or more distinct mechanisms in separate `##` sections. Each fourth
or fifth diagram must answer a reader question that no higher-ranked proposal covers
and must anchor in a `##` section that holds no other proposal. Five is a ceiling, not
a target. A candidate passes when it answers a named reader question faster than
prose, it shows order, branching, state, ownership, or before versus after, every box,
arrow, and label restates the report, and it does not repeat an image or diagram already
in the report, a table, or a short list that already shows every step. Zero is right when no
reader question survives, which is a success for surveys. Never reach zero just
because the infographic already covers a topic.

### Manifest

The manifest is `<YYYYMM>/<name>/<stem>.diagrams.md` in the research checkout, beside
the lead's report, where `<stem>` follows the `#research/image` stem rule (`topic__final.md`
becomes `topic.diagrams.md`). It is written only when at least one diagram passed
validation, and without overwrite: on a collision the agent stops diagram work and
reports it. It is not a report. Metadata lives in the body, never in frontmatter (because
`sase artifact read` strips frontmatter), and it carries no local paths or `file:` refs
because the research repo is public. The `.diagrams.md` suffix keeps it out of the
`@research` inventory and the Highlights hook.

````markdown
# Diagram proposals: <report title>

Proposals for the swarm linker, not a report. Each diagram restates only what the source
report says.

```yaml
source: research:<YYYYMM>/<name>/<name>__final.md
producer: <clan>.image
check: "mmdc 12.0.0 with the PDF-mirroring config rendered 1 of 1 Mermaid diagrams"
```

## publication-order

```yaml
anchor: |-
  the linker publishes the canonical report only after every companion finishes.
question: |-
  When does the linker publish?
illustrates: |-
  The linker waits for every companion agent because the PDF hook fires once, on the
  ADD of name.md.
caption: The linker publishes once, after the lead and image agents finish.
review: "360x438 px, fit 100%; question and visual checks passed; 0 revisions"
```

```mermaid
---
title: "When does the linker publish?"
---
flowchart TD
  LEAD["`**Lead report**<br/>Consolidated findings`"]
  IMAGE["`**Image agent**<br/>Infographic and diagrams`"]
  LINK["`**Linker**<br/>Publishes once`"]
  HOOK["`**name.md ADD**<br/>Fires the PDF hook`"]
  LEAD --> LINK
  IMAGE --> LINK
  LINK --> HOOK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class LEAD focus
  class IMAGE focus
  class LINK outcome
  class HOOK outcome
```
````

Each `## <id>` is a unique slug of lowercase letters, digits, and hyphens; the linker
publishes the diagram under the anchor `figure-<id>`. `anchor` occurs exactly once in
the report and is never a heading, table row, code block, or existing Mermaid fence;
`question` is the reader question the figure answers; `illustrates` is the linker's
fidelity check and semantic fallback locator, and also seeds the in-text reference
sentence; `caption` is the takeaway assertion (at most about 25 words) and becomes one
italic line under the figure; `review` is the image agent's audit note (measured size,
fit scale, and revision rounds), which the linker never copies into the report. The
`mermaid` fence is byte-identical to the source that passed validation.

### Validation

The agent draws every figure by the inlined `/mermaid_diagrams` skill guide
(`#skill/mermaid_diagrams`), which governs candidate typing, standalone labels, the
tested palette, and the render, look, and revise loop (at most two look rounds, then
the figure is dropped).

Put every diagram in scratch Markdown with a short paragraph before each one. Follow
the shared skill's render recipe to create the short `TMPDIR`, write the PDF-mirroring
config, smoke-test the pinned CLI before global `mmdc`, retry a browser sandbox-start
failure once, and retain the selected command and flags. Record the CLI version.

```sh
<mmdc> -c <scratch>/pdf.json -i <scratch>/check.md -o <scratch>/check_render.md
```

The check passes only on exit 0, `Found N mermaid charts in Markdown input`, and N
rendered SVGs. `mmdc` reports the first parse error; fix, simplify, or drop it and rerun,
with a five-round cap (parse-fix rounds are distinct from the guide's two visual
revision rounds). Measure each rendered SVG with the guide's command and fail any
figure below 0.75 fit scale: revise it within those two visual rounds or drop it. Aim
for a soft natural-size target of 650 × 700 px and keep every figure above the 75% fit
floor. With no usable Mermaid CLI, propose nothing.

### Status variable and artifact label

When a manifest exists it is registered with
`sase artifact create -p "<abs-path>" -l "diagrams:<YYYYMM>/<name>/<stem>.diagrams.md"`
(no `--move`). The `diagrams:` label keeps it out of every `research:`-filtered listing
while letting the linker filter for it exactly.

The agent always sets the `diagrams` variable, including when it proposes nothing; a
missing variable means unknown or failed, never "considered and declined". It carries no
Mermaid bodies:

```json
{"status": "ready", "count": 2, "considered": 4, "manifest": "<YYYYMM>/<name>/<stem>.diagrams.md", "source_ref": "<lead ref>"}
{"status": "none", "count": 0, "considered": 3, "reason": "Survey of five naming options; the three panels compare options and hide no flow."}
{"status": "failed", "count": 0, "reason": "Mermaid CLI (mmdc) unavailable on this host"}
```

On `ready` and `none`, `considered` is how many candidates the agent judged.
`failed` may omit it. A `none` reason names the candidates and why each one failed. The
final response lists every candidate with its reader question and verdict: proposed,
rejected with a reason, or over the cap.

### Fail-open

A diagram failure never fails the agent and never blocks the linker: the agent finishes
normally so the linker can publish, and the infographic and the diagrams fail
independently.

## `#research/audio` -- Narrate an Audio Edition

Narrates a research report as a chaptered MP3 audio edition with a generated
podcast title card. Requires `sase plugin install listen` (preferred) or
`uv tool install sase-listen` as the alternative: the macro drives
the chosen `<listen>` CLI (`guide` to author the script, `lint --source` to check it,
`render --generated-cover --json` to synthesize it) and never depends on it as
a package. The audio agent prefers `sase listen`, then `sase-listen`, then
`uvx sase-listen`, probing each `render --help` for `--generated-cover`.

### Input

| Name      | Type | Default | Description                                              |
| --------- | ---- | ------- | -------------------------------------------------------- |
| `edition` | `sase-research-artifacts@audio_edition` | `brief` | Narration edition: `brief` or `full` (guide-backed authoring choices) |
| `rewrite` | bool | `false` | Rewrite `<stem>_narration.md` even when one already exists |

Newly authored narration defaults to `brief` (about 4 minutes); pass
`#research/audio(edition=full)` for the full edition (about 16 minutes).
Edition selection affects newly authored narration, not whether audio is
enabled.

When invoked with a `@research:` ref the report is read with `sase artifact read`
and that file is the one narrated. When forked from a swarm lead the agent
narrates the report the lead wrote: `<name>__final.md` when the linker runs,
otherwise the lead's `<name>.md`. Do not poll for a later published file. The
narration script is `<stem>_narration.md` next to the report (with `__final`
stripped from the stem, following the `#research/image` stem rule) and carries
`source`, `source_blob`, `date`, `kind: research`, and `edition`. Newly authored
scripts omit `cover`; reused scripts retain their narration and metadata, with
`<listen> render --generated-cover` overriding any existing artwork. An
existing script is reused unless direct `#research/audio(..., rewrite=true)` is
requested. The finished MP3 is registered
with `sase artifact create -p <audio_path> -k file -l "audio:<episode_id>"` and
the agent sets `sase var set audio` from `render --json`. A failed TTS render
sets `audio.ok=false`, registers no artifact, and completes normally.

## `#research/plan` -- Plan a Research Report's Recommendation

Proposes an implementation plan from one research report for human review. Use an
explicit report reference:

```text
@research:202612/topic/topic.md #research/plan %m:@xlarge
```

Or wait on a swarm lead, including when the report name is not known yet:

```text
%w:km.final #research/plan %m:@xlarge
```

The macro reads exactly one report with `sase artifact read`, checks the recommendation
against the target repository, turns open questions into plan decisions, and adds a
`research:` frontmatter entry (`ref` and `why`, saying what the plan takes from the
report). If an older SASE prints `research-inert-field`, it falls back to a `links:`
`derives-from` entry instead, and never uses both. The entry is optional lineage: it
removes the entry rather than block the plan when proposal still refuses it, naming the
report's `research:` label in the plan body instead (unless the refusal says the report
is private). If the report recommends not building, it ends with an explanation and
proposes no plan. `#research_swarm(plan=true)` launches this same companion after its
lead finishes.

## `#research/more` -- Extend Existing Research

Extends an existing research markdown file with further research, filling gaps left by
a previous agent, following the research repo's `README.md` conventions when present.

## `#research/prompt` -- Research a Prompt

### Input

| Name     | Type | Description                    |
| -------- | ---- | ------------------------------ |
| `prompt` | text | The prompt or topic to research |

Investigates prior art and alternative solutions for the given prompt, ending with a
recommendation, then hands off to `#research` to write it up.

## `#research_swarm` -- Per-Provider Researchers Plus a Lead

### Input

| Name                    | Type | Default                                 | Description                                              |
| ----------------------- | ---- | --------------------------------------- | -------------------------------------------------------- |
| `prompt`                | text | required                                | Research topic or question for the swarm to investigate  |
| `wait`                  | word | `null`                                  | Optional agent(s) to wait for before the swarm starts    |
| `priority`              | int  | `null`                                  | Optional integer queue priority for every launched agent |
| `runners`               | int  | `null`                                  | Optional positive-integer capacity budget for every agent |
| `codex`                 | bool | `true`                                  | Request the codex researcher                             |
| `claude`                | bool | `true`                                  | Request the claude researcher                            |
| `grok`                  | bool | `false`                                 | Request the grok researcher                              |
| `muse`                  | bool | `false`                                 | Request the muse researcher                              |
| `gemini`                | bool | `false`                                 | Request the gemini (Antigravity) researcher              |
| `codex_model`           | model | `codex/gpt-6.3-astra@xhigh`             | Model for `<clan>.cdx`                                   |
| `claude_model`          | model | `claude/opus@xhigh`                     | Model for `<clan>.cld`                                   |
| `grok_model`            | model | `grok/grok-4.7@xhigh`                   | Model for `<clan>.grk`                                   |
| `muse_model`            | model | `muse/muse-spark-1.3-contributor@xhigh` | Model for `<clan>.mus` (carries SASE's `warn` advisory)  |
| `gemini_model`          | model | `agy/gemini-4-neon-xhigh`               | Model for `<clan>.gem`; no `@effort` suffix              |
| `lead_model`            | model | `@xlarge`                               | Model for `<clan>.final` (`@xxlarge` opts into Fable/Carbon) |
| `image`                 | bool | `false`                                 | Opt into `<clan>.image` for the companion infographic (implies the linker; does not enable `diagrams`) |
| `image_model`           | model | `@image`                                | Model for `<clan>.image`                                 |
| `diagrams`              | bool | `false`                                 | Opt into the separate `#research/diagrams` Mermaid proposal pass (off by default, even when `image=true`; implies `<clan>.image` and the linker) |
| `linker`                | bool | `false`                                 | Opt into `<clan>.linker` (always runs with `image=true`, `diagrams=true`, or `audio=true`) |
| `linker_model`          | model | `@xlarge`                               | Model for `<clan>.linker`                                |
| `tables_to_lists`       | bool | `false`                                 | Linker converts every table into a list for the PDF (linker runs only) |
| `audio`                 | bool | `false`                                 | Opt into `<clan>.audio` (implies the linker)             |
| `audio_model`           | model | `@audio`                                | Model for `<clan>.audio`                                 |
| `audio_edition`         | `sase-research-artifacts@audio_edition` | `brief` | Narration edition for `<clan>.audio` (`brief` or `full`) |
| `plan`                  | bool | `false`                                  | Opt into `<clan>.plan`, which proposes a plan for review, never implies the linker, and owns `bead_id` when one is bound |
| `plan_model`            | model | `@xlarge`                               | Model for `<clan>.plan`; supplying it alone does not launch the planner |
| `bead_id`               | word | `null`                                  | Optional bound bead. When omitted, the clan is `{@1}`, a bare auto name such as `km`, and members use ordinary `%id` names with no forced reuse. When supplied, the clan is the bead ID itself, dots included (`dev-7.2`), every other member uses `%id(!<member>, clan=<clan>)`, and one member binds the bead and declares the clan: `%id(!<clan>.final, bead=<id>)`, or `%id(!<clan>.plan, bead=<id>)` when `plan=true` |

Quote `wait` when passing several comma-separated agents (`wait="a,b"`); an unquoted
comma is parsed as a separate macro argument. `bead_id` is last so positional calls
keep the same order. The clan summary names the swarm or the bound bead and never
inlines the research prompt.

Exactly one member owns a bound bead, and only its delivery path returns and closes it:

| Swarm                       | Bound member | Who returns and closes the bead                                              |
| --------------------------- | ------------ | ---------------------------------------------------------------------------- |
| no planner, no linker       | `.final`     | `.final`, after it registers `<name>.md`                                     |
| no planner, linker          | `.final`     | `.linker`, after it publishes and registers `<name>.md`                      |
| planner, any linker setting | `.plan`      | the approved tale's coder, the epic's land agent, or `.plan` when it proposes no plan |

A return that delivers a report cites its `file:explicit:` ref and `research:` label.
Whenever `bead_id` is supplied, the lead also links its registered report to the bead
with `sase artifact link add bead:<bead_id> derives-from research:<path> "<why>"`
(reporting any failure without failing its task); the planner cites that same path, so
the bead shows one entry. With a planner, the lead and linker still write, publish, and
register their reports, and neither returns or closes the bead, so a published report
never closes a task whose plan is still open. If the report recommends not building,
the planner records a `done` return that cites the report, then closes the bead.

A three-agent macro swarm by default (codex + claude researchers plus the lead), up
to ten launched agents (five researchers, the lead, the image agent, the linker
agent, the audio agent, and the planning agent). Each enabled researcher is rendered from one shared
researcher template. `grok=true` /
`muse=true` / `gemini=true` each add a researcher; `codex=false` (or any provider flag
`false`) drops one; turning all five off leaves exactly the lead running solo. A
provider that is hard-disabled drops its researcher even when its boolean input
is true; a soft-disabled provider still runs its researcher (soft disables never
refuse explicit model launches). When `image=true`, `diagrams=true`, or `audio=true`
opts into those segments, the default set runs five agents, because each implies the
linker; image or diagrams together with audio run six. `diagrams` does not add an
agent: it runs inside the image segment. `plan=true` adds one planning agent to any
combination, without implying the linker or changing the lead's output file.
Optional `wait` gates only the researchers. Optional `priority`
applies to every launched agent when supplied (lower values start first); omission uses
SASE's implicit queue priority. Every non-planner segment carries `%role:researcher`
(as do the single-researcher `#research*` macros), while the planner segment keeps
`%role:planner` via `#research/plan`. With neither `priority` nor `runners`, no segment authors a `%q` directive: each member
has SASE's default weight of 1.0 and waits for room under this machine's effective
`max_running_agents` limit. `runners` has no default; when supplied, every segment
authors `%q(N)`, and the budget `N` replaces that limit for each member. `N` must be a
positive integer. A member starts only while the load already running plus its own unit
fits in `N`, so `runners=1` runs the swarm one member at a time on an otherwise idle
machine, and five researchers need a budget of at least 5 to run together. Explicit
`runners=0` still renders as `%q(0)` on every launched segment, and SASE rejects that
authored value at launch.
The ten model inputs can be supplied independently, for example
`#research_swarm(codex_model=@codex, claude_model=@opus, lead_model=@xlarge): ...`.
Omitting them preserves the defaults below. The lead chooses and checks the report's own visuals under any flag combination
(reusing strong visuals from drafts, saving new image files beside the report, or
authoring inline diagrams). The companion infographic (`image=true`) and separate
Mermaid proposal pass (`diagrams=true`) are independent opt-in jobs on `<clan>.image`,
which uses `image_model` (default `@image`):
`#research_swarm(prompt="A research topic", image=true)` generates only the
infographic, `#research_swarm(prompt="A research topic", diagrams=true)` runs only
`#research/diagrams`, and
`#research_swarm(prompt="A research topic", image=true, diagrams=true)` runs both.
`diagrams` defaults to `false` even when `image=true`.
The opt-in linker segment uses `linker_model` (default `@xlarge`), for example
`#research_swarm(prompt="A research topic", linker=true)` and
`#research_swarm(prompt="A research topic", image=true, tables_to_lists=true)`.
The opt-in audio segment uses `audio_model` (default `@audio`), for example
`#research_swarm(prompt="A research topic", audio=true)`, and `audio_edition`
(default `brief`), for example
`#research_swarm(prompt="A research topic", audio=true, audio_edition=full)`.
A fresh swarm podcast defaults to brief; supplying `audio_edition` alone never
launches the audio agent. Edition selection affects newly authored narration,
not whether audio is enabled.
The opt-in planner uses `plan_model` (default `@xlarge`), for example
`#research_swarm(prompt="A research topic", plan=true)`. Supplying `plan_model` alone
does not launch it. The planner waits only on the lead, reads its registered report
through `#research/plan`, and proposes a plan through the normal human-reviewed plan
gate. It runs beside the image, audio, and linker agents; publication never waits for
plan review. It queues like every other member. The coder of an approved plan is a
`worker`, so SASE's `roles.worker` settings set its weight and capacity.
The `muse-spark-1.3-contributor` default carries SASE's `warn` model advisory
("trains on your data"), which is part of why `muse` defaults off. SASE's `agy`
adapter rejects explicit `@effort` suffixes, so the `gemini_model` default carries
no effort suffix and effort is chosen via the model slug (`-xhigh`/`-high`/`-medium`/`-low`).
The Neon default needs Google AI Pro, Google AI Ultra, or Gemini Enterprise; `agy`
fails the `.gem` run on other accounts. Override `gemini_model` there when needed,
for example `gemini_model=agy/gemini-4-hydrogen-xhigh`.

1. **`<clan>.cdx`** -- the codex researcher (`codex/gpt-6.3-astra@xhigh`), writing a
   self-named descriptive report via `#research(suffix=cdx)`; when supplied, also waits
   on the `wait` argument's agent(s). Rendered only when `codex` is true
   and the provider is not hard-disabled.
2. **`<clan>.cld`** -- the claude researcher (`claude/opus@xhigh`), run independently
   in parallel, writing a self-named descriptive report via `#research(suffix=cld)`;
   when supplied, also waits on the `wait` argument's agent(s). Gated the same way.
3. **`<clan>.grk`** -- the grok researcher (`grok/grok-4.7@xhigh`), opt-in via
   `grok=true`, writing via `#research(suffix=grk)`.
4. **`<clan>.mus`** -- the muse researcher
   (`muse/muse-spark-1.3-contributor@xhigh`), opt-in via `muse=true`, writing via
   `#research(suffix=mus)`.
5. **`<clan>.gem`** -- the gemini (Antigravity) researcher
   (`agy/gemini-4-neon-xhigh`), opt-in via `gemini=true`, writing via
   `#research(suffix=gem)`. The Neon default needs Google AI Pro, Google AI Ultra,
   or Gemini Enterprise; `agy` fails the run on other accounts. Override
   `gemini_model` there when needed (for example
   `gemini_model=agy/gemini-4-hydrogen-xhigh`). SASE's `agy` adapter rejects explicit `@effort`
   suffixes, so effort is chosen through the model slug (`-xhigh`/`-high`/`-medium`/`-low`).
6. **`<clan>.final`** -- the lead researcher (`@xlarge`, or `@xxlarge` to consolidate
   with Claude Fable or Gemini Carbon), waiting on every surviving
   researcher (no waits when none ran, running solo instead), who reads the registered
   reports, does further research, and writes a concise consolidated report with great
   visuals merging every perspective. Under any flag combination (including solo runs),
   the lead chooses the visual form that makes each finding clearest (reusing strong
   visuals, saving new image files beside the report with names starting with the
   report's stem and embedding them with relative links and descriptive alt text, or
   authoring inline diagrams), checks that each visual renders, is legible at report
   size, and matches the evidence, and simplifies or omits any that fail. Individual
   researcher reports move to `<name>__<short>.md` under `<name>/`, preserving each
   report's existing suffix, along with each draft's own linked image files (keeping
   image basenames unchanged so relative links keep resolving, checking links after the
   move including in the consolidated report if reused, and leaving shared or unrelated
   files alone); the consolidated report is `<name>/<name>.md` (or
   `<name>/<name>__final.md` when the linker runs). Carries the clan's tribe/summary
   declaration, except when `bead_id` and `plan=true` move it to the planner.
7. **`<clan>.image`** -- optional; runs when `image=true` or `diagrams=true`.
   Waits on and forks from the lead's segment. Runs `#research/image` when
   `image=true` and/or `#research/diagrams` when `diagrams=true` (opt-in; after the
   infographic brief when both are set, with the lead's registered report listed above
   it), using `image_model` (default `@image`).
8. **`<clan>.linker`** -- optional; runs when `linker=true`, and always when
   `image=true`, `diagrams=true`, or `audio=true`. Waits on the lead (and on the
   image agent whenever that segment runs, and on the audio agent when
   `audio=true`) without forking, finds the lead's `<name>__final.md` through
   `wait.artifacts`, and writes and registers the canonical, well-structured
   `<name>.md`. Regardless of flags, the linker inventories and preserves every image
   (checking local targets and alt text) and Mermaid diagram from the lead's report.
   The file opens with the title, then a short research-query summary
   of the swarm's `prompt`, then the listen card when audio succeeded, then the
   infographic when `image=true`, then the `## Bottom line` / `## Overview`
   section. Proposed diagrams never enter that opening sequence. Restructured sections
   with checked links and in-document jump links follow; when `diagrams=true`, every
   placed proposed diagram is an anchored figure introduced by one linking sentence. By
   default it keeps the lead's tables as tables, and with `tables_to_lists=true` it
   converts each table into a list with one item per row.
9. **`<clan>.audio`** -- optional; when `audio=true`, waits only on the lead and
   never on the linker, running alongside the optional image agent, forks from
   the lead's segment, then runs `#research/audio(edition=<audio_edition>)`
   using `audio_model` (default `@audio`) and `audio_edition` (default `brief`;
   `brief` or `full` are the supported guide-backed authoring choices) with a
   generated podcast title card. `audio=true` implies the linker, which joins
   all enabled outputs and publishes a listen card. Requires
   `sase plugin install listen` (preferred) or `uv tool install sase-listen`.
10. **`<clan>.plan`** -- optional; when `plan=true`, waits only on the lead and runs
    `#research/plan` in a fresh agent. It reads the lead's registered report, verifies
    the recommendation against the target repository, and proposes a plan for human
    review. It never implies or delays the
    image, audio, or linker agents, and publication does not wait for plan review.
    With `bead_id`, it carries the clan's tribe/summary declaration and the bead
    binding instead of the lead, so an approved epic nests under that bead and an
    approved tale's coder inherits it.

The handoff contract: the lead writes `<name>__final.md` (instead of `<name>.md`) when
the linker runs, registers its report whenever the linker, planner, or `bead_id` is set,
and when `bead_id` is set links that registered path to `bead:<bead_id>` with
`derives-from` (reporting any failure without failing its task). The "Do not create
`<name>/<name>.md`" instruction applies only when the linker runs. The linker derives
its output directory from the registered label rather than the current date. It is an
editor, not a researcher: it must not add claims or sources, and it leaves the lead's
report as written when it disagrees with it. With `bead_id` and `plan=true`, registering
and linking its report is the end of the lead's work, and registering `<name>.md` is
the end of the linker's work: the planner owns the bead from there.

Execution matrix (default researchers cdx + cld). `diagrams` defaults to `false` even
when `image=true`; the lead can include its own visuals in any row:

| `audio` | `image` | `diagrams` | `linker` arg | Agents | Lead writes  | Hook-eligible file                               |
| ------- | ------- | ---------- | ------------ | ------ | ------------ | ------------------------------------------------ |
| false   | false   | false      | false        | 3      | `<name>.md`  | lead's `<name>.md`                               |
| false   | false   | false      | true         | 4      | `__final.md` | linker's `<name>.md`                             |
| false   | false   | true       | (implied)    | 5      | `__final.md` | linker's `<name>.md` + proposed diagrams         |
| false   | true    | false      | (implied)    | 5      | `__final.md` | linker's `<name>.md` + infographic               |
| false   | true    | true       | (implied)    | 5      | `__final.md` | linker's `<name>.md` + infographic + diagrams    |
| true    | false   | false      | (implied)    | 5      | `__final.md` | linker's `<name>.md` + listen card               |
| true    | true    | false      | (implied)    | 6      | `__final.md` | linker's `<name>.md` + infographic + listen card |
| true    | true    | true       | (implied)    | 6      | `__final.md` | infographic + proposed diagrams + listen card    |

`image=true`, `diagrams=true`, or `audio=true` implies the linker: only the
linker's `<name>.md` is hook-eligible. Proposed diagrams are placed inside that
file; `<name>.diagrams.md` is a companion manifest, not a hook-eligible report.
The narration script and `<name>.diagrams.md` are excluded from both the
`@research` inventory and the Highlights hook, like the infographic companion
pages. No MP3 enters the public research repo.

Setting `plan=true` adds exactly one agent to any row above. It does not change the
lead's output file or the hook-eligible file. A failed lead leaves the planner waiting;
a planning failure never affects publication. With planning enabled, the clan remains
active through plan review and any tale coder session, so a whole-clan wait includes
implementation. Wait on `.final` for findings or `.linker` for the published report.

### Diagram handoff

When diagrams run (`diagrams=true`), the image agent proposes zero to five validated Mermaid
diagrams in `<name>.diagrams.md` (more than three only for a complex report) and
always sets the `diagrams` variable. The linker reads that variable and the matching
`diagrams:` wait artifact, binds each proposal to the one lead block that contains
its `anchor` *before* restructuring, then inserts accepted fences verbatim after that
block (plus the caption as one italic line). The manifest's `question` and `review`
are the image agent's audit notes: the linker reads them to trust the figure and
never copies them into the report. It omits a diagram whose anchor is
missing or ambiguous, whose `illustrates` point no longer holds, or that would
contradict the surrounding text. The linker places at most five diagrams and omits
any later manifest entry as over the cap. A diagram failure never blocks publication.
The linker lists accepted and omitted IDs in its final response and never writes
"diagrams pending". Each placed diagram is published as a figure: its fence and caption
are wrapped in `<div id="figure-<id>">` with blank lines inside, like the listen card,
which GitHub and the Highlights PDF both treat as the link target. One linker-written
sentence links to it with `[the <topic> diagram](#figure-<id>)`, tells the reader what to
look for, and restates only the manifest's `illustrates` point. An omitted diagram takes
its reference sentence with it.

### Listen card

When `audio=true` and the audio agent completes with `ok: true`, the linker
inserts a listen card directly below the research-query blockquote and above
the infographic (order: frontmatter, `#` title, research query, listen card,
infographic, bottom-line section):

```markdown
<div class="listen">

♫ **Brief audio edition** · 4 min · 3 chapters ·
[Narration script](<name>_narration.md)

</div>
```

and copies these numbers into report frontmatter (no library path, MP3 path,
feed URL, artifact id, or `file:` ref):

```yaml
audio:
  edition: brief
  duration_s: 250.34
  chapter_count: 3
  episode_id: a-listen-link-for-research-reports-d74298
```

Minutes are `max(1, round(duration_s / 60))`; the edition word is capitalized;
`1 chapter` is singular; the chapters segment is dropped when the count is
unknown; the narration-script link is included only when
`<name>_narration.md` exists beside the report.

A failed TTS render completes the audio agent with `audio.ok=false` and no
artifact, so the linker publishes without a card or `audio:` frontmatter and
says so (never "audio pending"). A *crashed* audio agent parks the linker
exactly like a crashed image agent: named waits release only on completion
(SASE posts a "Wait dependency can never self-resolve" notification). Rerun
the named `<clan>.audio` agent or kill the parked linker.
`<name>__final.md` stays in the repo either way. If the image agent completes
without producing a PNG, the linker publishes without it and says so.

The audio agent's `sase var set audio` is keyed in the linker's `agents`
namespace by the producer's stable name. For a swarm member that is always the
concrete name, `dev-7.2.audio` or `km.audio`: SASE replaces the keyed marker in
`%id(audio, clan={@1})` before any member starts. Only an unkeyed template such
as `%id:build-@` is keyed by its template base (`build`, not `build-0`). The
linker iterates every `agents` entry that carries an `audio` variable rather
than hard-coding a key. A
`/sase_monitor` handoff inside the audio agent keeps `%wait:{@1}.audio`
unresolved until the follow-up turn settles (`resolve_wait_dependency` goes
through the clan/session container). The follow-up's `sase var set audio`
writes the same artifacts dir the linker later reads via
`resolve_resume_agent_name`. If the variable is missing, the linker falls
back to a `wait.artifacts` entry labeled `audio:<episode_id>` and
`sase listen ls <episode_id> --json` (or `sase-listen ls <episode_id> --json`,
or `uvx sase-listen ls <episode_id> --json`).

Setting `image_model` to a single model gives up the `@image` alias's fallback chain
across providers.

Each researcher is told the other researchers' agent IDs (`` `<clan>.<short>` ``)
and the `__<short>.md` suffix its report filename will end with, and is explicitly
instructed not to seek out or read a peer's report, or its findings indirectly via the
peer's chat transcript, for the duration of the current swarm. With no peers, the
researcher is told it is the only independent researcher. Researchers are also told to
leave figure creation and polish to the lead; if their research already produced a
useful image, they save it beside the draft with a name starting with the full draft
stem (including the researcher suffix) and embed it with a relative link. Combining the
reports and choosing the report's visuals remain the lead's responsibility.

The lead's prompt no longer reads its predecessors' chat transcripts to discover their
report paths. Instead it renders a raw-protected loop over sase's runtime `wait`
namespace, `wait.artifacts`, which is populated lazily (with one batched query) only
when the lead's prompt actually renders and only lists non-chat artifacts registered by
the researchers. The loop filters to markdown entries whose label carries the canonical
`research:<repo-relative-path>` report reference from `#research`'s registration step,
and prints each entry's `wait_name`, `label`, `source_path`, `path`, and durable `ref`
as plain `key=value` text: the deferred loop renders in sase's launch-time
top-level pass, where inline code is literal and would leave `{{ ... }}`
unrendered. The `__` in labels and paths still survives, because sase's
agent-prompt formatter preserves `_` and `*` literals. The lead matches each `wait_name` to the
`__<suffix>.md` suffix already on the label,
never by list order, then reads each report through its canonical research reference
(or the `ref` fallback) with `sase artifact read`.

By default this depends on the `image` and `audio` model aliases and the `researchers`
bucket from
this plugin's default config, plus SASE's built-in `@xlarge` alias for the lead and
linker segments. Pass `lead_model=@xxlarge` to consolidate with this plugin's `xxlarge`
alias instead: an equal Fable/Carbon pool with a concrete Codex Astra last resort.
Provider gating needs a host sase that ships the mode-aware `provider_enabled("hard")` /
`provider_disabled` prompt filters.
