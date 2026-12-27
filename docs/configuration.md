# Configuration

## Requirements

- Python 3.12+
- `sase>=0.18.0`
- `sase-core-rs>=0.35.0`

Local development and CI route `sase` and `sase-core` to coordinated source checkouts
so this plugin can be tested with matching in-flight host changes (see
[README Development](../README.md#development)). The publish workflow separately
installs the built plugin wheel with the exact published-minimum SASE wheel paired
with that release's own published core floor, without editable checkouts or
dependency overrides. Both the source-coordination lane and the published-minimum
lane run the same `tests/wheel_smoke.py`.

## Enabling the `research` ref provider

Point a project's `research` sidecar role at this plugin with a plugin-qualified
`use:` (`<distribution>@<id>`). A bare id fails soft with `missing_use_prefix`:

```yaml
repos:
  sidecar:
    custom:
      research:
        ref:
          use: sase-research-artifacts@research
```

Override individual fields without repeating the whole spec:

```yaml
repos:
  sidecar:
    custom:
      research:
        ref:
          use: sase-research-artifacts@research
          inventory:
            globs: ["20*/**/*.md", "!20*/scratch/**"]
```

Merge rules: scalars replace, mappings deep-merge, and list-valued fields (like
`inventory.globs` or pane row fields) **replace rather than concatenate** the provider's
base list. `use:` and an equivalent fully-inline spec always normalize to byte-identical
effective specs and provider digests; pane-only edits are preserved for Python
presentation and intentionally stay out of the Rust provider digest.

The base inventory deliberately excludes generated infographic companion Markdown pages,
including `*_infographic.md`, narration scripts such as `*_narration.md`, diagram
manifests such as `*.diagrams.md`, and disambiguated binary pages such as `*.png.md`, so
link companions, audio scripts, and diagram proposals do not appear as research reports.
The `research-highlights` hook path globs share the same exclusions. The dotted
`.diagrams.md` suffix is deliberate: report stems never contain dots, so it cannot
collide with a published report such as `x_diagrams/x_diagrams.md`.

An unresolvable `use:` (the plugin is not installed) fails soft: the role is dropped
with a `missing_ref_provider` diagnostic rather than raising on the launch path. A
linked-repo clone of `sase-research-artifacts` does not install the distribution or register its
entry points -- install the package itself.

## Enabling the `research-highlights` file hook

```yaml
file_hooks:
  - use: sase-research-artifacts@research-highlights
    command: render-research-pdf
```

SASE appends the report’s absolute path as the command’s final argument and exports
the project display name in `SASE_FILE_HOOK_PROJECT`, so any local renderer works.

The provider template supplies `description`, `filters` (`sidecars: [research]`,
`producers: [commit, sdd, finalizer]`, `path_globs: ["20*/*.md", "20*/*/*.md",
"!20*/*__*.md", "!20*/*/*__*.md", "!20*/**/*_assets/**"]` (plus generated-companion
vetoes; the asset-folder veto drops swarm and solo `_assets` trees, and the capture
command decides `<name>/<name>.md` vs other topic-dir notes), `agent_name_globs:
["!*.cdx", "!*.cld", "!*.grk", "!*.mus", "!*.gem"]`,
`ops: [ADD]`), and `timeout: 120s`. `command` is deliberately absent from the template
and listed as `required`: the policy is portable, but the executable is local to your
machine. Omitting `command` fails soft with a diagnostic naming the missing field rather
than running an unset command.

The agent veto covers the researchers of every `#research_swarm`, whether its clan is
named after a bead (`dev-7.2.cld`), has a bare auto name (`km.cld`), or predates both
(`research.2u.cld`). It goes by the last part of the name alone, so an agent you name
`foo.cld` yourself gets no Highlights PDF either.

The producer restriction keeps committed-file routes and finalizer repair while
skipping artifact-copy dispatch. Artifact dispatch executes against durable
content-addressed copies whose basenames can carry digest suffixes. A renderer that
names output after the input would include those suffixes.

`name` is not part of the template either -- it defaults to the provider id
(`research-highlights`) unless you override it locally.

## Default Config

Installing this plugin also contributes, through the `sase_config` entry point:

- Default model alias `xxlarge` (consolidating research lead) in the `researchers`
  bucket. The pool round-robins at equal weight across Claude
  (`claude/claude-fable-5@xhigh`) and Antigravity Gemini
  (`agy/gemini-4-carbon-high`), with concrete Codex
  (`codex/gpt-6.3-astra@xhigh`) as the last-resort tail when neither primary is
  available. The Carbon member requires paid Google AI Pro, Ultra, or eligible
  Enterprise access; the Fable member requires premium Claude access. Opt a swarm
  lead into it per invocation with `lead_model=@xxlarge`.
- Default model alias `image` (infographic agent) in the `researchers` bucket. The
  pool round-robins at equal weight across Codex (`codex/gpt-6.3-astra@xhigh`) and
  Antigravity Gemini (`agy/gemini-4-neon-xhigh`); the
  `agy` member carries no `@effort` suffix because SASE's `agy` adapter rejects explicit
  effort and Antigravity puts effort in the model name. The
  Neon member requires Google AI Pro (paid or eligible trial), Ultra, or Enterprise;
  a round-robin `@image` launch that lands on it fails on other accounts, so override
  the `image` alias in your own config if needed. The
  research-swarm researchers default to concrete per-provider models and the lead
  defaults to SASE's built-in `@xlarge` alias.
- Default model alias `audio` (audio-edition narrator script writer) in the
  `researchers` bucket. The pool alternates between Claude (`claude/opus@high`) and
  Codex (`codex/gpt-6.3-astra@high`), favoring strong prose writers.
- The `research` tribe's display config (icon, color, description).

These are ordinary default-config values and are overridden by project or user config
through normal layer precedence. `#research_swarm` also accepts per-invocation
`codex_model`, `claude_model`, `grok_model`, `muse_model`, `gemini_model`, `lead_model`,
`image_model`, `linker_model`, `audio_model`, and `plan_model` overrides
for the corresponding agent roles, for example
`#research_swarm(lead_model=@xxlarge, gemini=true): ...` to consolidate with Fable or
Carbon. The optional linker agent also defaults to `@xlarge`, and the
optional audio agent defaults to this plugin's `audio` alias. The optional planning
agent defaults to `@xlarge` and is enabled only by `plan=true`.
