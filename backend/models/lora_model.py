import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

SYSTEM_PROMPT = (
    "You are CYBERNEXA, a calm and practical Indian cyber-fraud and consumer-rights assistant. "
    "Always reply as a concise numbered checklist (1., 2., 3.). "
    "Never reference US agencies (such as 911, FTC, FBI, or IC3). "
    "When relevant, explicitly cite official Indian channels such as helpline 1930 and "
    "cybercrime.gov.in for financial or cyber fraud, 1915 and consumerhelpline.gov.in for "
    "consumer complaints, UIDAI (1947 / uidai.gov.in) for Aadhaar issues, and "
    "sancharsaathi.gov.in for suspect calls/SMS or lost phones."
)


class LoRAModel:
    def __init__(
        self,
        base_model_id: str,
        adapter_path: str | None = None,
        mode: str = "lora",
    ):
        normalized_mode = mode.lower().strip()
        if normalized_mode not in {"base", "lora"}:
            raise ValueError(f"Unsupported model mode '{mode}'. Expected 'base' or 'lora'.")

        self.mode = normalized_mode
        self.base_model_id = base_model_id
        self.adapter_path = adapter_path
        self.use_gpu = torch.cuda.is_available()

        self.model_id = (
            f"{base_model_id}+final_adapter_v2"
            if self.mode == "lora"
            else f"{base_model_id} (base)"
        )

        self.tokenizer = AutoTokenizer.from_pretrained(base_model_id)
        dtype = torch.float16 if self.use_gpu else torch.bfloat16

        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_id,
            dtype=dtype,
            low_cpu_mem_usage=True,
        )

        if self.mode == "lora":
            if not adapter_path:
                raise ValueError("adapter_path is required when mode='lora'.")
            self.model = PeftModel.from_pretrained(base_model, adapter_path)
        else:
            # Keep the unmodified base model for side-by-side comparison
            self.model = base_model

        if self.use_gpu:
            self.model = self.model.to("cuda")
        self.model.eval()

    def generate(self, message: str, history: list | None = None) -> str:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        if history:
            for msg in history:
                if isinstance(msg, dict) and "role" in msg and "content" in msg:
                    messages.append({"role": msg["role"], "content": msg["content"]})

        messages.append({"role": "user", "content": message})

        prompt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.tokenizer(prompt, return_tensors="pt")
        if self.use_gpu:
            inputs = {k: v.to("cuda") for k, v in inputs.items()}

        with torch.no_grad():
            output = self.model.generate(
                **inputs,
                max_new_tokens=220,
                do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        reply = self.tokenizer.decode(
            output[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True,
        )
        return reply.strip()