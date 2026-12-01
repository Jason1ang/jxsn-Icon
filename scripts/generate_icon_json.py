#!/usr/bin/env python3
"""Generate icon.json from image files under icons/."""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT / "icons"
OUTPUT_FILE = ROOT / "icon.json"

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".svg"}


def main() -> None:
    repository = os.environ.get("GITHUB_REPOSITORY")
    if not repository or "/" not in repository:
        raise SystemExit(
            "GITHUB_REPOSITORY must be set to owner/repository, "
            "or set it in the script's repository configuration."
        )

    branch = os.environ.get("GITHUB_REF_NAME", "main")
    icons = []

    if ICONS_DIR.exists():
        for path in sorted(ICONS_DIR.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            relative_path = path.relative_to(ROOT).as_posix()
            encoded_path = "/".join(
                __import__("urllib.parse", fromlist=["quote"]).quote(part)
                for part in relative_path.split("/")
            )
            icons.append(
                {
                    "name": path.stem,
                    "url": (
                        f"https://raw.githubusercontent.com/"
                        f"{repository}/{branch}/{encoded_path}"
                    ),
                }
            )

    document = {
        "name": repository.split("/", 1)[1],
        "icons": icons,
    }

    OUTPUT_FILE.write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {OUTPUT_FILE} with {len(icons)} icon(s).")


if __name__ == "__main__":
    main()
