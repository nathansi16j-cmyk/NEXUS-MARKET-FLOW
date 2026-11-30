
import json
from pathlib import Path
from datetime import datetime, timezone

BASE = Path("docs/data")


def load_json(name):
    path = BASE / name
    if not path.exists():
        return {}

    with path.open(encoding="utf-8") as f:
        return json.load(f)


def normalize(source, mode):
    root = source.get("data", source)

    events = root.get("events", {})
    markets = root.get("markets", {})
    selections = root.get("selections", {})
    leagues = root.get("leagues", {})
    zones = root.get("zones", {})

    output = []

    for event_id, event in events.items():
        if event.get("sportId") != "FOOT":
            continue

        participants = event.get("participants", [])
        if len(participants) < 2:
            continue

        home = next(
            (p.get("name") for p in participants if p.get("isHome")),
            participants[0].get("name", "Unknown")
        )

        away = next(
            (p.get("name") for p in participants if not p.get("isHome")),
            participants[1].get("name", "Unknown")
        )

        league = leagues.get(str(event.get("leagueId")), {})
        zone = zones.get(str(event.get("zoneId")), {})

        match_markets = []

        for market_id in event.get("marketIdList", []):
            market = markets.get(str(market_id))
            if not market:
                continue

            market_selections = []

            for selection_id in market.get("selectionIdList", []):
                selection = selections.get(str(selection_id))
                if not selection:
                    continue

                try:
                    price = float(selection.get("price", 0))
                except (ValueError, TypeError):
                    continue

                if price <= 1:
                    continue

                market_selections.append({
                    "id": str(selection_id),
                    "name": selection.get("name", ""),
                    "full_name": selection.get("fullName", ""),
                    "odds": price,
                    "handicap": selection.get("handicap"),
                    "type_id": selection.get("typeId")
                })

            if market_selections:
                match_markets.append({
                    "id": str(market_id),
                    "name": market.get("name", ""),
                    "type": market.get("type", ""),
                    "handicap": market.get("handicap"),
                    "selections": market_selections
                })

        live_data = event.get("liveData", {})

        output.append({
            "event_id": str(event_id),
            "mode": mode,
            "home": home,
            "away": away,
            "league": league.get("name", ""),
            "country": zone.get("name", ""),
            "is_live": bool(event.get("isLive", False)),
            "start_time": event.get("startTime"),
            "score": live_data.get("score", {}),
            "markets": match_markets
        })

    return output


def main():
    all_matches = []

    for mode, filename in [
        ("LIVE", "live.json"),
        ("PREMATCH", "prematch.json")
    ]:
        raw = load_json(filename)
        matches = normalize(raw, mode)
        all_matches.extend(matches)
        print(f"{mode}: {len(matches)} football matches")

    result = {
        "provider": "Stoiximan",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total_matches": len(all_matches),
        "matches": all_matches
    }

    (BASE / "normalized.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("NEXUS ENGINE COMPLETE")
    print("TOTAL MATCHES:", len(all_matches))


if __name__ == "__main__":
    main()
