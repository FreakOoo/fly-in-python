"""Entry point: load maps, run the pathfinder and print a report."""

import sys

from algo import Scout
from parsing import Config, ConfigParser, ParseError
from simulation import Simulation, SimulationError
from structs import ZoneType

ANSI = {
    "black": 30, "red": 31, "green": 32, "yellow": 33,
    "blue": 34, "magenta": 35, "cyan": 36, "white": 37, "gray": 90,
}
RESET = "\033[0m"


def paint(text: str, color: str | None) -> str:
    """Color text if the zone color is a known ANSI color."""
    if color is None or color not in ANSI:
        return text
    return f"\033[{ANSI[color]}m{text}{RESET}"


def step_cost(config: Config, zone_index: int) -> int:
    """Turns needed to enter a zone."""
    zone = config.zones[zone_index]
    return 2 if zone.zone_type is ZoneType.RESTRICTED else 1


def report(path: str) -> bool:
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

    print(f"drones: {config.nb_drones}, zones: {len(config.zones)}, "
          f"connections: {len(config.connections)}")
    for i, zone in enumerate(config.zones):
        tag = ""
        if i == config.start:
            tag = " [START]"
        elif i == config.end:
            tag = " [END]"
        neighbors = ", ".join(config.zones[n].name for n in zone.neighbors)
        print(f"  {paint(zone.name, zone.color)} "
              f"({zone.x},{zone.y}) {zone.zone_type.value} "
              f"max={zone.max_drones}{tag} -> {neighbors}")

    route = Scout(config).shawty()
    if not route:
        print("no route from start to end")
        return True
    names = [paint(config.zones[i].name, config.zones[i].color)
             for i in route]
    turns = sum(step_cost(config, i) for i in route[1:])
    priority = sum(config.zones[i].zone_type is ZoneType.PRIORITY
                   for i in route)
    print(f"route: {' -> '.join(names)}")
    unit = "turn" if turns == 1 else "turns"
    print(f"single drone: {turns} {unit}, {priority} priority zone(s)")

    try:
        lines = Simulation(config).run()
    except SimulationError as error:
        print(f"simulation error: {error}")
        return True
    print("simulation:")
    for line in lines:
        print(f"  {line}")
    print(f"total: {len(lines)} turns for {config.nb_drones} drones")
    return True


def main() -> None:
    """Run the report on every map given, or on config.txt."""
    paths = sys.argv[1:] or ["config.txt"]
    results = [report(p) for p in paths]
    if len(paths) > 1:
        print(f"\n{sum(results)}/{len(paths)} maps parsed")


if __name__ == "__main__":
    main()
