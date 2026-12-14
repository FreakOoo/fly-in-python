"""Colored terminal output for maps and simulation turns."""

from parsing import Config

RESET = "\033[0m"

CODES: dict[str, str] = {
    "black": "30;47",
    "red": "31",
    "green": "32",
    "yellow": "33",
    "blue": "34",
    "magenta": "35",
    "cyan": "36",
    "white": "37",
    "gray": "90",
    "orange": "38;5;208",
    "purple": "38;5;93",
    "violet": "38;5;135",
    "darkred": "38;5;88",
    "maroon": "38;5;52",
    "crimson": "38;5;161",
    "brown": "38;5;130",
    "gold": "38;5;220",
    "lime": "38;5;118",
    "pink": "38;5;213",
}

RAINBOW = ["31", "38;5;208", "33", "32", "36", "34", "35"]


class Renderer:
    """Turn zone names and simulation lines into colored text."""

    def __init__(self, config: Config, enabled: bool = True) -> None:
        """Remember each zone's color.

        Args:
            config: The parsed config file.
            enabled: If False, every method returns plain text.
        """
        self.enabled = enabled
        self.colors = {z.name: z.color for z in config.zones}

    def paint(self, text: str, color: str | None) -> str:
        """Color text, or return it unchanged for an unknown color."""
        if not self.enabled or color is None:
            return text
        if color == "rainbow":
            return "".join(f"\033[{RAINBOW[i % len(RAINBOW)]}m{c}"
                           for i, c in enumerate(text)) + RESET
        if color not in CODES:
            return text
        return f"\033[{CODES[color]}m{text}{RESET}"

    def zone(self, name: str) -> str:
        """Color a zone name with the color given in the map."""
        return self.paint(name, self.colors.get(name))

    def move(self, token: str) -> str:
        """Color one move, like D1-roof1 or D1-hub-roof1.

        Zone names never contain a dash, so splitting on it is safe.
        """
        drone, *names = token.split("-")
        return "-".join([drone] + [self.zone(n) for n in names])

    def turn(self, number: int, line: str) -> str:
        """Format one turn, with its number in front when colored."""
        moves = " ".join(self.move(t) for t in line.split())
        if not self.enabled:
            return moves
        return f"\033[2mturn {number:>3}\033[0m  {moves}"

    def summary(self, lines: list[str], nb_drones: int) -> str:
        """Final line: turns used, moves made, and turns per drone."""
        turns = len(lines)
        moves = sum(len(line.split()) for line in lines)
        return (f"{turns} turns, {moves} moves, "
                f"{turns / nb_drones:.2f} turns per drone")
