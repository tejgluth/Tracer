"""tracer/backends/datainf.py — DataInf backend (Kwon et al., ICLR 2024).

Reference: https://arxiv.org/abs/2310.00902
Reference implementation: https://github.com/ykwon0407/DataInf
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

import numpy as np

from tracer.backends.base import TracerBackend


class DataInfBackend(TracerBackend):
    """
    DataInf: Efficiently Estimating Data Influence in LoRA-tuned LLMs.

    Uses the Fisher Information Matrix approximation with LoRA structure
    to compute IHVP efficiently. Approximates independence between A and B
    gradient blocks (block-diagonal Fisher).
    """

    def score(self, query_grads: Any, train_grads: Any) -> np.ndarray:
        raise NotImplementedError(
            "DataInfBackend.score() requires precomputed Fisher matrices. "
            "Call precompute() first."
        )

    def precompute(self, dataset: Any, model: Any) -> None:
        raise NotImplementedError("DataInfBackend.precompute() not yet implemented.")

    def save(self, path: Path) -> None:
        raise NotImplementedError("DataInfBackend.save() not yet implemented.")

    def load(self, path: Path) -> None:
        raise NotImplementedError("DataInfBackend.load() not yet implemented.")
