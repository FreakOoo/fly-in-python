"""Data types used by the drone simulation."""

from dataclasses import dataclass
from enum import Enum


@dataclass
class Drone:
    """A drone and the index of the zone it is currently in."""

    name: int
    location: int


class ZoneType(Enum):
    """Kind of zone, using the spelling found in the config file."""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


# from_zone and towards are just names, connections are
# bidirectional, I may rename them to a and b
# ("from" alone is a reserved word in Python)
@dataclass
class Connection:
    """A bidirectional link between two zones."""

    from_zone: int
    towards: int
    max_link_capacity: int


@dataclass
class Zone:
    """A zone of the network."""

    name: str
    x: int
    y: int
    zone_type: ZoneType
    max_drones: int
    color: str | None
    neighbors: list[int]
