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
# Third-party imports

# Local application imports

# Module-level constants
from feedback import Feedback, State, WORDLE_LENGTH


class PatternEngine:
    """Produces Wordle feedback.

    Handles exact duplicate-letter cases.
    """
    @staticmethod
    def pattern_code(guess: str, answer: str) -> 'Feedback':
        """
        TODO:
         - Change return type to only be the 'state' code.
         - Decide if this staticmethod should be its own function.
        """
        # Handle correctly placed letters first to prevent logic errors arising
        # from false duplicates
        state = [0] * WORDLE_LENGTH
        remaining = Counter(answer)
        for i in range(WORDLE_LENGTH):
            if guess[i] == answer[i]:
                state[i] = State.GREEN

                remaining[guess[i]] -= 1
                if remaining[guess[i]] == 0:
                    del remaining[guess[i]]

        # Handle misplaced letters
        for i in range(WORDLE_LENGTH):
            if state[i] == State.BLACK:
                ch = guess[i]
                if remaining.get(ch, 0) > 0:
                    state[i] = State.YELLOW
                    remaining[ch] -= 1
                    if remaining[ch] == 0:
                        del remaining[ch]

        return Feedback.from_triplet(state)

    @staticmethod
    def feedback(guess: str, answer: str) -> 'Feedback':
        # TODO: Fix this redundant method as `pattern_code` also returns `Feedback`.
        return PatternEngine.pattern_code(guess, answer)


