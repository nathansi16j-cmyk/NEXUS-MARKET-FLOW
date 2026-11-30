
import json
from pathlib import Path
from datetime import datetime, timezone

BASE = Path("docs/data")
HISTORY_FILE = BASE / "odds_history.json"
MIN_DROP_PERCENT = 2.0


def load_json(path):
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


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
            (p.get("name", "") for p in participants
             if p.get("isHome") is True),
            participants[0].get("name", "Unknown")
        )

        away = next(
            (p.get("name", "") for p in participants
             if p.get("isHome") is not True),
            participants[1].get("name", "Unknown")
        )

        league = leagues.get(str(event.get("leagueId")), {})
        zone = zones.get(str(event.get("zoneId")), {})

        match_markets = []

        for market_id in event.get("marketIdList", []):
            market = markets.get(str(market_id), {})
            if not market:
                continue

            market_selections = []

            for selection_id in market.get("selectionIdList", []):
                selection = selections.get(str(selection_id), {})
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


def make_snapshot(matches):
    snapshot = {}

    for match in matches:
        for market in match.get("markets", []):
            for selection in market.get("selections", []):

                key = "|".join([
                    match["mode"],
                    match["event_id"],
                    market["id"],
                    selection["id"]
                ])

                snapshot[key] = {
                    "event": f'{match["home"]} - {match["away"]}',
                    "league": match["league"],
                    "country": match["country"],
                    "mode": match["mode"],
                    "market": market["name"],
                    "selection": selection["name"],
                    "odds": selection["odds"]
                }

    return snapshot


def detect_drops(current, previous):
    drops = []

    for key, item in current.items():
        old = previous.get(key)

        if not old:
            continue

        try:
            old_odds = float(old.get("odds", 0))
            new_odds = float(item["odds"])
        except (ValueError, TypeError):
            continue

        if old_odds <= 1 or new_odds <= 1:
            continue

        if new_odds >= old_odds:
            continue

        drop_percent = ((old_odds - new_odds) / old_odds) * 100

        if drop_percent >= MIN_DROP_PERCENT:
            drops.append({
                **item,
                "previous_odds": old_odds,
                "current_odds": new_odds,
                "drop_percent": round(drop_percent, 2)
            })

    drops.sort(
        key=lambda item: item["drop_percent"],
        reverse=True
    )

    return drops


def main():
    BASE.mkdir(parents=True, exist_ok=True)

    print("NEXUS MARKET ENGINE STARTING")

    live_raw = load_json(BASE / "live.json")
    prematch_raw = load_json(BASE / "prematch.json")

    live = normalize(live_raw, "LIVE")
    prematch = normalize(prematch_raw, "PREMATCH")

    matches = live + prematch

    current_snapshot = make_snapshot(matches)
    previous_snapshot = load_json(HISTORY_FILE)

    drops = detect_drops(current_snapshot, previous_snapshot)

    total_markets = sum(
        len(match["markets"]) for match in matches
    )

    total_selections = sum(
        len(market["selections"])
        for match in matches
        for market in match["markets"]
    )

    now = datetime.now(timezone.utc).isoformat()

    result = {
        "provider": "Stoiximan",
        "updated_at": now,
        "total_matches": len(matches),
        "live_matches": len(live),
        "prematch_matches": len(prematch),
        "total_markets": total_markets,
        "total_selections": total_selections,
        "drops": drops,
        "matches": matches
    }

    save_json(BASE / "normalized.json", result)
    save_json(BASE / "odds_drops.json", drops)
    save_json(HISTORY_FILE, current_snapshot)

    print("LIVE MATCHES:", len(live))
    print("PREMATCH MATCHES:", len(prematch))
    print("TOTAL MARKETS:", total_markets)
    print("TOTAL SELECTIONS:", total_selections)
    print("ODDS DROPS:", len(drops))
    print("HISTORY ENTRIES:", len(current_snapshot))
    print("NEXUS ENGINE COMPLETE")


if __name__ == "__main__":
    main()
