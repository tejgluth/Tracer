"""tracer/backends/representation.py — Representation similarity baseline.

Fast nearest-neighbor retrieval in embedding space. No gradients needed.
Use as a sanity check / fast approximation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from tracer.backends.base import TracerBackend


class RepresentationBackend(TracerBackend):
    """
    Cosine similarity in the final hidden layer embedding space.

    Fastest backend — no gradient computation. Good for sanity checks.
    """

    def score(self, query_grads: Any, train_grads: Any) -> np.ndarray:
        raise NotImplementedError(
            "RepresentationBackend.score() requires precomputed embeddings. "
            "Call precompute() first."
        )

    def precompute(self, dataset: Any, model: Any) -> None:
        raise NotImplementedError("RepresentationBackend.precompute() not yet implemented.")

    def save(self, path: Path) -> None:
        raise NotImplementedError("RepresentationBackend.save() not yet implemented.")

    def load(self, path: Path) -> None:
        raise NotImplementedError("RepresentationBackend.load() not yet implemented.")
