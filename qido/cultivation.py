"""Cultivation paths and realm progression."""

CULTIVATOR_REALMS = [
    (0, "Qi Refining"),
    (100, "Foundation Establishment"),
    (500, "Core Formation (Golden Core)"),
    (1_500, "Nascent Soul"),
    (5_000, "Soul Formation"),
    (10_000, "Void Refinement"),
    (20_000, "Body Integration"),
    (40_000, "Mahayana"),
    (80_000, "Tribulation Transcendence"),
]

MARTIAL_ARTIST_REALMS = [
    (0, "Third-Rate"),
    (100, "Second-Rate"),
    (500, "First-Rate"),
    (1_500, "Peak Realm"),
    (5_000, "Supreme Peak (Transcendent)"),
    (10_000, "Evolutionary Realm"),
    (20_000, "Mystic Realm (Profound Realm)"),
    (40_000, "Life and Death Realm"),
    (80_000, "Nature Realm"),
]

PATHS = {
    "cultivator": ("Cultivator", CULTIVATOR_REALMS),
    "martial artist": ("Martial Artist", MARTIAL_ARTIST_REALMS),
}


def get_realm(total_qi: int, path: str) -> str:
    """Return the current realm for a cultivation path."""
    if type(total_qi) is not int or total_qi < 0:
        raise ValueError("Total Qi must be a non-negative integer.")
    if not isinstance(path, str):
        raise ValueError("Cultivation path must be a string.")

    normalized_path = path.lower()
    if normalized_path not in PATHS:
        raise ValueError(f"Unknown cultivation path: {path}")

    realms = PATHS[normalized_path][1]
    current_realm = realms[0][1]

    for threshold, realm in realms:
        if total_qi >= threshold:
            current_realm = realm
        else:
            break

    return current_realm
