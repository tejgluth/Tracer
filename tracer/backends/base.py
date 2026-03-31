"""tracer/backends/base.py — Abstract base class for Tracer backends."""

from __future__ import annotations

import abc
from pathlib import Path
from typing import Any, Optional

import numpy as np


class TracerBackend(abc.ABC):
    """Abstract base class for all Tracer attribution backends."""

    @abc.abstractmethod
    def score(
        self,
        query_grads: Any,
        train_grads: Any,
    ) -> np.ndarray:
        """
        Compute influence scores for all training examples.

        Args:
            query_grads: Gradients (or projections) for the query example.
            train_grads: Gradients (or projections) for training examples.

        Returns:
            1-D numpy array of influence scores, one per training example.
            Positive = helpful, Negative = harmful.
        """

    @abc.abstractmethod
    def precompute(self, dataset: Any, model: Any) -> None:
        """Precompute any cached quantities (e.g. projected gradients)."""

    def save(self, path: Path) -> None:
        """Save precomputed state to disk."""
        raise NotImplementedError(f"{type(self).__name__}.save() not implemented")

    def load(self, path: Path) -> None:
        """Load precomputed state from disk."""
        raise NotImplementedError(f"{type(self).__name__}.load() not implemented")
