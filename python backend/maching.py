from difflib import SequenceMatcher


def similarity(text_a, text_b):
    text_a = (text_a or "").strip().lower()
    text_b = (text_b or "").strip().lower()

    if not text_a or not text_b:
        return 0.0

    return SequenceMatcher(
        None,
        text_a,
        text_b
    ).ratio()


def calculate_match_score(lost_item, found_item):
    name_score = similarity(
        lost_item.get("item_name"),
        found_item.get("item_name")
    )

    location_score = similarity(
        lost_item.get("location"),
        found_item.get("location")
    )

    description_score = similarity(
        lost_item.get("description"),
        found_item.get("description")
    )

    score = (
        name_score * 0.35
        + location_score * 0.30
        + description_score * 0.25
    )

    lost_date = lost_item.get("date_lost")
    found_date = found_item.get("date_found")

    if lost_date and found_date:
        if lost_date == found_date:
            score += 0.10

    return round(score * 100, 2)


if __name__ == "__main__":
    lost = {
        "item_name": "Black wallet",
        "location": "College library",
        "description": "Contains a student ID card",
        "date_lost": "2026-10-25"
    }

    found = {
        "item_name": "Wallet",
        "location": "College library",
        "description": "Black leather wallet found near a table",
        "date_found": "2026-10-25"
    }

    result = calculate_match_score(lost, found)

    print(f"Potential match score: {result}%")