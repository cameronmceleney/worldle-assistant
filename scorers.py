# -*- coding: utf-8 -*-

"""(One liner introducing this file scorers.py)

(
Leading paragraphs explaining file in more detail.
)

Attributes:
    (Here, place any module-scope constants users will import.)
    
Constants:
    MODULE_LEVEL_CONSTANT1 (int): A module-level constant.

Examples:
    (Here, place useful implementations of the contents of scorers.py). Note that leading symbol '>>>' includes the 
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
        /scorers.py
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
from math import log2
from typing import Final, Optional, Protocol, Sequence, TYPE_CHECKING

# Third-party imports

# Local application imports
from engine import PatternEngine
from feedback import WORDLE_LENGTH

# Module-level constants

if TYPE_CHECKING:
    from feedback import STATE_TRIPLET_TYPE


class ScorerProto(Protocol):
    def name(self) -> str:
        """Name of scorer."""
        ...

    def score(self, guess: str, candidates: Sequence[str]) -> float:
        """
        Arguments:
            guess: User's guess.
            candidates: Possible answers based upon the current game state.
        """
        ...


class LetterFrequency(ScorerProto):
    """Sum of distinct letter-frequencies in remaining candidates."""

    def name(self):
        return 'letter_frequency'

    def score(self, guess, candidates):
        freq = Counter(ch
                       for w in candidates
                       for ch in set(w))
        return sum(freq.get(ch, 0) for ch in set(guess))


class PositionalFrequency(ScorerProto):
    """Sum of per-position letter frequencies."""

    def name(self):
        return 'positional_frequency'

    def score(self, guess, candidates):
        pos = [Counter(w[i] for w in candidates)
               for i in range(WORDLE_LENGTH)]
        return sum(pos[i].get(guess[i], 0) for i in range(WORDLE_LENGTH))


class Entropy(ScorerProto):
    """Expected information gained over feedback partitions."""

    # Note:
    #     :math:`H(guess) = - \sum_{k} p_{k} \log_{2}(p_k)` where :math:`p_k` is the
    #     probability for each candidate of receiving a pattern :math:`k` from a
    #     :math:`guess` versus the answer.

    def __init__(self, pattern_engine: Optional[PatternEngine] = None):
        self._engine = pattern_engine or PatternEngine()

    def name(self):
        return 'entropy'

    def score(self, guess, candidates):
        buckets: dict['STATE_TRIPLET_TYPE', int] = defaultdict(int)
        total = len(candidates)

        # Guard against no candidates
        if total == 0:
            return 0.0

        for ans in candidates:
            states = self._engine.pattern_states(guess, ans)
            buckets[tuple(states)] += 1  # type: ignore

        h = 0.0
        for count in buckets.values():
            p = count / total
            h -= p * log2(p)

        return h


ALL_SCORERS: Final[list[str]] = ['entropy', 'positional', 'letter']