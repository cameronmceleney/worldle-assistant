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
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import IntEnum
from types import MappingProxyType
from typing import Final, Iterator, Mapping,overload, TypeAlias

# Third-party imports

# Local application imports

# Module-level constants
STATE_TRIPLET_TYPE: TypeAlias = tuple[int, int, int, int, int]
STATE_TRIPLET_LIKE: TypeAlias = Sequence[int]

WORDLE_LENGTH: Final[int] = 5
"""Length of each word in Wordle."""


class State(IntEnum):
    BLACK = 0
    RED = BLACK
    YELLOW = 1
    GREEN = 2


@dataclass(frozen=True, slots=True)
class TripletCodex(Mapping[str, int]):

    _from_emoji: Mapping[str, int] = field(
        init=False, repr=False,
        default_factory=lambda: MappingProxyType({
            **dict.fromkeys(('⬜', '⬛', '🟥'), State.BLACK),
            **dict.fromkeys('🟨', State.YELLOW),
            **dict.fromkeys('🟩', State.GREEN)
        })
    )

    _from_symbol: Mapping[str, int] = field(
        init=False, repr=False,
        default_factory=lambda: MappingProxyType({
            **dict.fromkeys(('b', 'x', '0'), State.BLACK),
            **dict.fromkeys(('y', '1'), State.YELLOW),
            **dict.fromkeys(('g', '2'), State.GREEN)
        })
    )

    _state_to_char: Mapping[int, str] = field(
        repr=False,
        default_factory=lambda: MappingProxyType({
            State.BLACK: 'B', State.YELLOW: 'Y', State.GREEN: 'G'
        })
    )

    _all: Mapping[str, int] = field(init=False, repr=False)

    def __post_init__(self):
        # Combine separate mappings
        combined: dict[str, int] = dict(self._from_emoji)
        combined.update(self._from_symbol)
        object.__setattr__(self, '_all', MappingProxyType(combined))

    @property
    def black(self) -> int: return int(State.BLACK)
    @property
    def yellow(self) -> int: return int(State.YELLOW)
    @property
    def green(self) -> int: return int(State.GREEN)

    @property
    def symbols(self) -> Mapping[str, int]: return self._all

    @property
    def chars(self) -> Mapping[int, str]: return self._state_to_char

    @overload
    def __getitem__(self, key: str) -> int: ...
    @overload
    def __getitem__(self, key: int | State) -> str: ...

    def __getitem__(self, key):
        if isinstance(key, (int, State)):
            k = int(key)
            try:
                return self._state_to_char[k]
            except KeyError as key_err:
                raise KeyError(f"Invalid state {k!r}") from key_err

        if isinstance(key, str):
            k = key.lower() if key.isascii() else key
            try:
                return self._all[k]
            except KeyError as key_err:
                raise KeyError(f"Unknown symbol {key!r}") from key_err

        raise TypeError(f"Unsupported type {type(key).__name__}")

    def __iter__(self) -> Iterator[str]:
        return iter(self._all)

    def __len__(self) -> int:
        return len(self._all)

    def to_state(self, s: str) -> int:
        return self[s]


TripletStates: Final[TripletCodex] = TripletCodex()


@dataclass(frozen=True)
class Feedback:
    """Immutable feedback pattern that encodes the state of all five cells.

    The state of the letter in each cell is represented as an integer where:
        - `0` = not in final word.
        - `1` = misplaced and in final word.
        - `2` = correctly placed and in final word.

    Attributes:
        states:
    """
    states: STATE_TRIPLET_TYPE

    @staticmethod
    def from_triplet(triplet: 'STATE_TRIPLET_LIKE') -> 'Feedback':
        """

        Arguments:
             triplet: triplet
        """
        assert len(triplet) == WORDLE_LENGTH
        assert all(t in (0, 1, 2) for t in triplet)
        return Feedback(*triplet)

    @staticmethod
    def _from_emojis(s: str) -> 'STATE_TRIPLET_LIKE':
        """Return states for cells that contain valid emojis.

        Arguments:
            s: String to parse.
        """
        if not any(character in TripletStates._from_symbol for character in s):
            return []

        return [TripletStates._from_symbol[character]
                for character in s.lower()
                if character in _EMOJI_TO_STATE]

    @staticmethod
    def _from_characters(s: str) -> 'STATE_TRIPLET_LIKE':
        """Return states for cells that contain characters.

        Arguments:
            s: Input to parse.
        """
        return [_CHARACTER_TO_STATE[c]
                for c in s.lower()
                if c in _CHARACTER_TO_STATE]

    @staticmethod
    def from_string(s: str) -> 'Feedback':
        """Generate feedback from a string."""
        s = s.strip()
        triplets: list[int] = []

        # Try emojis first as they're the only special cases.
        triplets.extend(Feedback._from_emojis(s))
        triplets.extend(Feedback._from_characters(s))

        if len(triplets) != WORDLE_LENGTH:
            raise ValueError(f"Expected {WORDLE_LENGTH} for feedback,"
                             f"but got {len(triplets)} from '{s!r}'.\n"
                             f"\nUse 'B/Y/G or 0/1/2 or emojis.")

        return Feedback.from_triplet(triplets)

    def to_triplet(self) -> list[int]:
        return list(self.states)

    def __str__(self) -> str:
        return ''.join(TRIPLET_STATES[s] for s in self.states)
