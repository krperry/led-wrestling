"""The clock that every game runs on. No sound, picture or keys here."""

TICK = 0.01                    # one step of the game, in seconds


class Engine:
    """Turns any amount of time into equal steps.

    The game only changes in tick(), or when the player does something. It
    never looks at a real clock, so the same presses at the same steps, with
    the same seed, always give the same game.
    """

    def __init__(self) -> None:
        self.events: list[tuple] = []        # what just happened
        self.ticks = 0
        self._spare = 0.0

    def update(self, seconds: float) -> None:
        self._spare += seconds
        while self._spare >= TICK - 1e-9:
            self._spare -= TICK
            self.ticks += 1
            self.tick()

    def tick(self) -> None:
        raise NotImplementedError

    def tell(self, *event) -> None:
        self.events.append(event)

    def take_events(self) -> list[tuple]:
        events, self.events = self.events, []
        return events


def ran_out(left: float) -> bool:
    """Is a countdown over? Allows for tiny rounding errors."""
    return left <= 1e-6
