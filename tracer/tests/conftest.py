"""tracer/tests/conftest.py — pytest fixtures for Tracer tests."""

import pytest


@pytest.fixture(scope="session")
def tiny_model_id():
    """Small model for fast testing."""
    return "TinyLlama/TinyLlama-1.1B-Chat-v1.0"


@pytest.fixture(scope="session")
def sample_texts():
    """Small sample dataset for testing."""
    return [
        "The capital of France is Paris.",
        "Machine learning is a subset of artificial intelligence.",
        "LoRA reduces the number of trainable parameters.",
        "Influence functions measure training data importance.",
        "The Hessian matrix captures second-order loss curvature.",
    ]
