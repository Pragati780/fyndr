"""Time formatting helpers shared by the console/JSON formatters."""
from __future__ import annotations


def format_timestamp(seconds: float) -> str:
    """
    Format a duration in seconds as `MM:SS.ss` (matching the format requested
    in the product spec, e.g. `00:14.20`).

    Minutes are zero-padded to at least 2 digits but will expand beyond that
    for videos longer than 99 minutes rather than truncating.
    """
    if seconds < 0:
        seconds = 0.0
    minutes = int(seconds // 60)
    remaining_seconds = seconds - minutes * 60
    return f"{minutes:02d}:{remaining_seconds:05.2f}"


def format_duration(seconds: float) -> str:
    """Format a duration in seconds as `X.XX sec`."""
    return f"{seconds:.2f} sec"
