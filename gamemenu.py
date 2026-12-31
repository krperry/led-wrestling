"""The main menu: Play, the type of game, the game, and its options.

This file is the same in all games that have it. An app lists its games and
their options by type. The menus show only those of the chosen type.
"""
TYPE, ORIGINAL, EXTENDED = "Game type", "original", "extended"
THE_ORIGINAL = "The original game"       # its action, if there is only one
DRILLS = "Practice"
HOW_EXTENDED = "How to play the extended games"


def game_line(kind: str, games: dict[str, tuple[str, ...]]) -> str:
    """The menu line that chooses a game of this type."""
    return f"{kind.capitalize()} game" if len(games) > 1 else "Game"


def choices(games: dict[str, tuple[str, ...]]) -> dict[str, tuple]:
    """The app's OPTIONS for the type and the games. The first is chosen."""
    found = {TYPE: (tuple(games), next(iter(games)))} if len(games) > 1 else {}
    for kind, names in games.items():
        if len(names) > 1:               # or else there is nothing to choose
            found[game_line(kind, games)] = (names, names[0])
    return found


class GameMenu:
    """Goes before Shell in the app's list of parents."""
    GAMES: dict[str, tuple[str, ...]]    # by type; each name is an action
    GAME_OPTIONS: dict[str, list[str]]   # by type: the lines of Options

    @property
    def game_type(self) -> str:
        return self.chosen.get(TYPE, next(iter(self.GAMES)))

    def play_chosen(self) -> None:
        """Start the game that the main menu shows."""
        kind = self.game_type
        name = self.chosen.get(game_line(kind, self.GAMES),
                               self.GAMES[kind][0])
        self.actions()[name]()

    # ---- the menus follow the type of game -------------------------------
    def main_lines(self) -> list[str]:
        line = game_line(self.game_type, self.GAMES)
        return ["Play", *(each for each in (TYPE, line)
                          if each in self.options),
                "Options", "High scores", "Settings", "Help",
                *self.alone_lines()]

    def match_menus(self) -> None:
        old, new = self.pages.get("Main menu", []), self.main_lines()
        self.pages["Main menu"] = new
        self.pages["Options"] = self.GAME_OPTIONS[self.game_type]
        # A line may have moved. Going back must still lead to the same one.
        self.back = [
            (page, new.index(old[choice]) if page == "Main menu"
             and old[choice] in new else choice)
            for page, choice in getattr(self, "back", [])]

    def load_options(self) -> dict[str, str]:
        self.chosen = super().load_options()
        self.match_menus()
        return self.chosen

    def set_option(self, name: str, value: str) -> None:
        super().set_option(name, value)
        self.match_menus()

    def restore(self) -> None:
        super().restore()
        self.match_menus()
