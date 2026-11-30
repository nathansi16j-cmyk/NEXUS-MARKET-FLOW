
from collections import defaultdict

def compare_odds(rows):
    groups = defaultdict(list)

    for row in rows:
        key = (
            row["event_id"],
            row["market"],
            row["selection"],
            str(row.get("line", ""))
        )

        odds = float(row["odds"])

        if odds <= 1:
            continue

        groups[key].append(row)

    results = []

    for key, items in groups.items():
        if len(items) < 2:
            continue

        reference = [
            x for x in items
            if x["bookmaker"].lower() != "stoiximan"
        ]

        target = [
            x for x in items
            if x["bookmaker"].lower() == "stoiximan"
        ]

        if not reference or not target:
            continue

        # Remove bookmaker margin using normalized implied probabilities.
        probabilities = [1 / float(x["odds"]) for x in reference]
        total = sum(probabilities)

        if total <= 0:
            continue

        fair_probability = (1 / max(
            float(x["odds"]) for x in reference
        )) / total

        # This is only a provisional comparison.
        # Full market normalization will be implemented
        # when both sides of the market are available.

        for target_row in target:
            target_odds = float(target_row["odds"])
            reference_odds = 1 / fair_probability

            difference = (
                target_odds / reference_odds - 1
            ) * 100

            if difference >= 20:
                results.append({
                    "event_id": key[0],
                    "market": key[1],
                    "selection": key[2],
                    "line": key[3],
                    "stoiximan_odds": target_odds,
                    "reference_odds": round(reference_odds, 3),
                    "difference": round(difference, 2),
                    "score": 60
                })

    return results

def classify_signal(score):
    if score >= 80:
        return "STRONG"

    if score >= 60:
        return "NORMAL"

    return None
