"""Data types used by the drone simulation."""

from dataclasses import dataclass, field
from enum import Enum


class State(Enum):
    """What a drone is doing."""

    WAIT = "waiting"
    INTRANS = "in_transit"
    DONE = "delivered"


@dataclass
class Drone:
    """A drone, its position and its route."""

    name: int
    location: int
    state: State = State.WAIT
    progress: int = 0
    destination: int | None = None
    path: list[int] = field(default_factory=list)


class ZoneType(Enum):
    """Kind of zone, as spelled in the config file."""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


@dataclass
class Connection:
    """A two-way link between two zones."""

    from_zone: int
    towards: int
    max_link_capacity: int


@dataclass
class Zone:
    """A zone of the map."""

    name: str
    x: int
    y: int
    zone_type: ZoneType
    max_drones: int
    color: str | None
    neighbors: list[int]
