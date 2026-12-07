"""Entry point of the project."""

# currently this is just for test printing
# I slopped the printout text

from algo import Scout
from parsing import ConfigParser, ParseError
from structs import Drone, Zone, ZoneType


def main() -> None:
    """Print some test objects, then try to read the config."""
    drone = Drone(name=1, location=1)
    zone = Zone(
        name="hub",
        x=0,
        y=0,
        zone_type=ZoneType.NORMAL,
        max_drones=1,
        color=None,
        neighbors=[1, 2],
    )
    print("testing the objets initiated in main \n\n")
    print(f"Drone {drone.name} is currently located in zone "
          f"{drone.location}.")

    print(f"Zone {zone.name} has {len(zone.neighbors)} connections, "
          f"a capacity of {zone.max_drones}, "
          f"and a type of {zone.zone_type.name.title()}.")

    # Print every field of each object automatically:
    print(f"\nFull drone details: {drone}")
    print(f"Full zone details: {zone}")

    try:
        config = ConfigParser("config.txt").read_config()
        print(f"config has {config.nb_drones} drones")
        path = Scout(config).shawty()
        print([config.zones[i].name for i in path])
    except ParseError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
