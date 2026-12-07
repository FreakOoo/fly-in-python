"""Creation of the drones (not finished)."""

from parsing import Config
from structs import Drone


class Initializer:
    """Set up the simulation from a parsed config."""

    def initialize(self, config: Config) -> None:
        """Create one drone for each drone listed in the config.

        Args:
            config: The parsed config file.
        """
        for drone_id in range(config.nb_drones):
            # still need to make create
            # the idea is, get config from read_config()
            # then look at n_drones in the hashmap
            # say for that n, make drone objects with location 0
            # or hub, and their name ascending integers
            # or philosopher names as a meme and also have then
            # have an ascending Id.
            Drone(name=drone_id + 1, location=0)
