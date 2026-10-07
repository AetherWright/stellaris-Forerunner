#!/usr/bin/env python3
"""Static regression checks. Does not substitute for a Stellaris engine smoke test."""
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod"


def parse(path):
    source = path.read_text(encoding="utf-8-sig")
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|#[^\n]*|[{}=]|[^\s{}=#"]+', source)
    tokens = [t for t in tokens if not t.startswith("#")]
    # Reject an unterminated quoted string (the tokenizer would otherwise skip it).
    stripped = re.sub(r'"(?:\\.|[^"\\])*"|#[^\n]*', '', source)
    assert '"' not in stripped, f"Unterminated string: {path}"
    cursor = 0

    def block(nested=False):
        nonlocal cursor
        result = []
        while cursor < len(tokens):
            key = tokens[cursor]
            cursor += 1
            if key == "}":
                assert nested, f"Extra closing brace: {path}"
                return result
            assert key not in ("{", "="), f"Unexpected token {key}: {path}"
            key = key.strip('"')
            if cursor < len(tokens) and tokens[cursor] == "=":
                cursor += 1
                assert cursor < len(tokens), f"Missing value: {path}"
                value = tokens[cursor]
                cursor += 1
                if value == "{":
                    value = block(True)
                else:
                    assert value not in ("}", "="), f"Missing value: {path}"
                    value = value.strip('"')
                result.append((key, value))
            else:
                result.append((key, None))
        assert not nested, f"Unclosed brace: {path}"
        return result

    return block()


def walk(node):
    for key, value in node:
        yield key, value
        if isinstance(value, list):
            yield from walk(value)


parsed = {p: parse(p) for p in MOD.rglob("*") if p.suffix in (".txt", ".gfx", ".mod")}
assert not list((MOD / "common/authorities").glob("*.txt")), "Authority must remain under governments"
traits = parsed[MOD / "common/traits/forerunner_ecumene_rate_traits.txt"]
assert not any(key == "requires_governments" for key, _ in walk(traits)), "Known trait-reader crash"
unsupported = {
    "category_engineering_research_speed_mult", "defense_armies_health",
    "megastructure_build_cost_mult", "planet_building_build_cost_mult",
    "pop_growth_speed", "terraforming_speed_mult", "ships_alloys_cost_mult",
    "starbase_damage_mult", "planet_district_build_speed_mult",
}
assert not {key for node in parsed.values() for key, _ in walk(node)} & unsupported, "Unsupported bonus IDs"

# Guard the previous dual-Rate behavior: no permitted pair can accept a third Rate.
ordinary = {key: dict(value) for key, value in traits
            if key.startswith("leader_trait_forerunner_rate_")
            and key not in ("leader_trait_forerunner_rate_builder_security", "leader_trait_forerunner_rate_promethean")}
assert len(ordinary) == 11
opposites = {key: {k for k, _ in value["opposites"]} for key, value in ordinary.items()}
for first in ordinary:
    for second in ordinary:
        assert (second in opposites[first]) == (first in opposites[second]), "Asymmetric Rate opposition"
        if first != second and second not in opposites[first]:
            for third in ordinary.keys() - {first, second}:
                assert third in opposites[first] or third in opposites[second], "Three-Rate stacking"
for first, second in (("miner", "lifeworker"), ("builder", "lifeworker")):
    assert f"leader_trait_forerunner_rate_{second}" not in opposites[f"leader_trait_forerunner_rate_{first}"]

# All script-visible UI definitions must resolve to English localization.
locfile = MOD / "localisation/english/forerunner_ecumene_rates_l_english.yml"
assert locfile.read_bytes().startswith(b"\xef\xbb\xbf"), "Localization needs UTF-8 BOM"
loc = set(re.findall(r'^\s*([^\s:#]+):\d*\s', locfile.read_text(encoding="utf-8-sig"), re.M))
for folder in ("traits", "governments", "council_agendas", "static_modifiers"):
    for path, node in parsed.items():
        if path.is_relative_to(MOD / "common" / folder):
            if path.name == "00_species_traits_forerunner.txt":
                continue  # Inherited species-trait localization belongs to the required parent mod.
            for key, value in node:
                if not isinstance(value, list):
                    continue
                name = f"council_agenda_{key}_name" if folder == "council_agendas" else key
                desc = f"council_agenda_{key}_desc" if folder == "council_agendas" else key + "_desc"
                assert name in loc, f"Missing name: {name}"
                if folder != "static_modifiers":
                    assert desc in loc, f"Missing description: {desc}"
