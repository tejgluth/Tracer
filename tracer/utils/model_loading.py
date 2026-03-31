"""tracer/utils/model_loading.py — Load LoRA fine-tuned models."""

from pathlib import Path
from typing import Union
import torch


def load_lora_model(model_path: Union[str, Path], device: str = "auto"):
    """
    Load a LoRA fine-tuned model from disk or HuggingFace Hub.

    Handles two cases:
      (a) A local directory containing a saved LoRA adapter
      (b) A HuggingFace model ID (base model — LoRA applied separately)

    Returns the model in eval() mode on the correct device.
    """
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel, PeftConfig

    model_path = Path(model_path) if model_path else None

    # Resolve device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"

    # Case (a): local LoRA adapter directory
    if model_path and model_path.exists() and (model_path / "adapter_config.json").exists():
        config = PeftConfig.from_pretrained(str(model_path))
        base_model_id = config.base_model_name_or_path
        base = AutoModelForCausalLM.from_pretrained(
            base_model_id,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map=device,
        )
        model = PeftModel.from_pretrained(base, str(model_path))

    # Case (b): HuggingFace model ID or plain base model path
    else:
        model_id = str(model_path) if model_path else "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map=device,
        )

    model.eval()
    return model
