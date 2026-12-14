
"""Turn-by-turn simulation of the drones."""

from algo import Planner, Scout
from parsing import Config
from structs import Drone, State, ZoneType


class SimulationError(Exception):
    """The simulation cannot finish."""


class Simulation:
    """Move all drones to the end zone, one turn at a time."""

    def __init__(self, config: Config, multi: bool = True) -> None:
        """Plan a route per drone and set up the zones.

        Args:
            config: The parsed map.
            multi: Use several routes, or only the cheapest one.
        """
        self.config = config
        self.tick = 0
        scout = Scout(config)
        routes = scout.routes() if multi else [scout.shawty()]
        self.route = routes[0] if routes else []
        paths = Planner(config).assign(routes) if self.route else []
        self.drones = [Drone(name=i + 1, location=config.start)
                       for i in range(config.nb_drones)]
        for drone, path in zip(self.drones, paths):
            drone.path = path
        self.occupants: list[list[int]] = [[] for _ in config.zones]
        self.occupants[config.start] = [d.name for d in self.drones]
        self.pending = [0] * len(config.zones)
        self.link_use: dict[tuple[int, int], int] = {}
        self.link_cap = {
            self._link(c.from_zone, c.towards): c.max_link_capacity
            for c in config.connections
        }

    @staticmethod
    def _link(a: int, b: int) -> tuple[int, int]:
        """Return a link key that ignores direction."""
        return (a, b) if a < b else (b, a)

    def _has_room(self, zone: int) -> bool:
        """Tell if one more drone fits in a zone."""
        if zone in (self.config.start, self.config.end):
            return True
        taken = len(self.occupants[zone]) + self.pending[zone]
        return taken < self.config.zones[zone].max_drones

    def _link_free(self, a: int, b: int) -> bool:
        """Tell if a link can take one more drone this turn."""
        key = self._link(a, b)
        return self.link_use.get(key, 0) < self.link_cap[key]

    def _use_link(self, a: int, b: int) -> None:
        """Count one drone crossing a link this turn."""
        key = self._link(a, b)
        self.link_use[key] = self.link_use.get(key, 0) + 1

    def _settle(self, drone: Drone) -> None:
        """Deliver a drone at the end, or park it in its zone."""
        if drone.location == self.config.end:
            drone.state = State.DONE
        else:
            drone.state = State.WAIT
            self.occupants[drone.location].append(drone.name)

    def step(self) -> list[str]:
        """Play one turn.

        Returns:
            The moves of this turn, like 'D1-roof1'.
        """
        self.tick += 1
        self.link_use = {}
        zones = self.config.zones
        moves: dict[int, str] = {}
        waiting = [d for d in self.drones if d.state is State.WAIT]

        for drone in self.drones:
            if drone.state is not State.INTRANS or drone.destination is None:
                continue
            self._use_link(drone.location, drone.destination)
            self.pending[drone.destination] -= 1
            drone.location = drone.destination
            drone.destination = None
            drone.progress += 1
            self._settle(drone)
            moves[drone.name] = zones[drone.location].name

        waiting.sort(key=lambda d: (len(d.path) - d.progress, d.name))
        for drone in waiting:
            here = drone.location
            nxt = drone.path[drone.progress + 1]
            if not self._has_room(nxt) or not self._link_free(here, nxt):
                continue
            self.occupants[here].remove(drone.name)
            self._use_link(here, nxt)
            if zones[nxt].zone_type is ZoneType.RESTRICTED:
                drone.state = State.INTRANS
                drone.destination = nxt
                self.pending[nxt] += 1
                moves[drone.name] = f"{zones[here].name}-{zones[nxt].name}"
            else:
                drone.location = nxt
                drone.progress += 1
                self._settle(drone)
                moves[drone.name] = zones[nxt].name

        return [f"D{name}-{moves[name]}" for name in sorted(moves)]

    def run(self) -> list[str]:
        """Play turns until every drone is delivered.

        Returns:
            One line of moves per turn.

        Raises:
            SimulationError: If there is no route or it gets stuck.
        """
        if not self.route:
            raise SimulationError("no route from start to end")
        limit = 4 * (len(self.drones) + len(self.config.zones)) + 10
        lines: list[str] = []
        while any(d.state is not State.DONE for d in self.drones):
            if self.tick >= limit:
                raise SimulationError(f"stuck after {self.tick} turns")
            lines.append(" ".join(self.step()))
        return lines

    @classmethod
    def best(cls, config: Config) -> tuple["Simulation", list[str]]:
        """Run multi-route and single-route, and keep the faster.

        Args:
            config: The parsed map.

        Returns:
            The winning simulation and its turn lines.

        Raises:
            SimulationError: If neither version finishes.
        """
        results = []
        for multi in (True, False):
            sim = cls(config, multi)
            try:
                results.append((sim, sim.run()))
            except SimulationError as error:
                last = error
        if not results:
            raise last
        return min(results, key=lambda r: len(r[1]))