policy = parsed[MOD / "common/policies/forerunner_rates.txt"]
for key, value in walk(policy):
    if key == "name":
        assert value in loc and value + "_desc" in loc, f"Missing policy localization: {value}"

# The new hook is intentionally portrait-only; prevent a future mechanical rollback.
effect_path = MOD / "common/scripted_effects/forerunner_synthetic_portraits_effects.txt"
effects = dict(parsed[effect_path])
allowed_effect_members = {
    "if", "else_if", "limit", "NOT", "OR", "species", "founder_species", "root",
    "has_country_flag", "is_robotic", "species_portrait", "is_same_species",
    "set_country_flag", "change_species_characteristics", "portrait", "can_change_leader",
    "save_event_target_as", "every_owned_leader", "change_leader_portrait",
    "forerunner_apply_synthetic_portrait", "PORTRAIT",
}
for key, value in walk(parsed[effect_path]):
    assert key in allowed_effect_members or key in effects, f"Unexpected portrait hook member: {key}"
    if key == "change_species_characteristics":
        assert dict(value) == {"portrait": "$PORTRAIT$", "can_change_leader": "no"}
apply = effects["forerunner_apply_synthetic_portrait"]
assert dict(dict(apply)["if"])["limit"][0] == ("is_robotic", "yes")
restore = effects["forerunner_restore_synthetic_portraits"]
assert ("has_country_flag", "synthetic_empire") in dict(dict(restore)["if"])["limit"]
assert not any(key == "save_global_event_target_as" for key, _ in walk(parsed[effect_path]))

events = parsed[MOD / "events/forerunner_synthetic_portraits_events.txt"]
event_ids = {dict(value)["id"] for key, value in events if key == "country_event"}
hooks = parsed[MOD / "common/on_actions/forerunner_synthetic_portraits_on_actions.txt"]
assert {key for key, _ in hooks} == {"on_game_start_country", "on_ascension_perk_picked", "on_modification_complete", "on_monthly_pulse_country"}
for _, value in hooks:
    refs = dict(value)["events"]
    assert {key for key, _ in refs} == {"forerunner_synthetic_portraits.1"}
    assert all(key in event_ids for key, _ in refs)
assert {v for k, v in walk(effects["forerunner_restore_synthetic_portraits"]) if k == "PORTRAIT"} == {"forerunner", "promethean_warrior"}

args = argparse.ArgumentParser(description=__doc__)
args.add_argument("--modifiers-log", type=Path, help="Optional engine game_modifiers.log for exact ID validation")
options = args.parse_args()
if options.modifiers_log:
    supported = set(re.findall(r'^- ([\w_]+), Category:', options.modifiers_log.read_text(encoding="utf-8-sig"), re.M))
    assert supported, "Not an engine modifier documentation dump"
    used = set()
    for path, node in parsed.items():
        for key, value in walk(node):
            if key.endswith("modifier") and isinstance(value, list) and "factor" not in dict(value):
                for name, amount in walk(value):
                    if isinstance(amount, str):
                        try:
                            float(amount)
                        except ValueError:
                            continue
                        used.add(name)
        if "static_modifiers" in path.parts:
            for name, value in node:
                used.update(key for key, _ in value)
    assert not used - supported, f"Unsupported modifier IDs: {sorted(used - supported)}"
    print(f"PASS: {len(used)} modifier IDs resolve in {options.modifiers_log.name}")

for descriptor in (ROOT / "Forerunner Ecumene - Rates and Council.mod", MOD / "descriptor.mod"):
    assert dict(parse(descriptor))["supported_version"] == "v4.5.2"
print(f"PASS: {len(parsed)} script files; localization, dual Rates, portrait-only guards, hook references, 4.5.2 descriptors")
