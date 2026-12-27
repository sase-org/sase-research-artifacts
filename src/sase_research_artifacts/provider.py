"""Artifact-reference and file-hook provider specs for the research sidecar.

The two module-level objects here, ``RESEARCH_REF_PROVIDER`` and
``RESEARCH_HIGHLIGHTS_HOOK``, are registered as separate ``sase_artifact_refs`` /
``sase_file_hooks`` entry points in ``pyproject.toml``. Each implements exactly one of
the two ``sase_artifact`` hookspec methods (never both on the same object): sase's
registry instantiates every discovered entry point and calls *both* hookspec methods on
it regardless of which entry-point group found it, so an object implementing both would
have its specs collected twice.

Inventory globs intentionally differ between the two providers. Both ignore generated
infographic companion Markdown pages, narration scripts, and ``<stem>.diagrams.md``
diagram manifests so binary link companions, audio scripts, and diagram proposals do
not become reports.
The ``research`` ref provider's inventory keeps ``__<suffix>`` swarm drafts, because
citing a specific researcher's draft with ``@research:...`` is legitimate. The
``research-highlights`` file hook excludes drafts, because Bryan does not want a
Highlights PDF generated per draft -- only for the consolidated report. That exclusion
covers the lead's ``__final.md`` intermediate, which the linker republishes as
``<name>.md``. The hook admits only month-root Markdown (``<YYYYMM>/<stem>.md``) and
one-level topic-dir Markdown (``<YYYYMM>/<name>/*.md``) and vetoes ``*_assets`` folders
at any depth under a month dir, so swarm asset READMEs and notes nested under a topic
cannot fire it. Moved files are attributed to the mover: SASE splits a rename into
REMOVE + ADD, so a lead that relocates a researcher's assets into the topic dir is the
ADD's agent. Distinguishing ``<name>/<name>.md`` from other topic-dir notes is the
command's job, because globs cannot compare a basename with its parent directory. This
divergence from the ref inventory is intentional, not a porting bug.

The ``research`` ref provider's ``expansion_format`` uses no ``{checkout_path}``
placeholder, which makes it a *pointer* kind: ``@research:<path>`` expands to prose
naming the file and its sidecar without resolving a local clone, so a launch never
materializes the (large) research sidecar just to expand a citation. See
``plans:202608/document_ref_expansion_format.md`` in the ``sase`` repo for the pointer
vs. path-bound expansion contract.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from sase.artifact_providers import hookimpl

_COMPANION_MARKDOWN_EXCLUDE_GLOBS = [
    "!20*/**/*_infographic.md",
    "!20*/**/*_narration.md",
    "!20*/**/*.diagrams.md",
    "!20*/**/*.png.md",
    "!20*/**/*.jpg.md",
    "!20*/**/*.jpeg.md",
    "!20*/**/*.gif.md",
    "!20*/**/*.webp.md",
    "!20*/**/*.svg.md",
    "!20*/**/*.pdf.md",
]
# Agent-name suffixes of the research swarm's per-researcher agents
# (``<clan>.<suffix>``), in swarm segment order. Commits *by those agents* get no
# Highlights PDF. The clan is a bead ID, a bare auto name, or an older
# ``research.<N>``, so the veto matches the suffix under any clan. It therefore also
# covers an agent someone names ``foo.cld`` by hand. This must never include ``final``:
# the lead agent ``<clan>.final`` publishes ``<name>.md`` on swarms without the linker.
_SWARM_RESEARCHER_AGENT_SUFFIXES = ("cdx", "cld", "grk", "mus", "gem")
_RESEARCH_INVENTORY_GLOBS = [
    "20*/**/*.md",
    *_COMPANION_MARKDOWN_EXCLUDE_GLOBS,
]

RESEARCH_REF_PROVIDER_SPEC: Mapping[str, Any] = {
    "schema_version": 1,
    "provider": "research",
    "ref": {
        "kind": "research",
        "icon": "∴",
        "expansion_format": "the {repo_relative_path} file in the {sidecar_role} sidecar repo",
        "properties": {
            "create_time": {"type": "datetime", "source": "markdown_frontmatter"},
            "updated_time": {"type": "datetime", "source": "markdown_frontmatter"},
            "status": {
                "type": "enum",
                "values": ["draft", "review", "final", "archived"],
                "source": "markdown_frontmatter",
            },
            "tags": {"type": "string_list", "source": "markdown_frontmatter"},
        },
        "detail": {"fields": ["status", "create_time", "updated_time", "tags"]},
        "identity": {},
        "inventory": {"globs": _RESEARCH_INVENTORY_GLOBS},
        "publication": {"link": "vcs_permalink", "referenced_by": "markdown_table"},
        "pane": {
            "label": "Research",
            "description": "Research reports and generated companion artifacts",
            "order": 40,
            "row": {
                "title": "title",
                "badges": ["status"],
                "secondary": ["updated_time"],
                "list_fields": ["tags"],
            },
            "default_sort": [{"field": "updated_time", "direction": "desc"}],
            "facets": ["status", "tags"],
            "group_by": "status",
            "empty_state": {
                "title": "No research",
                "body": "No research documents match the current project scope and filters.",
            },
        },
    },
}

RESEARCH_HIGHLIGHTS_HOOK_SPEC: Mapping[str, Any] = {
    "schema_version": 1,
    "provider": "research-highlights",
    "required": ["command"],
    "file_hook": {
        "description": (
            "Render new research reports into Highlights PDFs for the Obsidian "
            "reading queue."
        ),
        "filters": {
            "sidecars": ["research"],
            "producers": ["commit", "sdd", "finalizer"],
            "path_globs": [
                # Month-root reports: <YYYYMM>/<stem>.md
                "20*/*.md",
                # Topic-dir Markdown: <YYYYMM>/<name>/*.md. Canonical
                # <name>/<name>.md vs other notes is the command's job.
                "20*/*/*.md",
                # Researcher drafts committed at the month-dir root.
                "!20*/*__*.md",
                # Researcher drafts plus the lead's `__final.md` intermediate, which
                # the linker republishes as `<name>.md`.
                "!20*/*/*__*.md",
                # Asset folders at any depth, including depth-2
                # <YYYYMM>/<stem>_assets/README.md written by a solo agent.
                "!20*/**/*_assets/**",
                *_COMPANION_MARKDOWN_EXCLUDE_GLOBS,
            ],
            "agent_name_globs": [
                f"!*.{suffix}" for suffix in _SWARM_RESEARCHER_AGENT_SUFFIXES
            ],
            "ops": ["ADD"],
        },
        "timeout": "120s",
    },
}


class _ResearchRefProvider:
    """Pluggy hookimpl exposing the ``research`` artifact-ref provider spec."""

    @hookimpl
    def artifact_ref_provider_specs(self) -> tuple[Mapping[str, Any], ...]:
        return (RESEARCH_REF_PROVIDER_SPEC,)


class _ResearchHighlightsHookProvider:
    """Pluggy hookimpl exposing the ``research-highlights`` file-hook spec."""

    @hookimpl
    def artifact_file_hook_provider_specs(self) -> tuple[Mapping[str, Any], ...]:
        return (RESEARCH_HIGHLIGHTS_HOOK_SPEC,)


RESEARCH_REF_PROVIDER = _ResearchRefProvider()
RESEARCH_HIGHLIGHTS_HOOK = _ResearchHighlightsHookProvider()
