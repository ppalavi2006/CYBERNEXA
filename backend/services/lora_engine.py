import re
import threading

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from backend.config import settings

SYSTEM_PROMPT = "You are CyberShield India, a concise first-responder assistant for Indian cyber scams, UPI fraud, and consumer rights. Always respond with exact, actionable Indian steps in a numbered checklist: helpline 1930, cybercrime.gov.in, bank fraud reporting (highlighting RBI's zero-liability and 3-working-day reporting rule, transitioning to 5 calendar days from Jan 1, 2027), or National Consumer Helpline 1915 / consumerhelpline.gov.in / e-Jagriti. Keep replies under 4–5 steps with zero fluff. Never invent laws or give generic essays. If a question is outside Indian cyber/consumer safety, politely refuse and state what you can help with."

_lock = threading.Lock()
_model = None
_tok = None


def load():
    global _model, _tok
    if _model is not None:
        return
    tok = AutoTokenizer.from_pretrained(settings.MODEL_ID)
    base = AutoModelForCausalLM.from_pretrained(
        settings.MODEL_ID, torch_dtype=torch.float16
    ).to("cuda")
    _model = PeftModel.from_pretrained(base, settings.MODEL_ADAPTER_PATH).eval()
    _tok = tok


def is_ready():
    return _model is not None


def _run(message, history):
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history or []:
        item = item if isinstance(item, dict) else item.model_dump()
        msgs.append({"role": item["role"], "content": item["content"]})
    msgs.append({"role": "user", "content": message})
    inputs = _tok.apply_chat_template(
        msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True
    ).to(_model.device)
    with torch.inference_mode():
        out = _model.generate(
            **inputs, max_new_tokens=300, do_sample=False,
            pad_token_id=_tok.eos_token_id,
        )
    text = _tok.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    return re.sub(r"Never share your OTP[^\n]*", "", text).strip()


def generate(message, history, provider="lora"):
    with _lock:
        if provider == "base":
            with _model.disable_adapter():
                return _run(message, history), settings.MODEL_ID
        return _run(message, history), settings.MODEL_ADAPTER_PATH