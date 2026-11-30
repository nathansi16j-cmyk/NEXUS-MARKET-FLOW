
import json
from pathlib import Path
from datetime import datetime, timezone

BASE = Path("docs/data")
HISTORY_FILE = BASE / "odds_history.json"
MAX_SNAPSHOTS = 500


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def normalize(source, mode):
    data = source.get("data", source)

    events = data.get("events", {})
    markets = data.get("markets", {})
    selections = data.get("selections", {})
    leagues = data.get("leagues", {})
    zones = data.get("zones", {})

    matches = []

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

            outcomes = []

            for selection_id in market.get("selectionIdList", []):
                selection = selections.get(str(selection_id), {})

                try:
                    odds = float(selection.get("price", 0))
                except (TypeError, ValueError):
                    continue

                if odds <= 1:
                    continue

                outcomes.append({
                    "id": str(selection_id),
                    "name": selection.get("name", ""),
                    "full_name": selection.get("fullName", ""),
                    "odds": odds,
                    "handicap": selection.get("handicap")
                })

            if outcomes:
                match_markets.append({
                    "id": str(market_id),
                    "name": market.get("name", ""),
                    "selections": outcomes
                })

        matches.append({
            "event_id": str(event_id),
            "mode": mode,
            "home": home,
            "away": away,
            "league": league.get("name", ""),
            "country": zone.get("name", ""),
            "is_live": bool(event.get("isLive", False)),
            "start_time": event.get("startTime"),
            "score": event.get("liveData", {}).get("score", {}),
            "markets": match_markets
        })

    return matches


def make_snapshot(matches):
    odds = {}

    for match in matches:
        for market in match["markets"]:
            for selection in market["selections"]:
                key = "|".join([
                    match["mode"],
                    match["event_id"],
                    market["id"],
                    selection["id"]
                ])

                odds[key] = {
                    "event_id": match["event_id"],
                    "mode": match["mode"],
                    "home": match["home"],
                    "away": match["away"],
                    "league": match["league"],
                    "market_id": market["id"],
                    "market": market["name"],
                    "selection_id": selection["id"],
                    "selection": selection["name"],
                    "odds": selection["odds"]
                }

    return odds


def detect_drops(current, previous):
    drops = []

    for key, item in current.items():
        old = previous.get(key)
        if not old:
            continue

        try:
            old_odds = float(old["odds"])
            new_odds = float(item["odds"])
        except (KeyError, TypeError, ValueError):
            continue

        if old_odds <= 1 or new_odds >= old_odds:
            continue

        percentage = (old_odds - new_odds) / old_odds * 100

        if percentage >= 2:
            drops.append({
                **item,
                "previous_odds": old_odds,
                "current_odds": new_odds,
                "drop_percent": round(percentage, 2)
            })

    return sorted(
        drops,
        key=lambda item: item["drop_percent"],
        reverse=True
    )


def main():
    BASE.mkdir(parents=True, exist_ok=True)

    print("NEXUS ODDS HISTORY ENGINE STARTING")

    live_raw = load_json(BASE / "live.json")
    prematch_raw = load_json(BASE / "prematch.json")

    live = normalize(live_raw, "LIVE")
    prematch = normalize(prematch_raw, "PREMATCH")
    matches = live + prematch

    current = make_snapshot(matches)
    now = datetime.now(timezone.utc).isoformat()

    old_history = load_json(HISTORY_FILE)

    # Read the previous format only for drop comparison.
    if isinstance(old_history, dict) and "snapshots" not in old_history:
        previous = old_history
        snapshots = []
    else:
        snapshots = old_history.get("snapshots", [])
        previous = snapshots[-1].get("odds", {}) if snapshots else {}

    drops = detect_drops(current, previous)

    # One timestamped snapshot per successful engine execution.
    snapshots.append({
        "timestamp": now,
        "odds": current
    })

    snapshots = snapshots[-MAX_SNAPSHOTS:]

    history = {
        "provider": "Stoiximan",
        "updated_at": now,
        "snapshot_count": len(snapshots),
        "snapshots": snapshots
    }

    result = {
        "provider": "Stoiximan",
        "updated_at": now,
        "total_matches": len(matches),
        "live_matches": len(live),
        "prematch_matches": len(prematch),
        "total_markets": sum(len(m["markets"]) for m in matches),
        "total_selections": sum(
            len(market["selections"])
            for match in matches
            for market in match["markets"]
        ),
        "drops": drops,
        "matches": matches
    }

    save_json(BASE / "normalized.json", result)
    save_json(BASE / "odds_drops.json", drops)
    save_json(HISTORY_FILE, history)

    print("LIVE MATCHES:", len(live))
    print("PREMATCH MATCHES:", len(prematch))
    print("SELECTIONS:", len(current))
    print("HISTORY SNAPSHOTS:", len(snapshots))
    print("ODDS DROPS:", len(drops))
    print("NEXUS HISTORY ENGINE COMPLETE")


if __name__ == "__main__":
    main()
