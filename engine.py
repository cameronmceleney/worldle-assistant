# -*- coding: utf-8 -*-

"""(One liner introducing this file engine.py)

(
Leading paragraphs explaining file in more detail.
)

Attributes:
    (Here, place any module-scope constants users will import.)
    
Constants:
    MODULE_LEVEL_CONSTANT1 (int): A module-level constant.

Examples:
    (Here, place useful implementations of the contents of engine.py). Note that leading symbol '>>>' includes the 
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
        /engine.py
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
from typing import TYPE_CHECKING

# Third-party imports

# Local application imports
from feedback import Feedback, State, WORDLE_LENGTH

# Module-level constants


class PatternEngine:
    """Produces Wordle feedback (handles duplicates correctly)."""

    @staticmethod
    def pattern_states(guess: str, answer: str) -> list[int]:
        """Perform filter-passes to build and return a state.

        First pass handles correctly placed letters (``State.GREEN``) to prevent
        logic errors arising from false duplicates.
        The second pass handles misplaced letters (``STATE.YELLOW``).
        """
        # State.GREEN pass
        state = [int(State.BLACK)] * WORDLE_LENGTH
        remaining = Counter(answer)
        for i in range(WORDLE_LENGTH):
            if guess[i] == answer[i]:
                state[i] = State.GREEN
                remaining[guess[i]] -= 1

                if remaining[guess[i]] == 0:
                    del remaining[guess[i]]

        # State.YELLOW pass
        for i in range(WORDLE_LENGTH):
            if state[i] == State.BLACK:
                character = guess[i]

                if remaining.get(character, 0) > 0:
                    state[i] = State.YELLOW
                    remaining[character] -= 1

                    if remaining[character] == 0:
                        del remaining[character]

        return state

    @staticmethod
    def feedback(guess: str, answer: str) -> 'Feedback':
        return Feedback.from_states(PatternEngine.pattern_states(guess, answer))


