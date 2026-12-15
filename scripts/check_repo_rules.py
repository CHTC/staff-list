#!/usr/bin/env python3
"""Checks the rules that schema/staff.schema.yaml cannot express.

JSON Schema sees one file at a time, so this script covers the rules that
involve file names and the filesystem:

- Staff files are named firstName_lastName.yml (lowercase, underscores).
  A suffix such as _staff_role is allowed for a person's second role.
- The `image` path of every staff file points to a file that exists.
  (The schema already checks that the path is images/firstName_lastName.)

Usage: python scripts/check_repo_rules.py [FILE ...]
With no arguments it checks every .yml file in the repository root.
"""

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
STAFF_NAME = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)+\.yml$")


def check_staff_file(path: Path) -> list[str]:
    errors = []
    if not STAFF_NAME.match(path.name):
        errors.append(f"{path.name}: file name must look like firstName_lastName.yml")

    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return errors + [f"{path.name}: not valid YAML: {exc}"]

    image = data.get("image") if isinstance(data, dict) else None
    if isinstance(image, str) and not (ROOT / image).is_file():
        errors.append(f"{path.name}: image {image} does not exist")
    return errors


def main(argv: list[str]) -> int:
    if argv:
        files = [Path(arg).resolve() for arg in argv]
        files = [f for f in files if f.parent == ROOT and f.suffix in (".yml", ".yaml")]
    else:
        files = sorted(ROOT.glob("*.yml")) + sorted(ROOT.glob("*.yaml"))
    files = [f for f in files if not f.name.startswith(".")]

    errors = []
    for path in files:
        if path.suffix == ".yaml":
            errors.append(f"{path.name}: use the .yml extension")
            continue
        errors.extend(check_staff_file(path))

    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        print(f"\n{len(errors)} problem(s) found.", file=sys.stderr)
        return 1
    print(f"Checked {len(files)} staff file(s): no problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
