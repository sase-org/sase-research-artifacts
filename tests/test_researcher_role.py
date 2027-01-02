"""Research swarm and single-researcher macros set ``%role:researcher``."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest
import yaml
from sase.agent.multi_prompt import split_segments_protecting_fences
from sase.axe import run_agent_wait_slots
from sase.axe.run_agent_directive_metadata import (
    AgentMetadataInputs,
    preserved_agent_metadata,
)
from sase.axe.run_agent_directive_metadata_build import build_agent_meta
from sase.axe.run_agent_helpers import create_followup_artifacts
from sase.axe.run_agent_markers import record_run_started_at
from sase.core.agent_launch_facade import plan_typed_launch_units
from sase.core.agent_launch_wire_records import AgentUnitWire
from sase.core.runner_slots import (
    collect_runner_slot_records,
    runner_capacity_snapshot,
)
from sase.macro.directives import extract_prompt_directives
from sase.macro.loader import get_all_macros
from sase.macro.processor import process_macro_references_with_catalog

from sase_macro_compat import (
    expand_macro_swarms_with_metadata,
    expand_single_macro,
    load_macros_from_plugins,
)

_CLAN_PLACEHOLDER_RE = re.compile(r"\{@[^}]+\}")

_ZONE = ZoneInfo("America/New_York")
_LIMIT = 32
_U4 = 20
_U0 = 48

_LEVELS: dict[str, Any] = {
    "default_level": 3,
    "job_level": 5,
    "default_profile": "active",
    "levels": {
        "u0": {
            "description": "Drop everything.",
            "capacity": "1.5x",
            "priority": 1,
            "applies_to": "everyone",
        },
        "u1": {"description": "Needed today.", "keep_free": 0, "priority": 5},
        "u2": {"description": "Next up.", "keep_free": 4, "priority": 8},
        "u3": {"description": "Normal work.", "keep_free": 8, "priority": 10},
        "u4": {"description": "When there is room.", "keep_free": 12, "priority": 20},
        "u5": {"description": "Upkeep.", "keep_free": 16, "priority": 30},
    },
    "profiles": {
        "active": {"description": "At my desk."},
    },
}


def _clear_urgency_cache() -> None:
    try:
        from sase.core.runner_slots import urgency
    except ImportError:
        return
    urgency._config_for_sources.cache_clear()


def _require_urgency_runtime() -> None:
    from sase.core.rust import require_rust_binding

    try:
        require_rust_binding("merge_urgency_level")
        import sase.axe.run_agent_successor_admission  # noqa: F401
        import sase.core.runner_slots.urgency  # noqa: F401
    except Exception as exc:  # noqa: BLE001 - any failure means host predates urgency.
        pytest.skip(f"host predates urgency levels: {exc}")


def _materialize_clan(segment: str, clan: str = "swarm") -> str:
    return _CLAN_PLACEHOLDER_RE.sub(clan, segment)


@pytest.fixture
def isolated_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Path]:
    from sase.config import core as config_core
    from sase.config import targets as config_targets
    from sase.core import time as core_time

    home = tmp_path / ".sase"
    home.mkdir(exist_ok=True)
    config_dir = tmp_path / ".config" / "sase"
    config_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("SASE_HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / ".config"))
    monkeypatch.setattr(config_core, "CONFIG_DIR", config_dir)
    monkeypatch.setattr(config_targets, "CONFIG_DIR", config_dir)
    config_core.clear_config_cache()
    _clear_urgency_cache()
    try:
        yield home
    finally:
        core_time._cached_timezone = None
        config_core.clear_config_cache()
        _clear_urgency_cache()


def _configure_urgency(monkeypatch: pytest.MonkeyPatch) -> None:
    from sase.config import core
    from sase.core.runner_slots import urgency

    core.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    (core.CONFIG_DIR / "sase.yml").write_text(
        yaml.safe_dump(
            {"roles": {"worker": {"weight": 4}}, "urgency": _LEVELS},
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    core.clear_config_cache()
    urgency._config_for_sources.cache_clear()
    now = datetime(2027, 1, 4, 12, 0, tzinfo=_ZONE).timestamp()
    monkeypatch.setattr(
        "sase.core.runner_slots.urgency.time",
        SimpleNamespace(time=lambda: now),
    )
    monkeypatch.setattr("sase.core.time._cached_timezone", _ZONE)


def _boot_turn(home: Path, timestamp: str, prompt: str) -> Path:
    path = home / "projects" / "proj" / "artifacts" / "ace-run" / timestamp
    path.mkdir(parents=True, exist_ok=True)
    preserved = preserved_agent_metadata(str(path))
    _, directives = extract_prompt_directives(prompt)
    inputs = AgentMetadataInputs(
        workspace_dir="/workspace",
        workspace_num=7,
        output_path=None,
        bead_id=None,
        wait_names=[],
        wait_identity_deps=[],
        wait_fork_sources=[],
        wait_beads=[],
        wait_hoods=[],
        model=None,
        llm_provider=None,
        reasoning_effort=None,
        model_alias=None,
        model_alias_trail=[],
        model_alias_origin=None,
        model_alias_reservation=None,
        model_alias_overrides={},
        vcs_provider=None,
        auto_dismiss=None,
        preserved=preserved,
        epic_work={},
        cl_name=None,
        project_name="proj",
        artifacts_timestamp=timestamp,
    )
    with patch(
        "sase.agent.agent_session_attach.promote_agent_session_parent_for_attach"
    ):
        meta = build_agent_meta(
            inputs,
            directives=directives,
            agent_name="researcher",
            agent_tribe=None,
            agent_session_attach_plan=None,
            clan_membership_plan=None,
        )
    meta["pid"] = os.getpid()
    meta.pop("process_identity", None)
    (path / "agent_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return path


def _write_busy(home: Path, units: float) -> None:
    timestamp = "20261229120200"
    path = home / "projects" / "proj" / "artifacts" / "ace-run" / timestamp
    path.mkdir(parents=True, exist_ok=True)
    (path / "agent_meta.json").write_text(
        json.dumps(
            {
                "name": "busy",
                "agent_session": "busy",
                "agent_session_role": "plan",
                "pid": os.getppid(),
                "queue_weight": units,
                "queue_weight_explicit": True,
                "runner_claim_owner_key": timestamp,
                "run_started_at": "2026-12-29T12:00:00+00:00",
            }
        ),
        encoding="utf-8",
    )


def _admission_limit_for(path: Path) -> float:
    meta = json.loads((path / "agent_meta.json").read_text(encoding="utf-8"))
    with (
        patch.object(
            run_agent_wait_slots,
            "_scan_runner_slot_records",
            side_effect=collect_runner_slot_records,
        ),
        patch.object(run_agent_wait_slots, "is_process_alive", return_value=True),
        patch.object(
            run_agent_wait_slots, "get_max_running_agents", return_value=_LIMIT
        ),
    ):
        started, _parked = run_agent_wait_slots._try_claim_runner_slot(
            artifacts_dir=str(path),
            cl_name="cl",
            timestamp=path.name,
            directive_threshold=None,
            directive_queue_weight=meta["queue_weight"],
            directive_queue_weight_explicit=meta["queue_weight_explicit"],
            agent_meta=meta,
            claim=lambda: record_run_started_at(str(path), meta),
        )
        assert started is None
        snapshot = runner_capacity_snapshot(
            collect_runner_slot_records(),
            lambda _record: True,
            effective_limit=_LIMIT,
        )
    by_dir = {
        waiter["artifact_dir"]: waiter["admission_limit"]
        for waiter in snapshot["waiters"]
    }
    return float(by_dir[str(path)])


def test_swarm_gives_every_non_planner_segment_the_researcher_role(
    isolated_home: Path,
) -> None:
    macros = load_macros_from_plugins()
    body = expand_single_macro(
        macros["research_swarm"],
        ["Compare queue designs"],
        {
            "grok": "true",
            "muse": "true",
            "gemini": "true",
            "image": "true",
            "diagrams": "true",
            "linker": "true",
            "audio": "true",
            "plan": "true",
        },
        preserve_segment_separators=True,
    )
    segments = split_segments_protecting_fences(body)
    assert len(segments) == 10  # 5 researchers + lead + image + linker + audio + plan

    plan = plan_typed_launch_units("\n---\n".join(segments), selected_project="sase")
    assert plan.diagnostics == []
    payloads = [unit.payload for unit in plan.units]
    assert all(isinstance(payload, AgentUnitWire) for payload in payloads)

    # Every segment except the planner carries %role:researcher.
    for payload in payloads[:-1]:
        assert isinstance(payload, AgentUnitWire)
        assert payload.agent_role == "researcher"

    # The planner segment is left alone (it gets %role:planner from #research/plan -> #plan).
    planner_payload = payloads[-1]
    assert isinstance(planner_payload, AgentUnitWire)
    assert planner_payload.agent_role is None
    assert "%role:researcher" not in segments[-1]

    # Expanding every macro reference in every segment preserves the exact roles.
    full_catalog = get_all_macros()
    for index, segment in enumerate(segments):
        expanded = process_macro_references_with_catalog(
            _materialize_clan(segment), full_catalog, raise_on_error=True
        )
        _, directives = extract_prompt_directives(expanded)
        expected = "planner" if index == len(segments) - 1 else "researcher"
        assert directives.agent_role == expected


@pytest.mark.parametrize(
    ("invocation", "expected_role"),
    [
        ("Investigate caching #research", "researcher"),
        ("Extend @research:202701/topic.md #research/more", "researcher"),
        ("#research/prompt(Compare caching strategies)", "researcher"),
        ("@research:202701/topic.md #research/image", "researcher"),
        ("#research/diagrams", "researcher"),
        ("@research:202701/topic.md #research/audio", "researcher"),
        ("@research:202701/topic.md #research/plan", "planner"),
    ],
)
def test_single_researcher_macros_set_researcher_role_and_plan_stays_planner(
    isolated_home: Path,
    invocation: str,
    expected_role: str,
) -> None:
    expanded = process_macro_references_with_catalog(
        invocation, get_all_macros(), raise_on_error=True
    )
    _, directives = extract_prompt_directives(expanded)
    assert directives.agent_role == expected_role


def test_u4_research_swarm_plan_leaves_researchers_at_machine_limit(
    isolated_home: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Release-blocking test: `%u:4 #research_swarm(plan=true)` leaves researchers
    at the machine limit, while the planner's later coder still runs at U4."""
    _require_urgency_runtime()
    from sase.axe.run_agent_successor_admission import prompt_urgency

    _configure_urgency(monkeypatch)
    _write_busy(isolated_home, 48)

    full_catalog = get_all_macros()
    expanded_segments = expand_macro_swarms_with_metadata(
        ["%u:4 #research_swarm(plan=true):: Compare urgency options"]
    )
    assert len(expanded_segments) == 4  # cdx, cld, final, plan

    # Check every member when %u:4 is on the prompt (directly from swarm expansion
    # on segment 0, and on every member once urgency travels to all swarm members).
    for index, seg in enumerate(expanded_segments):
        raw_prompt = _materialize_clan(seg.prompt)
        prompt = raw_prompt if "%u:4" in raw_prompt else f"%u:4\n{raw_prompt}"
        rendered = process_macro_references_with_catalog(
            prompt, full_catalog, raise_on_error=True
        )
        turn_path = _boot_turn(isolated_home, f"2026122912010{index}", rendered)
        meta = json.loads((turn_path / "agent_meta.json").read_text(encoding="utf-8"))
        is_planner = index == len(expanded_segments) - 1
        assert meta["agent_role"] == ("planner" if is_planner else "researcher")
        assert meta["urgency_level"] == 4
        assert _admission_limit_for(turn_path) == _LIMIT

        if is_planner:
            coder_dir = create_followup_artifacts(
                "proj",
                meta,
                "--code",
                turn_path.name,
                agent_name_override="plan--code",
                workflow_name="plan",
                prev_artifacts_dir=str(turn_path),
                prompt_urgency=prompt_urgency("Implement the plan."),
            )
            assert _admission_limit_for(Path(coder_dir)) == _U4

    # U0 (applies_to: everyone) still covers researchers.
    solo_u0 = process_macro_references_with_catalog(
        "%u:0 Investigate urgent outage #research",
        full_catalog,
        raise_on_error=True,
    )
    u0_path = _boot_turn(isolated_home, "20261229120199", solo_u0)
    assert _admission_limit_for(u0_path) == _U0
