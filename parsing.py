"""Parser for the map configuration file."""

import re
from dataclasses import dataclass

from structs import Connection, Zone, ZoneType


class ParseError(Exception):
    """The config file cannot be read or is invalid."""


@dataclass
class Config:
    """Everything described by a config file."""

    nb_drones: int
    zones: list[Zone]
    connections: list[Connection]
    start: int
    end: int


class ConfigParser:
    """Read a config file and check its syntax."""

    def __init__(self, path: str) -> None:
        """Remember which file to parse.

        Args:
            path: Location of the config file.
        """
        self.path = path

    def _load_file(self) -> str:
        """Return the whole content of the config file.

        Raises:
            ParseError: If the file cannot be read.
        """
        try:
            with open(self.path, encoding="utf-8") as file:
                return file.read()
        except (OSError, UnicodeDecodeError) as error:
            raise ParseError(f"cannot read {self.path}: {error}") from error

    @staticmethod
    def _is_skippable(line: str) -> bool:
        """Tell whether a stripped line is empty or a comment."""
        return not line or line.startswith("#")

    @staticmethod
    def _strip_comment(line: str) -> str:
        """Remove a comment: a '#' at the start or after a space."""
        return re.split(r"(?:^|\s)#", line, maxsplit=1)[0].strip()

    @staticmethod
    def _split_line(line: str, line_no: int) -> tuple[str, str]:
        """Split a line into its prefix and the rest, around the first ':'.

        Raises:
            ParseError: If the line has no ':'.
        """
        prefix, separator, rest = line.partition(":")
        if not separator:
            raise ParseError(f"line {line_no}: missing ':' in '{line}'")
        return prefix.strip(), rest.strip()

    @staticmethod
    def _parse_int(value: str, line_no: int, what: str) -> int:
        """Convert a string to an integer.

        Args:
            value: Text to convert.
            line_no: Line it comes from.
            what: Name of the value, used in the error message.

        Raises:
            ParseError: If the value is not an integer.
        """
        error = f"line {line_no}: invalid {what} '{value}'"
        # int() alone would also accept "1_000"
        if not re.fullmatch(r"[+-]?[0-9]+", value):
            raise ParseError(error)
        try:
            return int(value)
        except ValueError as cause:  # too many digits
            raise ParseError(error) from cause

    def _parse_positive(self, value: str, line_no: int, what: str) -> int:
        """Convert a string to an integer greater than zero.

        Raises:
            ParseError: If the value is not a positive integer.
        """
        number = self._parse_int(value, line_no, what)
        if number <= 0:
            raise ParseError(f"line {line_no}: {what} must be positive")
        return number

    @staticmethod
    def _split_metad(
        remainder: str, line_no: int, allowed: tuple[str, ...]
    ) -> tuple[str, dict[str, str]]:
        """Separate a definition from its optional [key=value ...] block.

        Args:
            remainder: Text after the ':'.
            line_no: Line it comes from.
            allowed: Keys accepted on this kind of line.

        Returns:
            The text before the block, and the metadata.

        Raises:
            ParseError: If the block is malformed, or has an unknown or
                repeated key.
        """
        open_index = remainder.find("[")
        if open_index == -1:
            if "]" in remainder:
                raise ParseError(f"line {line_no}: missing '['")
            return remainder, {}
        if not remainder.endswith("]"):
            raise ParseError(
                f"line {line_no}: metadata block must end with ']'")
        definition = remainder[:open_index].strip()
        block = remainder[open_index + 1:-1]
        if "[" in block or "]" in block or "]" in definition:
            raise ParseError(f"line {line_no}: unexpected bracket")
        metadata: dict[str, str] = {}
        for token in block.split():
            key, _, value = token.partition("=")
            if not key or not value or "=" in value:
                raise ParseError(
                    f"line {line_no}: bad metadata '{token}'")
            if key not in allowed:
                raise ParseError(
                    f"line {line_no}: unknown metadata key '{key}'")
            if key in metadata:
                raise ParseError(
                    f"line {line_no}: duplicate metadata key '{key}'")
            metadata[key] = value
        return definition, metadata

    def _parse_zone(
        self, rest: str, line_no: int, unlimited: int | None
    ) -> Zone:
        """Build a zone from '<name> <x> <y> [metadata]'.

        Args:
            rest: Text after the prefix.
            line_no: Line it comes from.
            unlimited: For the start and end zones, the capacity to use
                instead of max_drones. None for a regular zone.

        Raises:
            ParseError: If the definition is invalid.
        """
        definition, metadata = self._split_metad(
            rest, line_no, ("zone", "color", "max_drones"))
        fields = definition.split()
        if len(fields) != 3:
            raise ParseError(
                f"line {line_no}: expected '<name> <x> <y>', "
                f"got '{definition}'")
        name, x, y = fields
        if "-" in name:
            raise ParseError(
                f"line {line_no}: zone name '{name}' contains a dash")
        type_name = metadata.get("zone", ZoneType.NORMAL.value)
        try:
            zone_type = ZoneType(type_name)
        except ValueError as cause:
            raise ParseError(
                f"line {line_no}: unknown zone type '{type_name}'"
            ) from cause
        if unlimited is None:
            max_drones = self._parse_positive(
                metadata.get("max_drones", "1"), line_no, "max_drones")
        else:
            max_drones = unlimited
        return Zone(
            name=name,
            x=self._parse_int(x, line_no, "x coordinate"),
            y=self._parse_int(y, line_no, "y coordinate"),
            zone_type=zone_type,
            max_drones=max_drones,
            color=metadata.get("color"),
            neighbors=[],
        )

    def _parse_connection(
        self, rest: str, line_no: int, indexes: dict[str, int]
    ) -> Connection:
        """Build a connection from '<zone1>-<zone2> [metadata]'.

        Args:
            rest: Text after the prefix.
            line_no: Line it comes from.
            indexes: Index of every zone defined so far, by name.

        Raises:
            ParseError: If the definition is invalid.
        """
        definition, metadata = self._split_metad(
            rest, line_no, ("max_link_capacity",))
        names = definition.split("-")
        if len(names) != 2 or definition.split() != [definition]:
            raise ParseError(
                f"line {line_no}: expected '<zone1>-<zone2>', "
                f"got '{definition}'")
        for name in names:
            if name not in indexes:
                raise ParseError(
                    f"line {line_no}: undefined zone '{name}'")
        if names[0] == names[1]:
            raise ParseError(
                f"line {line_no}: zone '{names[0]}' is connected to itself")
        return Connection(
            from_zone=indexes[names[0]],
            towards=indexes[names[1]],
            max_link_capacity=self._parse_positive(
                metadata.get("max_link_capacity", "1"),
                line_no, "max_link_capacity"),
        )

    def read_config(self) -> Config:
        """Parse the config file.

        Raises:
            ParseError: If the file cannot be read or is invalid.
        """
        info = self._load_file()
        nb_drones: int | None = None
        zones: list[Zone] = []
        connections: list[Connection] = []
        indexes: dict[str, int] = {}
        links: set[frozenset[int]] = set()
        hubs: dict[str, int] = {}

        for line_no, line in enumerate(info.split("\n"), start=1):
            line = self._strip_comment(line.strip())
            if self._is_skippable(line):
                continue
            prefix, rest = self._split_line(line, line_no)
            if nb_drones is None:
                if prefix != "nb_drones":
                    raise ParseError(
                        f"line {line_no}: first line must be nb_drones")
                nb_drones = self._parse_positive(
                    rest, line_no, "drone count")
            elif prefix in ("start_hub", "end_hub", "hub"):
                if prefix in hubs:
                    raise ParseError(f"line {line_no}: second {prefix}")
                unlimited = None if prefix == "hub" else nb_drones
                zone = self._parse_zone(rest, line_no, unlimited)
                if zone.name in indexes:
                    raise ParseError(
                        f"line {line_no}: duplicate zone '{zone.name}'")
                indexes[zone.name] = len(zones)
                if prefix != "hub":
                    hubs[prefix] = len(zones)
                zones.append(zone)
            elif prefix == "connection":
                link = self._parse_connection(rest, line_no, indexes)
                ends = frozenset((link.from_zone, link.towards))
                if ends in links:
                    raise ParseError(
                        f"line {line_no}: duplicate connection '{rest}'")
                links.add(ends)
                connections.append(link)
                zones[link.from_zone].neighbors.append(link.towards)
                zones[link.towards].neighbors.append(link.from_zone)
            elif prefix == "nb_drones":
                raise ParseError(f"line {line_no}: second nb_drones")
            else:
                raise ParseError(
                    f"line {line_no}: unknown prefix '{prefix}'")

        if nb_drones is None:
            raise ParseError(f"{self.path}: missing nb_drones")
        for required in ("start_hub", "end_hub"):
            if required not in hubs:
                raise ParseError(f"{self.path}: missing {required}")
        return Config(
            nb_drones=nb_drones,
            zones=zones,
            connections=connections,
            start=hubs["start_hub"],
            end=hubs["end_hub"],
        )
