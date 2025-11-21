# -*- coding: utf-8 -*-

"""(One liner introducing this file feedback.py)

(
Leading paragraphs explaining file in more detail.
)

Attributes:
    (Here, place any module-scope constants users will import.)
    
Constants:
    MODULE_LEVEL_CONSTANT1 (int): A module-level constant.

Examples:
    (Here, place useful implementations of the contents of feedback.py). Note that leading symbol '>>>' includes the 
    code in doctests, while '$' does not.)::
        
        >>> bar = 1
        >>> foo = bar + 1

(
Trailing paragraphs summarising final details.
)

Todo:
    * (Optional section for module-wide tasks).
    * (Use format: 'YYMMDD/task_identifier - one-liner task description'
    
References:
    Style guide: `Google Python Style Guide`_

Notes:
    File version
        0.1.0
    Project
        worldle-assistant
    Path
        /feedback.py
    Author
        Cameron Aidan McEleney < c.mceleney.1@research.gla.ac.uk >
    Created
        11 Nov 2025
    IDE
        PyCharm
        
.. _Google Python Style Guide:
   https://google.github.io/styleguide/pyguide.html
"""

from __future__ import annotations

# Standard library imports
from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import IntEnum
from types import MappingProxyType
from typing import Final, Iterator, Mapping, TypeAlias

# Third-party imports

# Local application imports

# Module-level constants
STATE_TRIPLET_TYPE: TypeAlias = tuple[int, int, int, int, int]
STATE_TRIPLET_LIKE: TypeAlias = Sequence[int]

WORDLE_LENGTH: Final[int] = 5
"""Length of each word in Wordle."""


class State(IntEnum):
    """
    Attributes:
        BLACK: Incorrect letter.
        RED: Alias of ``BLACK``.
        YELLOW: Correct letter but misplaced.
        GREEN: Correct letter and correctly placed.
    """
    BLACK = 0
    RED = BLACK  # alias
    YELLOW = 1
    GREEN = 2


EMOJI_GROUPS: Mapping[State, tuple[str, ...]] = {
    State.BLACK: ('⬜', '⬛', '🟥'),
    State.YELLOW: ('🟨',),
    State.GREEN: ('🟩',)
}


SYMBOLS_GROUPS: Mapping[State, tuple[str, ...]] = {
    State.BLACK: ('b', 'x', '0'),
    State.YELLOW: ('y', '1'),
    State.GREEN: ('g', '2')
}


def _norm(s: str) -> str:
    """Convert string to lowercase if ``s.isascii()``."""
    return s.lower() if s.isascii() else s


def _build_group_maps(group: Mapping[State, tuple[str, ...]]) -> dict[str, int]:
    return {_norm(s): int(st) for st, syms in group.items() for s in syms}


@dataclass(frozen=True, slots=True)
class TripletCodex(Mapping[str, int]):

    _FROM_EMOJI: Mapping[str, int] = field(
        init=False, repr=False,
        default_factory=lambda: MappingProxyType(_build_group_maps(EMOJI_GROUPS)))

    _FROM_SYMBOL: Mapping[str, int] = field(
        init=False, repr=False,
        default_factory=lambda: MappingProxyType(_build_group_maps(SYMBOLS_GROUPS)))

    _ALL: Mapping[str, int] = field(
        init=False, repr=False,
        default_factory=lambda: MappingProxyType({
            **_build_group_maps(EMOJI_GROUPS),
            **_build_group_maps(SYMBOLS_GROUPS)
        }))

    _STATE_TO_CHAR: Mapping[int, str] = field(
        repr=False,
        default_factory=lambda: MappingProxyType({
            int(State.BLACK): 'B', int(State.YELLOW): 'Y', int(State.GREEN): 'G'
        }))

    @property
    def black(self) -> int: return int(State.BLACK)
    @property
    def yellow(self) -> int: return int(State.YELLOW)
    @property
    def green(self) -> int: return int(State.GREEN)

    @property
    def symbols(self) -> Mapping[str, int]:
        """Immutable union off emoji+symbols."""
        return type(self)._ALL

    @property
    def chars(self) -> Mapping[int, str]:
        """Immutable state -> canonical char mapping."""
        return type(self)._STATE_TO_CHAR

    def to_char(self, state: int | State) -> str:
        try:
            return type(self)._STATE_TO_CHAR[int(state)]
        except KeyError as key_err:
            raise KeyError(f"Invalid state {state!r}") from key_err

    def to_state(self, s: str) -> int:
        return self[s]

    def __getitem__(self, key: str) -> int:
        try:
            return type(self)._ALL[_norm(key)]
        except KeyError as key_err:
            raise KeyError(f"Unknown key (symbol or emoji) {key!r}") from key_err

    def __iter__(self) -> Iterator[str]:
        return iter(type(self)._ALL)

    def __len__(self) -> int:
        return len(type(self)._ALL)


TripletStates: Final[TripletCodex] = TripletCodex()


@dataclass(frozen=True)
class Feedback:
    """Immutable pattern that encodes the state of all five cells.

    The state of the letter in each cell is represented as an integer where:
        - `0` = not in final word.
        - `1` = misplaced and in final word.
        - `2` = correctly placed and in final word.

    Attributes:
        states:
    """
    states: STATE_TRIPLET_TYPE

    @staticmethod
    def from_states(triplet: STATE_TRIPLET_LIKE) -> Feedback:
        if len(triplet) != WORDLE_LENGTH:
            raise ValueError(f"Expected {WORDLE_LENGTH} but got {len(triplet)}")

        ts = tuple(int(t) for t in triplet)
        if any(t not in (State.BLACK, State.YELLOW, State.GREEN) for t in ts):
            raise ValueError(f"States must be in "
                             f"({State.BLACK, State.YELLOW, State.GREEN})")
        return Feedback(ts)  # type: ignore[arg-type]

    @staticmethod
    def from_string(s: str) -> 'Feedback':
        """Parse any valid inputs into states.

        Valid inputs are:
            - B/Y/G,
            - 0/1/2,
            - or emojis.
        """
        s = s.strip()
        parsed: list[int] = []
        symbols = TripletStates.symbols

        for character in s:
            key = _norm(character)
            if key in symbols:
                parsed.append(symbols[key])

        if len(parsed) != WORDLE_LENGTH:
            raise ValueError(f"Expected {WORDLE_LENGTH} but got {len(parsed)} from {s!r}.")

        return Feedback.from_states(parsed)

    def to_triplet(self) -> list[int]:
        return list(self.states)

    def __str__(self) -> str:
        chars = TripletStates.chars
        return "".join(chars[s] for s in self.states)
