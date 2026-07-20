"""
Lightweight natural-language query parser.

Converts a free-text query such as "white car" or "grey motorbike" into a
`ParsedQuery` (vehicle_type + color) using a predefined vocabulary and
synonym table. No LLM or embedding model is used here on purpose: retrieval
correctness depends on exact, predictable attribute extraction, and a small
vocabulary is trivial to extend and easy to reason about.

Add new vehicle types / colors / synonyms in `config.py`, not here.
"""
from __future__ import annotations

import re
from typing import Optional

import config
from core.models.data_classes import ParsedQuery


class QueryParser:
    """Parses natural-language vehicle queries into structured attributes."""

    def __init__(
        self,
        vehicle_type_synonyms: dict = None,
        color_synonyms: dict = None,
    ) -> None:
        self._vehicle_type_synonyms = vehicle_type_synonyms or config.VEHICLE_TYPE_SYNONYMS
        self._color_synonyms = color_synonyms or config.COLOR_SYNONYMS

        # Sort multi-word phrases first so e.g. "pedal bike" matches before "bike".
        self._vehicle_phrases = sorted(self._vehicle_type_synonyms.keys(), key=len, reverse=True)
        self._color_phrases = sorted(self._color_synonyms.keys(), key=len, reverse=True)

    @staticmethod
    def _normalize(text: str) -> str:
        text = text.lower().strip()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text

    def parse(self, raw_query: str) -> ParsedQuery:
        """
        Parse a free-text query into a `ParsedQuery`.

        Matching is phrase-based rather than single-token, so multi-word
        vocabulary entries (e.g. "pedal bike") are supported.
        """
        normalized = self._normalize(raw_query)

        vehicle_type = self._find_first_match(normalized, self._vehicle_phrases,
                                               self._vehicle_type_synonyms)
        color = self._find_first_match(normalized, self._color_phrases,
                                        self._color_synonyms)

        return ParsedQuery(raw_query=raw_query, vehicle_type=vehicle_type, color=color)

    @staticmethod
    def _find_first_match(normalized_text: str, phrases: list, synonym_map: dict) -> Optional[str]:
        for phrase in phrases:
            pattern = r"\b" + re.escape(phrase) + r"\b"
            if re.search(pattern, normalized_text):
                return synonym_map[phrase]
        return None
