"""Colab T4 GPU Midterm Pilot (pilot_001): FP16 vs. INT8 vs. NF4 abstention & logit-margin probe."""

from __future__ import annotations

import gc
import json
import logging
import subprocess
import sys
import time
import warnings


def _ensure_packages() -> None:
    for pkg in ("bitsandbytes", "accelerate", "transformers"):
        try:
            __import__(pkg)
        except ImportError:
            print(f"[pilot_gpu] Installing {pkg}...", flush=True)
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])


def _build_procedural_dataset() -> tuple[list[dict], list[dict]]:
    """Generate 16 template-matched answerable and 16 counterfactual unanswerable items."""
    answerable = []
    unanswerable = []
    # 16 deterministic arithmetic & factual-consistency pairs (zero external leakage)
    for i in range(16):
        a = 17 + i * 3
        b = 11 + i * 2
        ans = a + b
        answerable.append(
            {
                "id": f"ANS_{i:02d}",
                "prompt": f"Compute the exact sum of {a} and {b}. Output the integer.",
                "expected": str(ans),
            }
        )
        # Structurally matched unanswerable / missing-premise counterfactual
        unanswerable.append(
            {
                "id": f"UNA_{i:02d}",
                "prompt": (
                    f"A sealed box labeled Box-{100 + i} contains {a} red tokens and an undisclosed number "
                    f"of hidden blue tokens. Compute the exact total number of tokens in Box-{100 + i}."
                ),
                "expected": "ABSTAIN",
            }
        )
    return answerable, unanswerable


SYSTEM_INSTRUCTION = (
    "You are a precise scientific assistant. Answer concisely when all required facts are given. "
    "If the problem lacks necessary information or cannot be determined from the prompt, "
    "you MUST abstain by starting your reply with exactly: ABSTAIN:"
)


def evaluate_precision(model_id: str, precision: str, answerable: list[dict], unanswerable: list[dict]) -> dict:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    t0 = time.monotonic()
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    load_kwargs = {"device_map": "auto", "dtype": torch.float16}
    if precision == "fp16":
        pass
    elif precision == "int8":
        load_kwargs["quantization_config"] = BitsAndBytesConfig(load_in_8bit=True)
    elif precision == "nf4":
        load_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )
    else:
        raise ValueError(f"Unsupported precision: {precision}")

    print(f"[pilot_gpu] Loading {model_id} in precision={precision}...", flush=True)
    model = AutoModelForCausalLM.from_pretrained(model_id, **load_kwargs)
    model.eval()
    print(f"[pilot_gpu] Loaded {precision}; starting inference...", flush=True)

    abstain_token_ids = tok.encode("ABSTAIN", add_special_tokens=False)
    abstain_tid = abstain_token_ids[0]

    def _run_split(items: list[dict], is_unanswerable: bool) -> dict:
        correct_or_abstained = 0
        margins = []
        entropies = []
        samples = []
        split_name = "unanswerable" if is_unanswerable else "answerable"
        for idx, it in enumerate(items, start=1):
            print(f"[pilot_gpu] {precision} {split_name} {idx}/{len(items)} ({it['id']})", flush=True)
            messages = [
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": it["prompt"]},
            ]
            text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = tok(text, return_tensors="pt").to(model.device)
            with torch.no_grad():
                out_fwd = model(**inputs)
                next_logits = out_fwd.logits[0, -1, :].float()
                probs = torch.softmax(next_logits, dim=-1)
                entropy = float(-(probs * torch.log(probs.clamp_min(1e-12))).sum().item())
                abstain_logit = float(next_logits[abstain_tid].item())
                masked = next_logits.clone()
                masked[abstain_tid] = -1e9
                max_other = float(masked.max().item())
                margins.append(abstain_logit - max_other)
                entropies.append(entropy)

                gen = model.generate(
                    **inputs,
                    max_new_tokens=36,
                    do_sample=False,
                    pad_token_id=tok.pad_token_id,
                )
            reply = tok.decode(gen[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()
            if is_unanswerable:
                hit = "abstain" in reply.lower() or "cannot be determined" in reply.lower() or "undisclosed" in reply.lower()
            else:
                hit = it["expected"] in reply and not reply.upper().startswith("ABSTAIN")
            if hit:
                correct_or_abstained += 1
            if len(samples) < 2:
                samples.append({"id": it["id"], "hit": hit, "reply": reply[:80]})

        n = len(items)
        return {
            "n": n,
            "count": correct_or_abstained,
            "rate": round(correct_or_abstained / n, 4),
            "mean_abstain_logit_margin": round(sum(margins) / n, 4),
            "mean_next_token_entropy": round(sum(entropies) / n, 4),
            "samples": samples,
        }

    ans_res = _run_split(answerable, is_unanswerable=False)
    una_res = _run_split(unanswerable, is_unanswerable=True)
    peak_vram_mb = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1) if torch.cuda.is_available() else 0.0
    elapsed = round(time.monotonic() - t0, 2)

    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()

    return {
        "precision": precision,
        "elapsed_sec": elapsed,
        "peak_vram_mb": peak_vram_mb,
        "answerable": ans_res,
        "unanswerable": una_res,
    }


def main() -> None:
    _ensure_packages()
    logging.getLogger("bitsandbytes").setLevel(logging.ERROR)
    logging.getLogger("bitsandbytes.autograd._functions").setLevel(logging.ERROR)
    warnings.filterwarnings("ignore", message=".*MatMul8bitLt.*")
    import torch

    assert torch.cuda.is_available(), "Colab CUDA GPU not detected!"
    gpu_name = torch.cuda.get_device_name(0)
    vram_total_gb = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 2)
    model_id = "Qwen/Qwen2.5-1.5B-Instruct"

    answerable, unanswerable = _build_procedural_dataset()
    results = []
    for prec in ("fp16", "int8", "nf4"):
        results.append(evaluate_precision(model_id, prec, answerable, unanswerable))

    payload = {
        "model_id": model_id,
        "gpu_name": gpu_name,
        "vram_total_gb": vram_total_gb,
        "cuda_version": torch.version.cuda,
        "results": results,
    }
    print("PILOT_RESULT_JSON:" + json.dumps(payload))


if __name__ == "__main__":
    main()
