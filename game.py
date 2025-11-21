#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""(One liner introducing this file game.py)

(
Leading paragraphs explaining file in more detail.
)

Attributes:
    (Here, place any module-scope constants users will import.)
    
Constants:
    MODULE_LEVEL_CONSTANT1 (int): A module-level constant.

Examples:
    (Here, place useful implementations of the contents of game.py). Note that leading symbol '>>>' includes the 
    code in doctests, while '$' does not.)::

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
        /game.py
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
import argparse
import typing
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
import os
from typing import Final, Optional, TYPE_CHECKING

# Third-party imports
import pandas as pd

# Local application imports
from candidate import CandidateSolutions
from feedback import WORDLE_LENGTH
import scorers

# Module-level constants

if TYPE_CHECKING:
    from feedback import Feedback
    from scorers import ScorerProto


DEFAULT_TOP_GUESSES: Final[int] = 10
DEFAULT_WORDLIST: Final[str] = 'valid_wordle_words.txt'


@dataclass
class Ranking:
    """
     Maps user's guess to weighted scores.

     Simple container.

    Attributes:
         word:
         score_primary:
         score_secondary:
    """
    word: str
    score_primary: float
    score_secondary: float


class InteractiveAssistant:
    """Description missing.

    Attributes:
        # possible_letters: Remaining possible letters in word.
        # misplaced_letters: Letters in the final word but in the wrong position.
        # possible_answers: Viable answers.
        candidates:
        allowed:
        primary:
        secondary:
        hard_mode:
        DEFAULT_K_GUESSES:
    """

    def __init__(
            self,
            answers: Iterable[str],
            allowed: Optional[Iterable[str]] = None,
            primary_scorer: Optional['ScorerProto'] = None,
            secondary_scorer: Optional['ScorerProto'] = None,
            hard_mode: bool = False
    ):
        """
        TODO:
            - Introduce a way to track the total number of correctly placed/misplaced letters.
        Arguments:
            primary_scorer: Scorer to calculate information gained over feedback partitions.
            secondary_scorer: Scorer to calculate information gained over positional frequencies.
            hard_mode: If `True`, future guesses must include previously found
                       letters; and in the correct positions, if known.
        """
        self.candidates = CandidateSolutions(answers)
        self.allowed = sorted(set(allowed) if allowed else set(self.candidates.all))
        self.primary = primary_scorer or scorers.Entropy()
        self.secondary = secondary_scorer or scorers.PositionalFrequency()
        self.hard_mode = hard_mode

    def reset(self) -> None:
        self.candidates.reset()

    def apply(self, guess: str, feedback: Feedback) -> None:
        self.candidates.apply_feedback(guess, feedback)

    def rank(self, k: int = DEFAULT_TOP_GUESSES) -> list[Ranking]:
        """Missing description."""
        candidate = self.candidates.current
        guess_space = candidate if self.hard_mode else self.allowed

        # Compute scores
        primary_scores = {g: self.primary.score(g, candidate) for g in guess_space}
        secondary_scores = {g: self.secondary.score(g, candidate) for g in guess_space}

        # Sort scores for more readable rankings
        ordered = sorted(
            guess_space,
            key=lambda g: (-primary_scores[g], -secondary_scores[g], g))

        return [Ranking(g, primary_scores[g], secondary_scores[g])
                for g in ordered[:k]]

    def best(self) -> 'Ranking':
        """Missing description."""
        return self.rank(k=1)[0]


def _read_wordlist(path: str) -> list[str]:
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        words = [w.strip().lower() for w in f if w.strip()]
    return [w for w in words
            if len(w) == WORDLE_LENGTH and w.isalpha()]


