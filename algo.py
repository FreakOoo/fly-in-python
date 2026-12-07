from parsing import Config


class Scout:
    def __init__(self,config: Config)-> None:
          self.config = Config
    def shawty(self)->list[int]:
        #puttin my dickstra here later
        start = self.config.start
        end = self.config.end
        cost = {end: 0}
        next: dict[int, int] = {}
        waitline = [(0,end)]

        while waitline:
            costrn, rn = heapq.heappop(waitline)
            zone = self.config.zones[rn]
            step = 2 if zone.zone_type is ZoneType.RESTRICTED else 1
            for neighbor in zone.neighbors:
                type = self.config.zones[neighbor].zone_type
                if type is ZoneType.BLOCKED:
                    continue
                newcost = costrn + step
                if neighbor not in cost or newcost < cost[neighbor]:
                    cost[neighbor] = newcost
                    next[neighbor] = rn
                    heapq.heappush(waitline, (newcost, neighbor))
            if start not in cost:
                return []
            path = [start]

            


