# Forerunner Ecumene: Rates and Council

An additive Stellaris 4.5.2 submod for **Halo: Forerunner Ships & Portraits** (Steam Workshop ID `2268843111`). The dependency is required and must load before this mod. (for now, mainly because I have not made or have commissioned any dedicated artwork, plus frankly its a good mod, and adds features we have yet to implement here.)

## Install

Place the `mod` directory beside the relevant `.mod` launcher descriptor, enable both mods, and load this mod after the dependency. The dependency's assets and unrelated content are not bundled here.

## What it changes

- Adds `auth_forerunner_ecumene`: oligarchic candidate elections, agendas and emergency-election behavior, with a nominal 1,100-year term and 100-year variance.
- Makes the Ecumene authority available in empire creation while retaining vanilla oligarchy compatibility for the dependency's existing pre-scripted country.
- Gives normal organic Forerunner leaders an ordinary Rate through selectable, randomized initial leader traits—no startup events or generated-leader scripting. A triangle-free compatibility graph preserves rare dual-Rate combinations while preventing normal three-Rate stacking.
- Implements Builders, Miners, Lifeworkers, Juridicals, Warrior-Servants, Engineers, Theoreticals, Historians, Weavers, Speakers, and Interpreters. Builder Security and Promethean remain specializations rather than ordinary Rates.
- Adds distinct First Councilor effects for all eleven ordinary Rates and eleven Rate-associated Council agendas.
- Reworks `forerunner_rates` into Rate Primacy—an empire-scale institutional emphasis separate from individual identity.
- Preserves and re-credentials the dependency's Builder, Miner and Juridical council positions; adds Lifeworker, Engineer and Warrior-Servant offices.
- Expands the Forerunner leader-name pool with more than 150 canonical and original lore-compatible names across several naming patterns.
- Restores the original `forerunner` or `promethean_warrior` appearance of the main/founder species after Synthetic Ascension, preserving its synthetic mechanics.

## Synthetic Ascension portraits

Version 0.2.1 remembers the organic main/founder species' original portrait in country flags. After vanilla Synthetic Ascension, it changes only the portrait of the robotic main/founder species. The robotic species class, synthetic traits, rights, assimilation settings, traditions, and ascension benefits remain intact. Owned leaders of the affected species also regain the portrait through a separate cosmetic effect that preserves their names and traits.

The hooks run at game start, ascension-perk selection, species-modification completion, and the monthly country pulse. The monthly fallback catches the different ascension-completion paths and later robot-template changes without overriding vanilla events; restoration can take up to one in-game month. Native Created, Sentinel, and Promethean machines are not identified as organic Forerunners, and an Ecumene civic alone does not opt an empire in.

Existing saves are supported if the portrait was recorded before conversion, or if an original organic founder still exists. If an already ascended save has erased that history, the mod cannot reliably infer its old portrait. With the intended empire selected, use one explicit console migration:

- `event forerunner_synthetic_portraits.10` for the standard Forerunner portrait.
- `event forerunner_synthetic_portraits.11` for the organic Promethean Warrior portrait.

These migration events only operate on synthetically ascended empires with a robotic main species. They are never called automatically.

## Intentional dependency overrides

`gov_ecumene_council`, `forerunner_rates`, and the dependency's obsolete species-trait file are narrowly redefined. Their public IDs are preserved so presets, saves, and references remain compatible. No vanilla technology, authority, civic, or leader-trait collection is broadly replaced.

## Compatibility hooks

`is_forerunner_ecumene`, `is_forerunner_oligarchic_government`, `is_organic_forerunner_leader`, `has_forerunner_rate`, and the individual `is_forerunner_*` Rate triggers are public scripted hooks for submods.

## Engine caveat

Rate traits use the normal initial-leader-trait system. Rare and Dangerous technology draw modifiers provide a clean category-based Theoretical hook and also improve the set presented to research automation. Stellaris exposes no narrow global hook for changing automated choice scoring after options are drawn; this mod therefore does not overwrite every vanilla technology merely to force that choice.

The custom authority uses the native oligarchic election type, oligarchic election tag, oligarchic ruler council position, factions, and emergency elections. Some vanilla scripts still test the exact `auth_oligarchic` ID. Making every such script recognize a custom authority would require broad vanilla overrides, so the submod provides a public compatibility trigger instead.

## Validation

Run `python3 scripts/validate_mod.py` for script structure, localization coverage, dual-Rate constraints, portrait-only mutation guards, on-action references, and descriptor checks. The 4.5.2 compatibility declaration is based on source review; a Stellaris 4.5.2 runtime smoke test with the dependency remains required. See `IMPLEMENTATION_REPORT.md` for the test cases.

This release also corrects unsupported bonus modifier IDs in the existing Rates, council offices, agendas, and Primacy policies. If an engine modifier dump is available, pass `--modifiers-log /path/to/game_modifiers.log` to validate exact modifier IDs as well.

## Development Philosophy

In accordance with Forerunner tradition, this project is developed through cooperation between biological and artificial (Synthetic?) intelligences. All contributions remain subject to biological oversight.

No Contender-class ancillas were harmed during development.

The development team accepts no responsibility for incidents involving the Logic Plague.

## A Note on Historical Documentation

Unfortunately, surviving records of the Ecumene are frustratingly incomplete. Apparently, documenting the exact workings of Forerunner civilization was less important than documenting its spectacular collapse.

Where established lore is insufficient, this project makes reasonable extrapolations consistent with existing material. These interpretations may be revised should additional records become available.

Complaints regarding historical inaccuracies may be directed to the Librarian and our Team (Literally just me and a few Ancillae (AI agents, because WHY NOT?) at this time). Complaints regarding the lack of historical records may be directed to 343 Industries and the other Halo game developers.
