"""tracer/backends/trak.py — TRAK backend (Park et al., 2023).

Reference: https://arxiv.org/abs/2303.14186
Reference implementation: https://github.com/MadryLab/trak
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from tracer.backends.base import TracerBackend


class TRAKBackend(TracerBackend):
    """
    TRAK: Attributing Model Behavior at Scale.

    Projects per-example gradients into a random low-dimensional subspace,
    then estimates influence via inner products in that subspace.
    """

    def score(self, query_grads: Any, train_grads: Any) -> np.ndarray:
        raise NotImplementedError(
            "TRAKBackend.score() requires precomputed projections. "
            "Call precompute() first."
        )

    def precompute(self, dataset: Any, model: Any) -> None:
        raise NotImplementedError("TRAKBackend.precompute() not yet implemented.")

    def save(self, path: Path) -> None:
        raise NotImplementedError("TRAKBackend.save() not yet implemented.")

    def load(self, path: Path) -> None:
        raise NotImplementedError("TRAKBackend.load() not yet implemented.")
