# -*- coding: utf-8 -*-

"""(One liner introducing this file candidate.py)

(
Leading paragraphs explaining file in more detail.
)

Attributes:
    (Here, place any module-scope constants users will import.)
    
Constants:
    MODULE_LEVEL_CONSTANT1 (int): A module-level constant.

Examples:
    (Here, place useful implementations of the contents of candidate.py). Note that leading symbol '>>>' includes the 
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
        /candidate.py
    Author
        Cameron Aidan McEleney < c.mceleney.1@research.gla.ac.uk >
    Created
        21 Nov 2025
    IDE
        PyCharm
        
.. _Google Python Style Guide:
   https://google.github.io/styleguide/pyguide.html
"""

from __future__ import annotations

# Standard library imports
from collections import Counter, defaultdict
from collections.abc import Iterable

# Third-party imports

# Local application imports

# Module-level constants
from feedback import Feedback, State, WORDLE_LENGTH


class CandidateSolutions:
    """Tracks possible answers by considering the current game-state.

    Active constraints that limit the pool of possible answers
    (*i.e.* candidates) include:
        - any excluded letters, and
        - whether `hard_mode` is enabled.
    """
    def __init__(self, words: Iterable[str]):
        """
        Arguments:
            words: All words to consider as candidates.
        """
        words = [w.lower() for w in words]

        self._all = sorted(set(w for w in words
                               if len(w) == WORDLE_LENGTH and w.isalpha()))
        """All candidates."""

        self._current: list[str] = list(self._all)
        """The current candidate."""

    @property
    def all(self) -> list[str]:
        """All candidates."""
        return self._all

    @property
    def current(self) -> list[str]:
        """The current candidate."""
        return self._current

    def size(self) -> int:
        return len(self._current)

    def reset(self) -> None:
        self._current = list(self._all)

    @staticmethod
    def _consistent(word: str, guess: str, state: list[int]) -> bool:
        # TODO: Separate this method into smaller pieces, too long and too many different functions!
        for i, s in enumerate(state):
            if s == State.GREEN and word[i] != guess[i]:
                # TODO: Add reasoning for clause
                return False
            if s == State.BLACK and word[i] == guess[i]:
                # TODO: Add reasoning for clause
                return False

        need = Counter()
        banned_positions = defaultdict(set)

        for i, s in enumerate(state):
            ch = guess[i]

            match s:
                case State.GREEN:
                    need[ch] += 1
                case State.YELLOW:
                    need[ch] += 1
                    banned_positions[ch].add(i)
                case State.BLACK:
                    # Letter may still exist somewhere else if there was an
                    # earlier Y/G. Will enforce later via upper-bound check.
                    banned_positions[ch].add(i)
                case _:
                    raise ValueError(f"Unknown state encountered: {s}")

        # Check minimum requirements (Y/G) are met
        wc = Counter(word)
        for character, count in need.items():
            if wc[character] < count:
                return False

        # Check position bans for Y and implicit bans from B for each position.
        for character, idxs in banned_positions.items():
            for i in idxs:
                if word[i] == character and state[i] != State.GREEN:
                    # Only allow explicit green signals
                    return False

        # Upper-bounds from blacks: if a letter never got Y/G then it must be absent.
        # If letters had at least one Y/G then they can appear up to that count
        guess_counts = Counter(
            guess[i]
            for i, s in enumerate(state)
            if s != 0)

        for character in set(guess):
            total_required = need.get(character, 0)
            if total_required == 0:
                # No Y/G: letter must not appear at all
                if wc[character] > 0:
                    # Handles the case where BLACK at one position and Y/G at another position.
                    return False
                else:
                    # Upper-bound equals total_required
                    if wc[character] < total_required:
                        return False
        return True

    def apply_feedback(self, guess: str, feedback: 'Feedback') -> None:
        state = Feedback.to_triplet(feedback)
        self._current = [w for w in self._current if self._consistent(w, guess, state)]
