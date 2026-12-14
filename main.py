"""Entry point: load maps, run the pathfinder and print a report."""

import sys

from algo import Scout
from parsing import Config, ConfigParser, ParseError
from render import Renderer
from simulation import Simulation, SimulationError
from structs import ZoneType


def step_cost(config: Config, zone_index: int) -> int:
    """Turns needed to enter a zone."""
    zone = config.zones[zone_index]
    return 2 if zone.zone_type is ZoneType.RESTRICTED else 1


def report(path: str, color: bool) -> bool:
    """Parse one map and print what the pathfinder finds.

    Returns:
        True if the map parsed, False on a parse error.
    """
    print(f"\n=== {path} ===")
    try:
        config = ConfigParser(path).read_config()
    except ParseError as error:
        print(f"parse error: {error}")
        return False

    art = Renderer(config, color)
    print(f"drones: {config.nb_drones}, zones: {len(config.zones)}, "
          f"connections: {len(config.connections)}")
    for i, zone in enumerate(config.zones):
        tag = ""
        if i == config.start:
            tag = " [START]"
        elif i == config.end:
            tag = " [END]"
        neighbors = ", ".join(config.zones[n].name for n in zone.neighbors)
        print(f"  {art.zone(zone.name)} "
              f"({zone.x},{zone.y}) {zone.zone_type.value} "
              f"max={zone.max_drones}{tag} -> {neighbors}")

    route = Scout(config).shawty()
    if not route:
        print("no route from start to end")
        return True
    names = [art.zone(config.zones[i].name) for i in route]
    turns = sum(step_cost(config, i) for i in route[1:])
    priority = sum(config.zones[i].zone_type is ZoneType.PRIORITY
                   for i in route)
    print(f"route: {' -> '.join(names)}")
    unit = "turn" if turns == 1 else "turns"
    print(f"single drone: {turns} {unit}, {priority} priority zone(s)")

    try:
        sim, lines = Simulation.best(config)
    except SimulationError as error:
        print(f"simulation error: {error}")
        return True
    print("simulation:")
    for number, line in enumerate(lines, 1):
        print(art.turn(number, line))
    used = len({tuple(d.path) for d in sim.drones})
    print(f"routes used: {used}")
    print(f"total: {art.summary(lines, config.nb_drones)}")
    return True


def main() -> None:
    """Run the report on every map given, or on config.txt."""
    args = sys.argv[1:]
    color = sys.stdout.isatty() and "--plain" not in args
    paths = [a for a in args if a != "--plain"] or ["config.txt"]
    results = [report(p, color) for p in paths]
    if len(paths) > 1:
        print(f"\n{sum(results)}/{len(paths)} maps parsed")


if __name__ == "__main__":
    main()
