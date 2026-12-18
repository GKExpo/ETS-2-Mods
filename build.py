"""Build a local ETS2 economy mod from matching, unmodified game definitions."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ECONOMY = "def/economy_data.sii"
PROFILE = "def/initial_save/normal/game.sii"
BUS = "def/bus_economy_data.sii"
SKILLS = "def/skill_data.sii"

# Checksums of clean source files, normalized to UTF-8 without BOM and LF endings.
VERSIONS = {
    "1.61": "93c6418ae8eba789242e001352bb0be95d562381f6be62723628ea34c4bfccf6",
    "1.62": "268af2d8918a88c01ab703aaab5d40757cd93622d4fca716f54c1304ca2d7c44",
}
PROFILE_HASH = "289c46155230c1157278925f28a460ccb5164f5398d24bf70dbb34c7e92a5b1d"
BUS_HASH = "77f10adc890d85486a8275f1d6dbd68fa57519f9217a14d6561f840a6289b04e"
SKILLS_HASH = "7779de88b02524228678114602aa9c919ae664d337857b6a2885e2a0f7159cb5"

TRUCK = {
    "revenue_per_km_base": 150,
    "price_small_garage": 0,
    "price_garage_upgrade": 0,
    "garage_prod_plan_tiny": 0,
    "garage_prod_plan_small": 0,
    "garage_prod_plan_large": 0,
    "driver_revenue_coef_per_km": 1000,
    "fixed_revenue": 1000,
    "revenue_coef_per_km": 1000,
    "cargo_market_revenue_coef_per_km": 2000,
    "exp_park_load_bonus": 1500,
}
for trailer in ("", "double_"):
    for difficulty in ("", "_medium", "_hard"):
        TRUCK[f"exp_park_{trailer}bonus{difficulty}"] = 999999


def read_clean(root, name, expected):
    text = (root / name).read_text(encoding="utf-8-sig")
    actual = sha256(text.encode()).hexdigest()
    if actual != expected:
        raise ValueError(f"Unsupported or modified {name} (SHA-256 {actual}). "
                         "Check your game version and use a clean extraction.")
    return text


def replace_value(text, key, value, count=1):
    pattern = rf"(?m)^([ \t]*{re.escape(key)}:[ \t]*)[\d.]+(?=[ \t]*(?:#|$))"
    result, found = re.subn(pattern, lambda m: m[1] + str(value), text)
    if found != count:
        raise ValueError(f"Expected {count} occurrences of {key}, found {found}")
    return result


def coach_skills(text):
    for skill in ("long_duty", "sat_decrease", "low_accel"):
        header = rf"skill_percentage_increase : \.skills\.{skill}\.revenue"
        pattern = rf"(?m)^{header}\s*\{{[^{{}}]*\}}"
        text, found = re.subn(pattern, lambda m: replace_value(
            m[0], "percentage_increase_per_rank[]", "10000.0", 3), text)
        if found != 1:
            raise ValueError(f"Unexpected number of revenue blocks for {skill}")
    return text


def coach_bonus(text):
    if re.search(r"(?m)^\s*exp_satisfaction:", text):
        raise ValueError("Coach bonus already present")
    result, found = re.subn(
        r"(?m)^(bus_economy_data : bus_economy\.data\s*\{)$",
        r"\1\n\texp_satisfaction: 16735", text)
    if found != 1:
        raise ValueError("Unexpected coach economy format")
    return result


def build(root, version, coaches, output):
    if coaches and version != "1.62":
        raise ValueError("Coaches require 1.62 definitions")
    economy = read_clean(root, ECONOMY, VERSIONS[version])
    for key, value in TRUCK.items():
        economy = replace_value(economy, key, value)
    profile = read_clean(root, PROFILE, PROFILE_HASH)
    files = {
        ECONOMY: economy,
        PROFILE: replace_value(profile, "money_account", 999999),
    }
    if coaches:
        files[BUS] = coach_bonus(read_clean(root, BUS, BUS_HASH))
        files[SKILLS] = coach_skills(read_clean(root, SKILLS, SKILLS_HASH))

    mode = "Trucks and Coaches" if coaches else "Trucks"
    files["manifest.sii"] = f'''SiiNunit
{{
mod_package : .package_name
{{
    package_version: "{version}"
    display_name: "XP & Money - {mode} {version}"
    author: "GKExpo (inspired by SımorxModding)"
    category[]: "other"
    description_file: "description.txt"
    compatible_versions[]: "{version}.*"
}}
}}
'''
    files["description.txt"] = (
        "Manual parking XP, higher truck revenue, free garage purchases and "
        "upgrades, and extra starting money for new normal profiles."
        + (" Includes experimental coach rewards." if coaches else "")
    )
    # Validate all inputs before writing. Exclusive creation protects existing builds.
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", compression=ZIP_STORED) as archive:
        for name, text in files.items():
            archive.writestr(ZipInfo(name), text.encode())
    with ZipFile(output) as archive:
        if archive.testzip() or set(archive.namelist()) != set(files):
            raise ValueError("Archive verification failed")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Extraction folder containing def/")
    parser.add_argument("--version", choices=VERSIONS, required=True)
    parser.add_argument("--coaches", action="store_true", help="Include coach rewards")
    args = parser.parse_args()
    variant = "trucks-coaches" if args.coaches else "trucks"
    path = Path("dist") / f"xp-money-{args.version}-{variant}.scs"
    try:
        print(build(args.root, args.version, args.coaches, path))
    except FileExistsError:
        parser.error(f"{path} exists. Move the previous build before rebuilding.")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
