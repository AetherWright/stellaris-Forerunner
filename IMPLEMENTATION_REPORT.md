# Implementation report

## Compatibility approach

The pass remains additive wherever Stellaris permits it. The custom authority stays in `common/governments/authorities`, Council agendas and their finish modifiers live in new files, and new Rate identities extend the working trait file. The dependency's public government and policy IDs remain intact for presets and saves.

The only narrow dependency overrides are:

- `gov_ecumene_council`, to accept both the custom Ecumene authority and vanilla oligarchy.
- `forerunner_rates`, to preserve its policy ID while expanding Rate Primacy.
- `00_species_traits_forerunner.txt`, retained from the boot-fix pass to replace obsolete dependency syntax.

No vanilla technology list, automated-research file, authority collection, or dependency leader-trait collection is broadly replaced.

## Authority classification

`auth_forerunner_ecumene` retains its 1,100-year term, 100-year variance, four candidates, emergency elections, agendas, and oligarchic ruler council position. It uses the native `oligarchic` election type and `AUTHORITY_ELECTION_OLIGARCHIC` tag, and now explicitly enables factions and disallows reelection.

This is the clean engine-supported oligarchic classification. Some vanilla scripts check the literal `auth_oligarchic` ID rather than an election tag. Making all of those recognize a custom authority would require broad vanilla overrides. `is_forerunner_oligarchic_government` is provided as an additive public hook for compatible submods.

## Rate/class mapping

| Rate | Eligible leader classes | Allowed exceptional pairing |
| --- | --- | --- |
| Builder | Scientist, Official | Lifeworker or Engineer |
| Miner | Scientist, Official | Lifeworker |
| Lifeworker | Scientist, Official | Builder or Miner |
| Juridical | Official | Warrior-Servant |
| Warrior-Servant | Commander | Juridical |
| Engineer | Scientist, Official | Builder |
| Theoretical | Scientist | Historian |
| Historian | Scientist, Official | Theoretical |
| Weaver | Official | Speaker |
| Speaker | Official | Weaver or Interpreter |
| Interpreter | Scientist, Official | Speaker |

The allowed-pair graph is triangle-free. That preserves naturally emergent dual-Rate leaders—including Miner + Lifeworker and Builder + Lifeworker—while each allowed pair still opposes every possible third ordinary Rate. Existing dual-Rate leaders are not stripped or normalized.

Builder Security and Promethean are retained as non-random specializations rather than ordinary Rate identities. Promethean remains an elite Warrior-Servant case.

## Ruler and agenda identities

Each ordinary Rate has a distinct First Councilor effect and a corresponding agenda. Builders focus solely on rapid, inexpensive construction; Engineers on upkeep, engineering, and cheaper ships; Juridicals on administration rather than Mantle doctrine; and Interpreters own the Mantle-specific governance identity.

Theoretical rulers, Theoretical Primacy, and Unbounded Inquiry use the engine's category modifiers for Rare and Dangerous technology draw chance plus research alternatives. This avoids a hardcoded technology-ID list. These modifiers improve which options become available, including the pool seen by research automation.

Stellaris does not expose a narrow global hook for rescoring automated research choices after options have been drawn. Implementing a stronger post-draw bias would require overriding individual technology weights or a broad automation definition. That unsafe portion is intentionally deferred.

## Rate Primacy

All eleven ordinary Rates have Primacy options. Effects are deliberately moderate and represent institutional influence; they do not prevent other Rates from generating, serving on the Council, or retaining their traits. Agenda AI weights respond to both the current Primacy flag and the ruler's Rate, while all Rate agendas remain available to the player.

## Names and localization

The Forerunner namelist now contains more than 150 leader names spread across poetic statement-names, verb/dedication forms, declarative generational forms, court or craft titles, and shorter ceremonial names. Existing canonical names are preserved.

English localization explicitly covers the authority, government, ruler title, every Rate trait, every Rate Primacy option, all Council positions defined by the submod, all agendas, and all agenda finish modifiers. This prevents raw `leader_trait_*`, policy-option, agenda, and government identifiers from appearing in the English UI.

## Validation targets

- Clausewitz brace and quote balance for every `.txt`, `.gfx`, and `.yml` file.
- Every custom trait reference resolves to a declared trait.
- Every custom agenda finish modifier resolves to a declared static modifier.
- Every custom trait, policy option, agenda, authority, government, and councilor has an English localization key.
- No `requires_governments` member is present on Rate traits; that member caused the earlier trait-reader crash.

An in-game 4.5.2 smoke test is still required for final engine/UI confirmation because no local Stellaris installation is available in this workspace.

## 0.2.1: Stellaris 4.5.2 and Synthetic Ascension appearance

Both descriptors now target 4.5.2; the internal release version is 0.2.1. This pass preserves the working authority, Rate identities, dual-Rate rules, agenda/policy structure, namelists, and localization. Existing bonuses receive only the modifier-ID corrections described below. The portrait system adds three uniquely named files under `common/on_actions`, `common/scripted_effects`, and `events`; no additional vanilla or dependency overrides are introduced.

The dependency's organic portrait set contains `forerunner` and `promethean_warrior`. Machine portraits `created`, `sentinels`, and `promethean` are distinct and are not captured. Identification uses an organic main/founder species' actual portrait, rather than a civic, authority, shipset, or trait that might be lost during ascension.

