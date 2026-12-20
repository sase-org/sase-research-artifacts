"""Verify the packaged default_config.yml loads and is schema-valid."""

from __future__ import annotations

import importlib.resources

import jsonschema
import pytest

from sase.config.inventory import load_config_schema
from sase.config.loading import load_plugin_configs
from sase.llm_provider.load_balancing import (
    parse_model_alias_selector,
    select_model_alias_fallback_member,
    select_model_alias_pool_member,
)


@pytest.fixture(autouse=True)
def _isolated_sase_home(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    """Keep alias rotation state independent of the machine's cursors."""
    home = tmp_path / "sase-home"
    home.mkdir(exist_ok=True)
    monkeypatch.setenv("SASE_HOME", str(home))


def _research_default_config() -> dict:
    configs = load_plugin_configs(importlib.resources.files)
    matches = [c for c in configs if "llm_provider" in c and "ace" in c]
    assert len(matches) == 1, configs
    return matches[0]


def _custom_aliases() -> dict:
    return _research_default_config()["llm_provider"]["model_aliases"]["custom"]


def test_default_config_loads_expected_model_aliases_and_bucket() -> None:
    config = _research_default_config()
    custom = config["llm_provider"]["model_aliases"]["custom"]

    assert "sol_or_grok" not in custom
    assert "opus_or_grok" not in custom
    assert "research_lead" not in custom
    assert "research_a" not in custom
    assert "research_b" not in custom
    assert custom["xxlarge"]["model"] == (
        "(claude/claude-fable-5@xhigh | agy/gemini-4-carbon-high) "
        "|| codex/gpt-6.3-astra@xhigh"
    )
    assert custom["xxlarge"]["bucket"] == "researchers"
    assert custom["xxlarge"]["description"]
    assert custom["image"]["model"] == (
        "codex/gpt-6.3-astra@xhigh | agy/gemini-4-neon-xhigh"
    )
    members = [m.strip() for m in custom["image"]["model"].split("|")]
    assert "agy/gemini-4-neon-xhigh" in members
    assert all("@" not in m for m in members if m.startswith("agy/"))
    assert "grok/" not in custom["image"]["model"]
    assert custom["image"]["bucket"] == "researchers"
    assert custom["image"]["description"]
    assert custom["audio"]["model"] == "claude/opus@high | codex/gpt-6.3-astra@high"
    assert custom["audio"]["bucket"] == "researchers"
    assert custom["audio"]["description"]

    buckets = config["llm_provider"]["model_aliases"]["buckets"]
    assert "researchers" in buckets
    researchers_description = buckets["researchers"]["description"]
    assert researchers_description
    assert "infographic" in researchers_description.lower()
    assert "planning agent" in researchers_description.lower()


def test_lead_and_image_aliases_use_unique_roles() -> None:
    """Each packaged alias owns a distinct role: no shared selector text."""
    custom = _custom_aliases()
    selectors = {name: custom[name]["model"] for name in ("xxlarge", "image", "audio")}
    assert len(set(selectors.values())) == len(selectors)
    lead_members = {
        m.strip()
        for m in custom["xxlarge"]["model"].replace("(", "").replace(")", "").split("|")
    }
    image_members = {m.strip() for m in custom["image"]["model"].split("|")}
    assert "codex/gpt-6.3-astra@xhigh" in lead_members
    assert "codex/gpt-6.3-astra@xhigh" in image_members
    assert lead_members != image_members


def test_xxlarge_alias_balances_fable_and_carbon_with_astra_fallback() -> None:
    custom = _custom_aliases()
    assert "xxl" not in custom
    selector = parse_model_alias_selector(custom["xxlarge"]["model"])
    assert selector is not None
    assert selector.mode == "round_robin"
    assert selector.weights == (1, 1)
    assert not selector.weighted
    assert selector.members == (
        "claude/claude-fable-5@xhigh",
        "agy/gemini-4-carbon-high",
    )
    assert selector.fallback_members == ("codex/gpt-6.3-astra@xhigh",)


def test_xxlarge_pool_rotates_equally_between_eligible_providers() -> None:
    model = _custom_aliases()["xxlarge"]["model"]
    selector = parse_model_alias_selector(model)
    assert selector is not None
    first = select_model_alias_pool_member("xxlarge", selector, (True, True), consume=True)
    second = select_model_alias_pool_member("xxlarge", selector, (True, True), consume=True)
    assert {first, second} == {0, 1}
    assert first != second


def test_xxlarge_pool_serves_the_single_eligible_provider() -> None:
    model = _custom_aliases()["xxlarge"]["model"]
    selector = parse_model_alias_selector(model)
    assert selector is not None
    assert select_model_alias_pool_member("xxlarge", selector, (True, False)) == 0
    assert select_model_alias_pool_member("xxlarge", selector, (False, True)) == 1


def test_xxlarge_fallback_resolves_to_the_concrete_astra_tail() -> None:
    model = _custom_aliases()["xxlarge"]["model"]
    selector = parse_model_alias_selector(model)
    assert selector is not None
    assert select_model_alias_fallback_member((True,)) == 0
    assert selector.fallback_members[0] == "codex/gpt-6.3-astra@xhigh"
    assert "@" in selector.fallback_members[0]


def test_image_alias_balances_astra_and_neon_without_fallback() -> None:
    selector = parse_model_alias_selector(_custom_aliases()["image"]["model"])
    assert selector is not None
    assert selector.mode == "round_robin"
    assert selector.members == (
        "codex/gpt-6.3-astra@xhigh",
        "agy/gemini-4-neon-xhigh",
    )
    assert selector.fallback_members == ()
    first = select_model_alias_pool_member(
        "image", selector, (True, True), consume=True
    )
    second = select_model_alias_pool_member(
        "image", selector, (True, True), consume=True
    )
    assert {first, second} == {0, 1}
    assert select_model_alias_pool_member("image", selector, (False, True)) == 1


def test_default_config_declares_research_tribe() -> None:
    config = _research_default_config()
    tribe = config["ace"]["tribes"]["research"]

    assert tribe["icon"] == "∴"
    assert tribe["color"] == "#5FD7AF"
    assert "research_swarm" in tribe["description"]
    assert "plans for review" in tribe["description"]


def test_default_config_validates_against_config_schema() -> None:
    config = _research_default_config()
    schema = load_config_schema()

    jsonschema.validate(instance=config, schema=schema)
