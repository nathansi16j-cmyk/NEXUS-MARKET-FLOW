
import os
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

import requests

BASE_URL = (
    "https://zylalabs.com/api/13781/"
    "stoiximan+odds+api/31604/get+data"
)

API_KEY = os.getenv("ZYLA_API_KEY", "").strip()

FILES = {
    "live": "site_live_stoiximan.json",
    "prematch": "site_pregame_stoiximan_soccer.json",
}

OUTPUT_DIR = Path("docs/data")


def download_data(filename):
    response = requests.get(
        BASE_URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Accept": "application/json",
        },
        params={"filename": filename},
        timeout=60,
    )

    response.raise_for_status()
    return response.json()


def main():
    if not API_KEY:
        raise SystemExit("ERROR: ZYLA_API_KEY secret is missing")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = {}

    for name, filename in FILES.items():
        print(f"Downloading {name}: {filename}")

        data = download_data(filename)

        output = OUTPUT_DIR / f"{name}.json"
        output.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        results[name] = {
            "file": filename,
            "saved": str(output),
            "success": True,
        }

        print(f"SUCCESS: {output}")

    metadata = {
        "provider": "Zyla Stoiximan API",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "results": results,
    }

    (OUTPUT_DIR / "status.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("NEXUS DATA DOWNLOAD COMPLETE")


if __name__ == "__main__":
    main()
