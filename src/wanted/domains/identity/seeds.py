from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RoleSeed:
    role_key: str
    display_name: str
    description: str
    is_active: bool = True


PARTICIPANT_ROLES: tuple[RoleSeed, ...] = (
    RoleSeed("seeker", "Seeker", "Creates Wants and evaluates Matches and Offers."),
    RoleSeed("finder", "Finder", "Hunts for solutions and submits evidence-backed Matches."),
    RoleSeed(
        "provider", "Provider", "Represents a business or professional that can fulfill demand."
    ),
    RoleSeed("admin", "Admin", "Operates platform configuration, economics, and governance."),
    RoleSeed("moderator", "Moderator", "Works trust, safety, reports, disputes, and enforcement."),
    RoleSeed(
        "future_agent",
        "Future AI Agent",
        "Reserved participant role for later AI Agent participation; inactive at launch.",
        is_active=False,
    ),
)
