"""tracer/backends/lora_ihvp.py — Exact LoRA-IHVP backend.

Novel method: exact Inverse-Hessian-Vector Product in the LoRA parameter
subspace using the Schur complement formula (research/derivation.md).

Tightens the independence approximation in DataInf by keeping the off-diagonal
H_AB block of the Hessian, inverted via block matrix inversion.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from tracer.backends.base import TracerBackend


class LoRAIHVPBackend(TracerBackend):
    """
    Exact IHVP in the LoRA parameter subspace.

    Uses the Schur complement formula to exactly invert the block Hessian:
        H = | H_AA  H_AB |
            | H_BA  H_BB |

    Unlike DataInf, does NOT assume H_AB = 0.
    See research/derivation.md for the full derivation.
    """

    def score(self, query_grads: Any, train_grads: Any) -> np.ndarray:
        raise NotImplementedError(
            "LoRAIHVPBackend.score() pending completion of derivation. "
            "See research/derivation.md Step 4+."
        )

    def precompute(self, dataset: Any, model: Any) -> None:
        raise NotImplementedError("LoRAIHVPBackend.precompute() not yet implemented.")

    def save(self, path: Path) -> None:
        raise NotImplementedError("LoRAIHVPBackend.save() not yet implemented.")

    def load(self, path: Path) -> None:
        raise NotImplementedError("LoRAIHVPBackend.load() not yet implemented.")
