"""
Attribute extractor interface.

An attribute extractor takes a cropped vehicle image and returns an estimate
for one attribute (color, today; make/model/orientation in the future).
Extractors are intentionally single-purpose and swappable — e.g. the HSV
color extractor here could later be replaced by a learned classifier without
touching the pipeline or matcher.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np

from core.models.data_classes import ColorEstimate


class ColorExtractor(ABC):
    """Abstract base class for vehicle color estimators."""

    @abstractmethod
    def extract(self, crop: np.ndarray) -> ColorEstimate:
        """
        Estimate the dominant color of a vehicle crop.

        Args:
            crop: HxWx3 BGR image containing (mostly) the vehicle body.

        Returns:
            A `ColorEstimate` with a named color and a confidence in [0, 1].
            Implementations should prefer returning a low-confidence
            estimate over a confident but wrong one — colors such as white,
            gray and silver are visually close and the caller uses the
            confidence score to decide whether to trust the result.
        """
        raise NotImplementedError
