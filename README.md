# ETS2 Mods · XP & Money

Build an economy mod for **Euro Truck Simulator 2** from your own game files. Choose a truck preset for 1.61 or 1.62, or try the experimental 1.62 coach rewards. The Python builder runs offline and writes one local `.scs` package.

## Downloads

**Ready-to-install .scs files are unavailable for all three presets.** The original packages contain third-party artwork and SCS game definitions. I have not verified redistribution permission for that material. There are no ready-made files on the [Releases page](https://github.com/GKExpo/ETS-2-Mods/releases).

**[Download the offline builder (ZIP)](https://github.com/GKExpo/ETS-2-Mods/archive/refs/heads/main.zip)** · [Build and install](#build-and-install) · [Source](build.py) · [Report an issue](https://github.com/GKExpo/ETS-2-Mods/issues/new)

The ZIP contains Python source, tests and documentation. Extract it outside the game and follow the instructions below. Only the locally generated .scs file goes in your mod folder. You need your own matching game definitions. No original third-party mod download is needed.

| Preset | Local output under `dist/` | Package status |
| --- | --- | --- |
| Trucks 1.61 | `xp-money-1.61-trucks.scs` | Local build only |
| Trucks 1.62 | `xp-money-1.62-trucks.scs` | Local build only |
| Trucks and Coaches 1.62 | `xp-money-1.62-trucks-coaches.scs` | Experimental, local build only |


![Trailer delivery showing 999,999 XP for two manual parking options and zero for skipping](images/parking.jpg)

*The two manual parking choices offer 999,999 XP each. Skipping parking offers zero.*

## Choose one build

| Preset | Target files | What changes |
| --- | --- | --- |
| Trucks | 1.61 | Higher freight, cargo and driver income. Free garage purchases and upgrades. Manual parking bonuses for single and double trailers. |
| Trucks | 1.62 | The same settings applied to the revised 1.62 truck definitions. |
| Trucks and Coaches | 1.62 only | All truck changes plus experimental coach satisfaction XP and revenue bonuses for three coach skills. |

All three presets set the loading parking bonus to 1,500 XP and the starting balance for a **new normal profile** to €999,999. Existing balances stay as they are. Coach rewards depend on the route, skills and passenger satisfaction. The coach preset leaves the level thresholds alone.

| Freight market | Coach contracts |
| --- | --- |
| [![Truck jobs and their boosted prices per kilometre](images/freight.jpg)](images/freight.jpg) | [![Passenger contracts with higher revenue per kilometre](images/coaches.jpg)](images/coaches.jpg) |

These are gameplay captures from the November 2026 adaptation work. They illustrate the settings. Payouts vary and these captures predate the public builder.

## Build and install

**Use a separate test profile and back up your saves first.** Removing a mod does not reverse earned XP, unlocked levels or money. These presets deliberately change progression by large amounts.

1. Download and unzip the builder. Install [Python 3.10 or newer](https://www.python.org/downloads/) and the [official SCS Game Archive Extractor for 1.55+](https://modding.scssoft.com/wiki/Documentation/Tools/Game_Archive_Extractor). The builder needs only Python's standard library.
2. Find your own ETS2 installation in Steam with **Manage → Browse local files**. Use the extractor on a copy of `def.scs` in an empty working folder outside the game. For example, in PowerShell, with the extractor and archive copy in that folder, run the following command.

   ```powershell
   .\scs_extractor.exe .\def.scs C:\ETS2\clean
   ```

3. Check that `C:\ETS2\clean\def` contains `economy_data.sii` and `initial_save\normal\game.sii`. The coach option also needs `bus_economy_data.sii` and `skill_data.sii` under `def`, plus the coach content in your game. If either file is missing, use the truck preset.
4. Open PowerShell in the folder containing [build.py](build.py). Run **one** command matching your installed version and extracted files.

   ```powershell
   # Trucks for 1.61
   python build.py C:\ETS2\clean --version 1.61

   # Trucks for 1.62
   python build.py C:\ETS2\clean --version 1.62

   # Trucks and Coaches for 1.62
   python build.py C:\ETS2\clean --version 1.62 --coaches
   ```

5. With ETS2 closed, copy the printed file from `dist` to your profile's `Documents\Euro Truck Simulator 2\mod` folder. Leave the game installation, original archives and saves untouched.
6. Open [Mod Manager](https://modding.scssoft.com/wiki/Documentation/Engine/Mod_manager), activate one **XP & Money** package and confirm changes. Disable older variants and other mods that replace the same economy, starting profile or skill files. Load order cannot combine two replacements for the same file.
7. Try a local delivery on your test profile and check the manual parking choices. To roll back, disable the package and restore the pre-mod save.

## Compatibility and troubleshooting

The builder checks the exact source revisions against the archived clean definitions after normalizing encoding and line endings. A game update within the same version family can change those files. Each package declares only its target version family in the manifest.

| Problem | What to check |
| --- | --- |
| Unsupported or modified file | Extract a clean matching build into a new folder. If it still fails, include the reported checksum in an issue. |
| Missing file | Pass the folder **containing** `def`. Check the listed inputs for your preset. |
| Output already exists | Move the earlier `.scs` out of `dist` before rebuilding. |
| No bonus or conflicting behavior | Check the active profile, disable overlapping mods and choose manual parking. Check `game.log.txt` for definition errors. |

### Validation

The three builds passed archive integrity, manifest and value checks using local extracted definitions. Their active SII settings matched the corresponding archived adaptations. The public builder has **no fresh in-game test**. Multiplayer and other game revisions are unverified.

Run `python -m unittest -v` for [tests](test_build.py). The three integration cases run when you set `ETS2_161`, `ETS2_162` and `ETS2_COACHES` to matching extraction folders. Otherwise they are skipped.

[Report a bug](https://github.com/GKExpo/ETS-2-Mods/issues/new) with the game build, preset, Python version, command, expected result, actual result and any relevant error lines. Redact personal information and omit saves, game files and complete logs.

### Why there are no prebuilt downloads

All three archived adaptations retain the same icon as SımorxModding’s version 1.1. The two truck packages also include the game’s economy and initial profile definitions. The coach package adds bus economy, XP and skill definitions. Republishing those packages would need permission covering the original creator’s material and the included SCS Software files.

Replacing artwork and writing a new manifest still leaves full definitions in the output. A minimal replacement with just a handful of bonuses could discard unrelated economy settings. I have not verified an additive override for every affected value. The local builder changes the relevant fields in a matching copy and keeps the resulting game data on your machine.

The archived 1.62 truck manifest listed 1.61 as well. Its economy file differs from the archived 1.61 build. Use the matching preset for each version. The coach preset uses the adjusted satisfaction reward. These are file checks, not a new playtest.

## Changelog

- **Download guide** · Documented local output names and the redistribution status of each preset.

- **1.61** · Adapted the truck economy and new-profile settings to 1.61 definitions.
- **1.62** · Updated truck settings for the revised game files. Added an experimental coach variant and adjusted its satisfaction XP.
- **Public builder** · Reconstructed the three presets as repeatable local patches. Added input checks, narrow version declarations and tests. Omitted the unchanged coach level table.

## Credits and redistribution

- **SımorxModding** created the original *XP 999999 + Money* mod, credited in its version 1.1 manifest.
- **Shardul Kamble ([GKExpo](https://github.com/GKExpo))** adapted the settings and captured the gameplay shown here. The public Python tooling was developed with OpenAI Codex.
- **SCS Software** owns Euro Truck Simulator 2 and its game content. This is an independent fan project.

The original mod did not include a redistribution license in the inspected package. This repository ships the patch code, documentation and gameplay captures only. No original icon, third-party mod archive, extracted game definition or DLC is included. Keep the generated packages local. There are no prebuilt releases. No separate redistribution license is granted for the project files.