Country flags preserve the selected appearance independently of the species conversion. The restore effect requires vanilla's `synthetic_empire` country flag and checks `is_robotic = yes` separately on the current main and founder species. It writes only `portrait` and `can_change_leader = no` through `change_species_characteristics`; it neither recreates species nor changes class/archetype, traits, rights, citizenship, assimilation, ascension flags, or traditions. Existing leaders' appearance is updated separately with `change_leader_portrait`, avoiding the name reroll associated with `can_change_leader = yes`. The species event target is local to the event chain, so multiple Forerunner countries do not share a global portrait cache.

`on_game_start_country` and `on_ascension_perk_picked` capture before conversion. `on_modification_complete` handles subsequent template changes. `on_monthly_pulse_country` provides an idempotent fallback for ascension's different completion paths and existing-save capture. No vanilla ascension event or special project is replaced. The fallback has a maximum nominal delay of one in-game month. Repeated checks skip mutation when the portrait is already correct; they never scan all galactic pops or species.

An old save can recover automatically from a retained organic founder. Where the original species has been erased and no country cache exists, automatic identification is deliberately unavailable. Explicit console events `.10` and `.11`, documented in the README, repair the active ascended empire using the player-selected portrait. They are not referenced by any on-action.

### Source review and static checks

- Reviewed the official [4.5.2 release notes](https://store.steampowered.com/news/posts/?appids=281990), including modding changes. No listed removal affects these portrait effects or country hooks. `envoys_add` is present in the available engine modifier dump; the existing Speaker modifier ID is retained.
- Verified the portrait-only effect members, robotic/portrait triggers, species/main/founder scopes, and leader portrait effect against the engine-generated [4.5.1 effect](https://github.com/OldEnt/stellaris-triggers-modifiers-effects-list/blob/1cd4e3dcd386815403a813371a08e23d74e91429/4.5.1_game_effects.log), [trigger](https://github.com/OldEnt/stellaris-triggers-modifiers-effects-list/blob/1cd4e3dcd386815403a813371a08e23d74e91429/4.5.1_game_triggers.log), and [scope](https://github.com/OldEnt/stellaris-triggers-modifiers-effects-list/blob/1cd4e3dcd386815403a813371a08e23d74e91429/4.5.1_game_scopes.log) dumps. A 4.5.2 dump was not available in that reference repository at review time; this is source review, not engine execution.
- Added `scripts/validate_mod.py`. It checks script brace/string structure, the existing localization conventions, the eleven-Rate opposition graph and preserved Builder/Lifeworker and Miner/Lifeworker pairings, hook/event references, descriptor versions, and an allowlist preventing mechanical changes in the new portrait effects. Existing species-trait labels continue to come from the required dependency.
- New events are hidden and require no new UI/localization keys or assets.

### Existing bonus corrections

An exact-ID comparison against the [4.5.1 engine modifier dump](https://github.com/OldEnt/stellaris-triggers-modifiers-effects-list/blob/1cd4e3dcd386815403a813371a08e23d74e91429/4.5.1_game_modifiers.log) identified unsupported IDs in the existing implementation. These are corrected in place, preserving their numeric amounts and Rate associations:

| Existing unsupported ID | Supported replacement |
| --- | --- |
| `category_engineering_research_speed_mult` | `country_engineering_tech_research_speed` |
| `defense_armies_health` | `army_defense_health_mult` |
| `megastructure_build_cost_mult` | `megastructures_cost_mult` |
| `planet_building_build_cost_mult` | `planet_buildings_cost_mult` |
| `pop_growth_speed` | `logistic_growth_mult` |
| `terraforming_speed_mult` | `terraform_speed_mult` |
| `ships_alloys_cost_mult` | `starbase_shipyard_build_alloys_cost_mult` |
| `starbase_damage_mult` | `shipclass_starbase_damage_mult` |

The unsupported generic `planet_district_build_speed_mult` entries are removed. The existing planetary construction-speed modifier and district cost reductions remain; no hardcoded list of district definitions or broad district override is introduced. Lifeworker population development now uses the current logistic-growth modifier, and Engineer ship discounts apply to shipyard alloy construction costs.

`python3 scripts/validate_mod.py --modifiers-log /path/to/game_modifiers.log` additionally validates exact modifier IDs against a supplied engine dump. All 78 unique modifier IDs used by this version resolved in the reviewed 4.5.1 dump. Full 4.5.2 engine behavior and modifier scope application still require the runtime checks below.

### Required 4.5.2 runtime smoke tests

| Case | Expected result |
| --- | --- |
| Standard organic Forerunner completes Synthetic Ascension | Main/founder robotic species regains `forerunner` within one month; synthetic mechanics remain intact. |
| Organic Promethean Warrior completes Synthetic Ascension | Restores `promethean_warrior`, including affected owned leaders; existing names and Rate traits survive. |
| Ascended founder receives another robot-template modification | Portrait returns after the completion hook or monthly fallback; chosen synthetic traits remain. |
| Save/reload before and after ascension | Country cache persists; repeated checks do not regenerate species or rename leaders. |
| Two Forerunner empires use different organic portraits | Each restores its own appearance. |
| Human Ecumene, native Created/Sentinel/Promethean machines, or cybernetic Forerunners | No automatic synthetic portrait repair is applied. |
| Previously ascended save retains an organic founder | Original appearance is recovered automatically. |
| Previously ascended save lost all organic history | No portrait is guessed; the chosen console migration repairs only the active empire. |

For ascension and template cases, compare species class, all species and leader traits, citizenship/rights, assimilation, traditions, resource consumption/assembly, leader names, and authority before and after repair. Include both available vanilla Synthetic Ascension routes/DLC configurations and the user's UI Overhaul Dynamic load order. Static checks cannot verify portrait rendering or engine lifecycle timing.