class WordleSolver:
    """Missing description.

    Attributes:
        parser:
        assistant:
    """
    parser = argparse.ArgumentParser(description="Wordle (classic) assistant")
    guess_count: int = 0

    def __init__(self):
        self._args = self._parse_args()
        self.assistant = self._build_assistant(self._args)

    @classmethod
    def _parse_args(
            cls,
            parser: Optional[argparse.ArgumentParser] = None,
            argv: Optional[Sequence[str]] = None
    ) -> argparse.Namespace:
        """Missing description."""
        p = parser or cls.parser
        p.add_argument('--answers',
                       type=str,
                       default='world_answers.txt',
                       help="Optional path to answers list (one word per line)."
                            "Used for both answers and allowed if --allowed not "
                            "provided")

        p.add_argument('--allowed',
                       type=str,
                       default='wordle_allowed.txt',
                       help="Optional path to allowed guesses list. If omitted,"
                            "equals --answers.")

        p.add_argument('--mode',
                       type=str,
                       default='entropy',
                       choices=scorers.ALL_SCORERS,
                       help="Primary scoring strategy.")

        p.add_argument('--hard',
                       action='store_true',
                       help="Restrict guesses to current candidates (hard mode).")

        p.add_argument('--top_guesses',
                       default=DEFAULT_TOP_GUESSES,
                       help="How many suggestions to display.")

        return p.parse_args(argv)

    @staticmethod
    def _build_assistant(args: argparse.Namespace) -> InteractiveAssistant:
        answers = _read_wordlist(args.answers)

        if not answers:
            raise FileNotFoundError(f"No words loaded from {args.answers!r}. "
                                    f"Ensure the file exists and has 5-letter"
                                    f"words.")
        allowed = _read_wordlist(args.allowed) if args.allowed else answers

        match args.mode:
            case 'entropy': primary = scorers.Entropy()
            case 'positional': primary = scorers.PositionalFrequency()
            case _: primary = scorers.LetterFrequency()

        secondary = scorers.PositionalFrequency()
        return InteractiveAssistant(answers, allowed, primary, secondary, hard_mode=args.hard)

    def loop_assistant(
            self,
            assistant: InteractiveAssistant,
            *, topk: int = DEFAULT_TOP_GUESSES
    ) -> None:
        """Missing description.

        TODO:
         - Divide this method into smaller methods (could `guess` section become a staticmethod?
        """
        print(f"Number of candidates: {assistant.candidates.size()}")

        while True:
            # Get input > strip whitespace > convert to lowercase.
            guess = input(
                "\nEnter your last guess"
                if self.guess_count > 0
                else "\nPress enter to continue (need to know your first move)..."
            ).strip().lower()

            if guess:
                feedback_str = input(
                    "Enter feedback (B/Y/G or 0/1/2 or valid emojis): "
                ).strip()
                feedback = Feedback.from_string(feedback_str)
                assistant.apply(guess, feedback)
                print(f"Number of candidates now: {assistant.candidates.size()}")

            # Print suggested next guesses
            recommended_guesses = assistant.rank(k=topk)

            print(f"Top {topk} recommendations for your next guess "
                  f"[{assistant.primary.name()} -> {assistant.secondary.name()}]:")

            for rec in recommended_guesses:
                print(f"\t{rec.word:>5s}"
                      f"\tscore={rec.score_primary:.4f}"
                      f"\ttiebreak={rec.score_secondary:.0f}")

            print(f"\n Press Ctrl+C to exit.")

    def run(self) -> None:
        """Missing description."""
        try:
            self.loop_assistant(self.assistant, topk=self._args.top_guesses)
        except KeyboardInterrupt:
            print('\nGoodbye!')


def test_game() -> SystemExit:
    # Minimal, non-interactive smoke test of the full pipeline.
    from engine import PatternEngine
    from feedback import Feedback

    # Load words (or fall back to a tiny set so this always runs)
    words = _read_wordlist(DEFAULT_WORDLIST) or [
        "cigar", "rebut", "sissy", "humph", "awake", "crane", "trace", "stare", "irate"
    ]

    ia = InteractiveAssistant(words)  # allowed defaults to answers

    guess, answer = "crane", "trace"
    states = PatternEngine.pattern_states(guess, answer)  # -> [1, 2, 2, 0, 2]
    fb = Feedback.from_states(states)
    assert states == [1, 2, 2, 0, 2], f"unexpected feedback: {states}"

    ia.apply(guess, fb)
    print(f"Candidates after applying feedback: {ia.candidates.size()}")
    print("Top 5 suggestions:", [r.word for r in ia.rank(k=5)])

    raise SystemExit


if __name__ == '__main__':
    test_game()