"""Route search through the zones."""

import heapq

from parsing import Config
from structs import ZoneType


class Scout:
    """Find routes in a parsed map."""

    def __init__(self, config: Config) -> None:
        """Keep the map to search."""
        self.config = config

    def shawty(self) -> list[int]:
        """Find the cheapest route with Dijkstra, searching from the end.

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
                if type is ZoneType.BLOCKED:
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
