from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CategorySeed:
    slug: str
    name: str
    description: str
    sort_order: int


LAUNCH_CATEGORIES: tuple[CategorySeed, ...] = (
    CategorySeed(
        "vehicles",
        "Vehicles",
        "Cars, trucks, commercial vehicles, rare vehicles, dealers, brokers, and related services.",
        10,
    ),
    CategorySeed(
        "hard-to-find-collectibles",
        "Hard-to-Find and Collectibles",
        "Discontinued products, rare items, memorabilia, parts, tools, and specialty goods.",
        20,
    ),
    CategorySeed(
        "local-services",
        "Local Services",
        "Contractors, repairs, installations, commercial services, and local professionals.",
        30,
    ),
    CategorySeed(
        "equipment-business-sourcing",
        "Equipment and Business Sourcing",
        "Equipment, machinery, commercial assets, small businesses, routes, and local operations.",
        40,
    ),
)
