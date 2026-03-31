"""tracer/attribution.py — Public API for Tracer."""

from __future__ import annotations

import dataclasses
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


@dataclasses.dataclass
class TrainingExample:
    """A single training example with its index and text."""
    index: int
    text: str
    metadata: Dict[str, Any] = dataclasses.field(default_factory=dict)


@dataclasses.dataclass
class AttributionResult:
    """Result from a Tracer attribution query."""
    query: str
    examples: List[TrainingExample]
    scores: List[float]
    method: str
    metadata: Dict[str, Any] = dataclasses.field(default_factory=dict)

    def top_k(self, k: int = 10) -> "AttributionResult":
        pairs = sorted(zip(self.scores, self.examples), reverse=True)[:k]
        scores, examples = zip(*pairs) if pairs else ([], [])
        return AttributionResult(
            query=self.query,
            examples=list(examples),
            scores=list(scores),
            method=self.method,
            metadata=self.metadata,
        )


class Tracer:
    """
    Training Data Attribution for fine-tuned LLMs.

    Usage:
        tracer = Tracer(model_path="runs/my-lora", dataset=train_dataset)
        result = tracer.attribute("Why does the model say X?")
        print(result.top_k(5))
    """

    def __init__(
        self,
        model_path: Union[str, Path],
        dataset: Any,
        method: str = "datainf",
        device: str = "auto",
    ):
        self.model_path = Path(model_path)
        self.dataset = dataset
        self.method = method
        self.device = device
        self._backend = self._build_backend(method)

    def _build_backend(self, method: str):
        from tracer.backends import (
            DataInfBackend,
            TRAKBackend,
            RepresentationBackend,
            LoRAIHVPBackend,
        )
        dispatch = {
            "datainf": DataInfBackend,
            "trak": TRAKBackend,
            "representation": RepresentationBackend,
            "lora_ihvp": LoRAIHVPBackend,
        }
        if method not in dispatch:
            raise ValueError(f"Unknown method: {method!r}. Choose from {list(dispatch)}")
        return dispatch[method]()

    def attribute(self, query: str) -> AttributionResult:
        """
        Compute attribution scores for all training examples relative to query.

        Returns an AttributionResult with examples ranked by influence score.
        Positive scores = helpful (increased probability of query output).
        Negative scores = harmful (decreased probability of query output).
        """
        raise NotImplementedError(
            "attribute() requires a loaded model and precomputed gradients. "
            "Call tracer.precompute() first, then tracer.attribute(query)."
        )

    def precompute(self) -> None:
        """Precompute per-example gradients/projections for faster attribution."""
        raise NotImplementedError("precompute() is not yet implemented.")
