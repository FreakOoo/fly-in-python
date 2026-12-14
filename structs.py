"""Data types used by the drone simulation."""
from dataclasses import dataclass, field
from enum import Enum


class State(Enum):

    WAIT = "waiting"
    INTRANS = "in_transit"
    DONE = "delivered"


@dataclass
class Drone:

    name: int
    location: int
    state: State = State.WAIT
    progress: int = 0
    destination: int | None = None
    path: list[int] = field(default_factory=list)


class ZoneType(Enum):

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


@dataclass
class Connection:

    from_zone: int
    towards: int
    max_link_capacity: int


@dataclass
class Zone:

    name: str
    x: int
    y: int
    zone_type: ZoneType
    max_drones: int
    color: str | None
    neighbors: list[int]
