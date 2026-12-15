"""Verify the packaged default_config.yml loads and is schema-valid."""

from __future__ import annotations

import importlib.resources

import jsonschema

from sase.config.inventory import load_config_schema
from sase.config.loading import load_plugin_configs


def _research_default_config() -> dict:
    configs = load_plugin_configs(importlib.resources.files)
    matches = [c for c in configs if "llm_provider" in c and "ace" in c]
    assert len(matches) == 1, configs
    return matches[0]


def test_default_config_loads_expected_model_aliases_and_bucket() -> None:
    config = _research_default_config()
    custom = config["llm_provider"]["model_aliases"]["custom"]

    assert "sol_or_grok" not in custom
    assert "opus_or_grok" not in custom
    assert "research_lead" not in custom
    assert "research_a" not in custom
    assert "research_b" not in custom
    assert custom["image"]["model"] == (
        "codex/gpt-6.3-astra@xhigh | grok/grok-4.6@xhigh | agy/gemini-4-neon-xhigh"
    )
    members = [m.strip() for m in custom["image"]["model"].split("|")]
    assert "agy/gemini-4-neon-xhigh" in members
    assert all("@" not in m for m in members if m.startswith("agy/"))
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
