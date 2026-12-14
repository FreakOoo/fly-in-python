"""Route search through the zones."""

import heapq

from parsing import Config
from structs import ZoneType


class Scout:
    """Find routes in a parsed map."""

    def __init__(self, config: Config) -> None:
        """Keep the map to search."""
        self.config = config

    def shawty(self, avoid: frozenset[int] = frozenset()) -> list[int]:
        """Find the cheapest route with Dijkstra, searching from the end.

        Args:
            avoid: Zone indexes the route must not go through.

        Returns:
            The zone indexes from start to end, or [] if there is no route.
        """
        start = self.config.start
        end = self.config.end
        if self.config.zones[end].zone_type is ZoneType.BLOCKED:
            return []
        # cost is (turns, -priority zones): fewer turns first, then
        # more priority zones on the path
        cost: dict[int, tuple[int, int]] = {end: (0, 0)}
        next: dict[int, int] = {}
        waitline = [((0, 0), end)]

        while waitline:
            costrn, rn = heapq.heappop(waitline)
            if costrn > cost[rn]:
                continue
            zone = self.config.zones[rn]
            step = 2 if zone.zone_type is ZoneType.RESTRICTED else 1
            bonus = -1 if zone.zone_type is ZoneType.PRIORITY else 0
            for neighbor in zone.neighbors:
                type = self.config.zones[neighbor].zone_type
                if type is ZoneType.BLOCKED or neighbor in avoid:
                    continue
                newcost = (costrn[0] + step, costrn[1] + bonus)
                if neighbor not in cost or newcost < cost[neighbor]:
                    cost[neighbor] = newcost
                    next[neighbor] = rn
                    heapq.heappush(waitline, (newcost, neighbor))

        if start not in cost:
            return []
        path = [start]
        while path[-1] != end:
            path.append(next[path[-1]])
        return path

    def cost(self, route: list[int]) -> int:
        """Turns a single drone needs to follow a route."""
        return sum(2 if self.config.zones[i].zone_type is ZoneType.RESTRICTED
                   else 1 for i in route[1:])

    def routes(self, limit: int = 6) -> list[list[int]]:
        """Find the best route, then alternatives that avoid its zones.

        Each found route is searched again with each of its middle zones
        banned in turn, which gives different routes through the map.

        Args:
            limit: Maximum number of routes to return.

        Returns:
            Distinct routes, cheapest first. [] if there is no route.
        """
        best = self.shawty()
        if not best:
            return []
        found = [best]
        i = 0
        while i < len(found) and len(found) < limit:
            for zone in found[i][1:-1]:
                alt = self.shawty(frozenset({zone}))
                if alt and alt not in found:
                    found.append(alt)
            i += 1
        found.sort(key=self.cost)
        return found[:limit]


class Planner:
    """Share the drones between several routes."""

    def __init__(self, config: Config) -> None:
        """Keep the map and a route finder.

        Args:
            config: The parsed config file.
        """
        self.config = config
        self.scout = Scout(config)
        self.link_cap = {
            (min(c.from_zone, c.towards), max(c.from_zone, c.towards)):
            c.max_link_capacity for c in config.connections
        }

    def capacity(self, route: list[int]) -> int:
        """Drones per turn a route can carry: its narrowest point."""
        caps = [self.config.zones[i].max_drones for i in route[1:-1]]
        for a, b in zip(route, route[1:]):
            caps.append(self.link_cap[(min(a, b), max(a, b))])
        return min(caps)

    def assign(self, routes: list[list[int]]) -> list[list[int]]:
        """Give each drone the route where it would arrive first.

        A route that already carries m drones gets the next one in
        cost + m // capacity turns, so busy routes get more expensive.

        Args:
            routes: Candidate routes, cheapest first.

        Returns:
            One route per drone, in drone order.
        """
        costs = [self.scout.cost(r) for r in routes]
        caps = [self.capacity(r) for r in routes]
        load = [0] * len(routes)
        paths: list[list[int]] = []
        for _ in range(self.config.nb_drones):
            best = min(range(len(routes)),
                       key=lambda i: costs[i] + load[i] // caps[i])
            load[best] += 1
            paths.append(routes[best])
        return paths
