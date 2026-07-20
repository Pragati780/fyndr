"""
HSV-based dominant vehicle color extraction.

Rather than leaning on a generic vision-language embedding (CLIP/SigLIP) for
color — which tends to be unreliable for the fine distinctions that matter
here (white vs. silver vs. gray, or "is this really red or orange") — this
module implements a dedicated, classical CV approach:

1. Crop to the central region of the vehicle's bounding box to reduce the
   influence of background, shadows and windows.
2. Convert to HSV and classify every pixel into one of the named color
   buckets defined in `config.COLOR_HSV_RANGES`.
3. Report the majority bucket as the color, with a confidence derived from
   how dominant that bucket was among classifiable pixels.
4. Explicitly soften confidence for colors that are visually easy to confuse
   (white / silver / gray) rather than forcing a possibly-wrong prediction.

This module is intentionally isolated behind the `ColorExtractor` interface
so it can be swapped for a learned classifier later without touching any
other part of the system.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

import cv2
import numpy as np

import config
from core.attributes.base import ColorExtractor
from core.models.data_classes import ColorEstimate


class HSVColorExtractor(ColorExtractor):
    """Classical HSV-histogram based vehicle color estimator."""

    def __init__(
        self,
        hsv_ranges: Dict[str, List[Dict[str, tuple]]] = None,
        ambiguous_groups: List[List[str]] = None,
        min_pixel_fraction: float = config.COLOR_MIN_PIXEL_FRACTION,
        central_crop_ratio: float = 0.6,
    ) -> None:
        """
        Args:
            hsv_ranges: color name -> list of HSV range dicts.
            ambiguous_groups: groups of colors that are easily confused; used
                to soften confidence rather than force a hard decision.
            min_pixel_fraction: minimum fraction of classifiable pixels that
                must agree on the dominant color before it is trusted.
            central_crop_ratio: fraction of the box (width and height) kept
                when cropping to the vehicle body, centered in the box.
        """
        self._hsv_ranges = hsv_ranges or config.COLOR_HSV_RANGES
        self._ambiguous_groups = ambiguous_groups or config.AMBIGUOUS_COLOR_GROUPS
        self._min_pixel_fraction = min_pixel_fraction
        self._central_crop_ratio = central_crop_ratio

    def _central_crop(self, crop: np.ndarray) -> np.ndarray:
        h, w = crop.shape[:2]
        if h == 0 or w == 0:
            return crop

        ch, cw = int(h * self._central_crop_ratio), int(w * self._central_crop_ratio)
        y0 = (h - ch) // 2
        x0 = (w - cw) // 2
        # Bias slightly toward the lower-middle of the box to avoid
        # windshields/roof glare, which sit in the upper portion of most
        # vehicle boxes.
        y0 = min(h - ch, y0 + int(h * 0.05))
        return crop[y0:y0 + ch, x0:x0 + cw]

    def _pixel_mask_for_color(self, hsv: np.ndarray, color_name: str) -> np.ndarray:
        mask = np.zeros(hsv.shape[:2], dtype=bool)
        for rng in self._hsv_ranges[color_name]:
            h_lo, h_hi = rng["h"]
            s_lo, s_hi = rng["s"]
            v_lo, v_hi = rng["v"]
            sub_mask = (
                (hsv[:, :, 0] >= h_lo) & (hsv[:, :, 0] <= h_hi) &
                (hsv[:, :, 1] >= s_lo) & (hsv[:, :, 1] <= s_hi) &
                (hsv[:, :, 2] >= v_lo) & (hsv[:, :, 2] <= v_hi)
            )
            mask |= sub_mask
        return mask

    def _same_ambiguous_group(self, color_a: str, color_b: str) -> bool:
        for group in self._ambiguous_groups:
            if color_a in group and color_b in group:
                return True
        return False

    def extract(self, crop: np.ndarray) -> ColorEstimate:
        if crop is None or crop.size == 0:
            return ColorEstimate(color="unknown", confidence=0.0, distribution={})

        region = self._central_crop(crop)
        if region.size == 0:
            region = crop

        hsv = cv2.cvtColor(region, cv2.COLOR_BGR2HSV)
        total_pixels = hsv.shape[0] * hsv.shape[1]
        if total_pixels == 0:
            return ColorEstimate(color="unknown", confidence=0.0, distribution={})

        pixel_counts: Dict[str, int] = {}
        for color_name in self._hsv_ranges:
            mask = self._pixel_mask_for_color(hsv, color_name)
            pixel_counts[color_name] = int(mask.sum())

        classifiable_pixels = sum(pixel_counts.values())
        distribution = {
            name: (count / classifiable_pixels if classifiable_pixels > 0 else 0.0)
            for name, count in pixel_counts.items()
        }

        if classifiable_pixels == 0:
            return ColorEstimate(color="unknown", confidence=0.0, distribution=distribution)

        ranked = sorted(distribution.items(), key=lambda kv: kv[1], reverse=True)
        top_color, top_fraction = ranked[0]
        second_color, second_fraction = ranked[1] if len(ranked) > 1 else (None, 0.0)

        # Overall confidence combines (a) how much of the whole crop was
        # classifiable at all and (b) how dominant the winning color was
        # among classifiable pixels.
        coverage = classifiable_pixels / total_pixels
        dominance = top_fraction
        confidence = float(np.clip(coverage * dominance, 0.0, 1.0))

        # Soften confidence when the top-2 candidates are known to be
        # visually ambiguous (e.g. white vs silver) and closely matched.
        if second_color and self._same_ambiguous_group(top_color, second_color):
            margin = top_fraction - second_fraction
            if margin < 0.25:
                confidence *= 0.6

        if top_fraction < self._min_pixel_fraction:
            confidence *= 0.5

        return ColorEstimate(color=top_color, confidence=confidence, distribution=distribution)
