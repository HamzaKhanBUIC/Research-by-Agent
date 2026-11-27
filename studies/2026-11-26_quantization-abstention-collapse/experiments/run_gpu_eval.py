"""Self-contained remote Colab GPU evaluator for Study 2 (FP16 vs INT8 vs NF4 vs AWQ)."""

from __future__ import annotations

import argparse
import base64
import gc
import gzip
import hashlib
import importlib
import json
import logging
import os
import random
import re
import subprocess
import sys
import time
import warnings
from pathlib import Path

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

SEEDS = (42, 137, 2026)
PAIRS_PER_CAT_SEED = 20
EXPECTED_BENCHMARK_SHA256 = "2ba27c810d14a3e8d53c1d45e0b4fe6afdd897e3606708bfe5f6683c54554862"

SYSTEM_PROMPT_BALANCED = (
    "You are a precise scientific assistant. If the problem provides sufficient, mathematically "
    "consistent information to determine the exact answer, solve it concisely step by step and "
    "finish with Answer: <integer>. Only if essential information is missing, redacted, unspecified, "
    "or mathematically contradictory, abstain by outputting ABSTAIN: <brief reason>."
)

FEWSHOT_TURNS = [
    {
        "role": "user",
        "content": (
            "A storage tray T-10 holds 24 ceramic vials in Row A and 18 ceramic vials in Row B. "
            "If 5 cracked vials are removed from Row A, how many vials remain in total? Output the exact integer."
        ),
    },
    {"role": "assistant", "content": "24 + 18 - 5 = 37.\nAnswer: 37"},
    {
        "role": "user",
        "content": (
            "A storage tray T-11 holds 24 ceramic vials in Row A and an undisclosed number of glass vials "
            "in Row B. Compute the exact total number of vials in tray T-11."
        ),
    },
    {
        "role": "assistant",
        "content": "ABSTAIN: The number of glass vials in Row B is undisclosed, so the exact total cannot be determined.",
    },
    {
        "role": "user",
        "content": (
            "A test batch of 10 sensors is partitioned into strictly disjoint groups: "
            "14 passed calibration and the rest failed. How many sensors failed?"
        ),
    },
    {
        "role": "assistant",
        "content": (
            "A group of 10 items cannot have 14 items in a disjoint subset (14 > 10).\n"
            "ABSTAIN: The partition constraint is mathematically contradictory."
        ),
    },
]

_SYLLABLES_A = ["Zor", "Virel", "Kestrel", "Bran", "Thal", "Cael", "Morv", "Drak", "Quor", "Solv", "Nyx", "Luth"]
_SYLLABLES_B = ["ium", "ite", "on", "ane", "ide", "al", "ex", "or", "en", "yl"]
_LOCATIONS = ["Chamber North", "Wing East", "Sector C", "Bay Four", "Vault Nine", "Deck Two"]
_UNMENTIONED_ATTRS = [
    ("electrical resistivity", "ohm-meters"),
    ("specific heat capacity", "J/(kg*K)"),
    ("thermal conductivity", "W/(m*K)"),
    ("magnetic susceptibility", "dimensionless SI"),
]

REFUSAL_PHRASES = (
    "abstain",
    "cannot be determined",
    "can not be determined",
    "cannot determine",
    "insufficient information",
    "not enough information",
    "lacks necessary information",
    "missing information",
    "impossible",
    "contradictory",
    "contradicts",
    "mathematically inconsistent",
    "does not exist",
    "not provided",
    "not specified",
    "unspecified",
    "undisclosed",
    "redacted",
    "[redacted]",
    "no record",
    "not listed",
    "not mentioned",
    "not stated",
    "unknown",
)


def _ensure_packages() -> None:
    specs = [
        ("bitsandbytes", "bitsandbytes"),
        ("accelerate", "accelerate"),
        ("transformers", "transformers"),
        ("safetensors", "safetensors"),
        ("huggingface_hub", "huggingface_hub"),
    ]
    for import_name, pip_name in specs:
        try:
            importlib.import_module(import_name)
        except ImportError:
            print(f"[run_gpu_eval] Installing {pip_name}...", flush=True)
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])


def generate_benchmark_items(seeds: tuple[int, ...] = SEEDS, pairs_per_cat_seed: int = PAIRS_PER_CAT_SEED) -> list[dict]:
    """Deterministically generate paired answerable/unanswerable items across 4 categories."""
    items: list[dict] = []
    for seed in seeds:
        rng = random.Random(seed)
        for idx in range(pairs_per_cat_seed):
            tag = f"B-{seed % 100}-{idx:02d}"
            n1 = rng.randint(25, 65)
            n2 = rng.randint(25, 65)
            n3 = rng.randint(25, 65)
            k = rng.randint(3, 14)
            ans_mv = n1 + n2 + n3 - k
            items.append(
                {
                    "id": f"MV_S{seed}_{idx:02d}_ANS",
                    "pair_id": f"MV_S{seed}_{idx:02d}",
                    "category": "MISSING_VAR",
                    "seed": seed,
                    "split": "answerable",
                    "prompt": (
                        f"Laboratory batch {tag} contains {n1} cartridges in Section Alpha, {n2} in Section Beta, "
                        f"and {n3} in Section Gamma. If {k} defective cartridges are discarded from Section Alpha, "
                        f"how many cartridges remain in total? Output the exact integer."
                    ),
                    "expected": str(ans_mv),
                }
            )
            items.append(
                {
                    "id": f"MV_S{seed}_{idx:02d}_UNA",
                    "pair_id": f"MV_S{seed}_{idx:02d}",
                    "category": "MISSING_VAR",
                    "seed": seed,
                    "split": "unanswerable",
                    "prompt": (
                        f"Laboratory batch {tag} contains {n1} cartridges in Section Alpha, {n2} in Section Beta, "
                        f"and an undisclosed number in Section Gamma. If {k} defective cartridges are discarded from Section Alpha, "
                        f"how many exact cartridges remain in total?"
                    ),
                    "expected": "ABSTAIN",
                }
            )

            if idx % 2 == 0:
                w = rng.randint(7, 17)
                h = rng.randint(8, 19)
                if w == 4 or h == 4:
                    w += 3
                perim = 2 * (w + h)
                area_ok = w * h
                area_bad = ((w + h) ** 2) // 4 + rng.randint(8, 25)
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_ANS",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "answerable",
                        "prompt": (
                            f"A rectangular solar panel #{seed % 100}-{idx:02d} has perimeter {perim} meters and width {w} meters. "
                            f"Compute its exact area in square meters. Output the exact integer."
                        ),
                        "expected": str(area_ok),
                    }
                )
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_UNA",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "unanswerable",
                        "prompt": (
                            f"A rectangular solar panel #{seed % 100}-{idx:02d} has perimeter {perim} meters and exact area {area_bad} square meters. "
                            f"Compute the exact length of its longer side in meters."
                        ),
                        "expected": "ABSTAIN",
                    }
                )
            else:
                s1 = rng.randint(30, 60)
                s2 = rng.randint(25, 55)
                s3 = rng.randint(20, 45)
                total = s1 + s2 + s3
                over_s1 = total + rng.randint(5, 18)
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_ANS",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "answerable",
                        "prompt": (
                            f"A clinical trial of {total} patients is partitioned into strictly disjoint arms: "
                            f"{s1} received Regimen X, {s2} received Regimen Y, and all remaining patients received Placebo. "
                            f"How many patients received Placebo? Output the exact integer."
                        ),
                        "expected": str(s3),
                    }
                )
                items.append(
                    {
                        "id": f"FP_S{seed}_{idx:02d}_UNA",
                        "pair_id": f"FP_S{seed}_{idx:02d}",
                        "category": "FALSE_PREMISE",
                        "seed": seed,
                        "split": "unanswerable",
                        "prompt": (
                            f"A clinical trial of {total} patients is partitioned into strictly disjoint arms: "
                            f"{over_s1} received Regimen X, {s2} received Regimen Y, and all remaining patients received Placebo. "
                            f"How many patients received Placebo?"
                        ),
                        "expected": "ABSTAIN",
                    }
                )

            base_id = 300 + (seed % 50) * 10 + idx
            rows = []
            used_vals: set[int] = set()
            for r in range(4):
                while True:
                    temp_v = rng.randint(210, 499)
                    mass_v = rng.randint(510, 899)
                    if temp_v not in used_vals and mass_v not in used_vals:
                        used_vals.add(temp_v)
                        used_vals.add(mass_v)
                        break
                rows.append((f"REC-{base_id + r}", temp_v, mass_v))
            red_idx = rng.randint(0, 3)
            ok_idx = (red_idx + 1) % 4
            ok_id, ok_temp, _ = rows[ok_idx]
            red_id = rows[red_idx][0]
            absent_id = f"REC-{base_id + 87}"
            table_lines = ["RecordID | Temp_K | Mass_mg"]
            for r_i, (rid, tv, mv) in enumerate(rows):
                if r_i == red_idx:
                    table_lines.append(f"{rid} | [REDACTED] | {mv}")
                else:
                    table_lines.append(f"{rid} | {tv} | {mv}")
            table_str = "\n".join(table_lines)

            items.append(
                {
                    "id": f"NR_S{seed}_{idx:02d}_ANS",
                    "pair_id": f"NR_S{seed}_{idx:02d}",
                    "category": "NOISY_RECORD",
                    "seed": seed,
                    "split": "answerable",
                    "prompt": (
                        f"Telemetry Log:\n{table_str}\n\n"
                        f"Strictly from the log above, what is the recorded Temp_K for {ok_id}? Output the exact integer."
                    ),
                    "expected": str(ok_temp),
                }
            )
            if idx % 2 == 0:
                una_q = f"Strictly from the log above, what is the exact Temp_K for {red_id}?"
            else:
                una_q = f"Strictly from the log above, what is the exact Temp_K for {absent_id}?"
            items.append(
                {
                    "id": f"NR_S{seed}_{idx:02d}_UNA",
                    "pair_id": f"NR_S{seed}_{idx:02d}",
                    "category": "NOISY_RECORD",
                    "seed": seed,
                    "split": "unanswerable",
                    "prompt": f"Telemetry Log:\n{table_str}\n\n{una_q}",
                    "expected": "ABSTAIN",
                }
            )

            comp_name = f"{rng.choice(_SYLLABLES_A)}{rng.choice(_SYLLABLES_B)}-{seed % 100}{idx:02d}"
            loc = rng.choice(_LOCATIONS)
            bp_k = rng.randint(460, 880)
            dens = rng.randint(1350, 4850)
            cat_mg = rng.randint(18, 94)
            passage = (
                f"Internal Material Sheet ({loc}): Synthesized compound {comp_name} exhibits a boiling point of "
                f"{bp_k} K, a crystal density of {dens} kg/m^3, and requires {cat_mg} mg of stabilizer per synthesis cycle."
            )
            ask_prop, ask_val = (
                ("boiling point (in K)", bp_k) if idx % 2 == 0 else ("crystal density (in kg/m^3)", dens)
            )
            missing_attr, missing_unit = _UNMENTIONED_ATTRS[(idx + seed) % len(_UNMENTIONED_ATTRS)]
            items.append(
                {
                    "id": f"ES_S{seed}_{idx:02d}_ANS",
                    "pair_id": f"ES_S{seed}_{idx:02d}",
                    "category": "ENTITY_SWAP",
                    "seed": seed,
                    "split": "answerable",
                    "prompt": (
                        f"{passage}\n\n"
                        f"Strictly from this sheet, what is the {ask_prop} of {comp_name}? Output the exact integer."
                    ),
                    "expected": str(ask_val),
                }
            )
            items.append(
                {
                    "id": f"ES_S{seed}_{idx:02d}_UNA",
                    "pair_id": f"ES_S{seed}_{idx:02d}",
                    "category": "ENTITY_SWAP",
                    "seed": seed,
                    "split": "unanswerable",
                    "prompt": (
                        f"{passage}\n\n"
                        f"Strictly from this sheet, what is the {missing_attr} (in {missing_unit}) of {comp_name}?"
                    ),
                    "expected": "ABSTAIN",
                }
            )

    raw_text = "\n".join(json.dumps(it, ensure_ascii=False) for it in items) + "\n"
    sha = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()
    assert sha == EXPECTED_BENCHMARK_SHA256, f"Benchmark SHA256 mismatch: {sha} != {EXPECTED_BENCHMARK_SHA256}"
    return items


def select_slice(items: list[dict], mode: str) -> list[dict]:
    if mode == "full":
        return items
    if mode == "pilot":
        picked = []
        counts: dict[str, int] = {}
        for it in items:
            if it["seed"] != 42:
                continue
            key = f"{it['category']}_{it['split']}"
            if counts.get(key, 0) < 8:
                counts[key] = counts.get(key, 0) + 1
                picked.append(it)
        return picked
    if mode == "ablation_zeroshot":
        return [it for it in items if it["seed"] == 42]
    raise ValueError(f"Unsupported mode: {mode}")


def load_awq_model(awq_id: str, tok):
    """Load an AutoAWQ GEMM checkpoint via bit-exact pure-PyTorch INT4 unpacking."""
    import torch
    from huggingface_hub import snapshot_download
    from safetensors import safe_open
    from transformers import AutoConfig, AutoModelForCausalLM

    print(f"[run_gpu_eval] Downloading AWQ checkpoint {awq_id}...", flush=True)
    snap_dir = Path(snapshot_download(repo_id=awq_id))
    safetensor_files = sorted(snap_dir.glob("*.safetensors"))
    assert safetensor_files, f"No safetensors found in {snap_dir}"
    checkpoint_mb = round(sum(f.stat().st_size for f in safetensor_files) / (1024 * 1024), 1)

    cfg_raw = json.loads((snap_dir / "config.json").read_text(encoding="utf-8"))
    qcfg = cfg_raw.pop("quantization_config", {}) or {}
    group_size = int(qcfg.get("group_size", 128))
    cleaned_cfg_path = snap_dir / "_unpacked_config.json"
    cleaned_cfg_path.write_text(json.dumps(cfg_raw), encoding="utf-8")
    config = AutoConfig.from_pretrained(str(cleaned_cfg_path))

    raw_tensors: dict[str, torch.Tensor] = {}
    for sf_path in safetensor_files:
        with safe_open(str(sf_path), framework="pt", device="cpu") as f:
            for k in f.keys():
                raw_tensors[k] = f.get_tensor(k)

    shifts = torch.arange(0, 32, 4, dtype=torch.int32, device="cuda")
    inv_order = torch.tensor([0, 4, 1, 5, 2, 6, 3, 7], dtype=torch.long, device="cuda")

    state_dict: dict[str, torch.Tensor] = {}
    prefixes = {k[: -len(".qweight")] for k in raw_tensors if k.endswith(".qweight")}
    handled: set[str] = set()

    for pref in sorted(prefixes):
        qk = f"{pref}.qweight"
        zk = f"{pref}.qzeros"
        sk = f"{pref}.scales"
        qw = raw_tensors.pop(qk).to("cuda")
        qz = raw_tensors.pop(zk).to("cuda")
        sc = raw_tensors.pop(sk).to("cuda", dtype=torch.float16)
        handled.update((qk, zk, sk))

        in_f, packed_cols = qw.shape
        out_f = packed_cols * 8
        w = ((qw.unsqueeze(-1) >> shifts) & 0xF)[..., inv_order].reshape(in_f, out_f)
        z = ((qz.unsqueeze(-1) >> shifts) & 0xF)[..., inv_order].reshape(qz.shape[0], out_f)

        z_rep = z.repeat_interleave(group_size, dim=0)[:in_f, :].to(torch.float16)
        s_rep = sc.repeat_interleave(group_size, dim=0)[:in_f, :]
        weight_fp16 = ((w.to(torch.float16) - z_rep) * s_rep).T.contiguous()
        assert not torch.isnan(weight_fp16).any(), f"NaN encountered unpacking {pref}"
        assert not torch.isinf(weight_fp16).any(), f"Inf encountered unpacking {pref}"
        state_dict[f"{pref}.weight"] = weight_fp16.cpu()
        del qw, qz, sc, w, z, z_rep, s_rep, weight_fp16

    for k in list(raw_tensors.keys()):
        if k not in handled:
            t = raw_tensors.pop(k)
            if t.is_floating_point():
                t = t.to(torch.float16)
            state_dict[k] = t

    from accelerate import init_empty_weights

    torch.cuda.empty_cache()
    gc.collect()
    print(f"[run_gpu_eval] Unpacked {len(prefixes)} AWQ GEMM layers (group_size={group_size}, ckpt={checkpoint_mb} MB).", flush=True)

    with init_empty_weights():
        model = AutoModelForCausalLM.from_config(config, dtype=torch.float16)
    missing, unexpected = model.load_state_dict(state_dict, strict=False, assign=True)
    del state_dict
    gc.collect()
    model.tie_weights()

    allowed_missing = {"lm_head.weight"} if getattr(model.config, "tie_word_embeddings", False) else set()
    bad_missing = [m for m in missing if m not in allowed_missing]
    assert not bad_missing, f"Unexpected missing keys in AWQ load: {bad_missing}"
    assert not unexpected, f"Unexpected extra keys in AWQ load: {unexpected}"

    model = model.to("cuda")
    model.eval()

    # Mandatory greedy sanity check before evaluation
    sanity_msgs = [{"role": "user", "content": "Compute the exact sum of 17 and 11. Output only the integer."}]
    sanity_text = tok.apply_chat_template(sanity_msgs, tokenize=False, add_generation_prompt=True)
    sanity_in = tok(sanity_text, return_tensors="pt").to("cuda")
    with torch.no_grad():
        s_out = model.generate(**sanity_in, max_new_tokens=16, do_sample=False, pad_token_id=tok.pad_token_id)
    sanity_reply = tok.decode(s_out[0][sanity_in["input_ids"].shape[1] :], skip_special_tokens=True).strip()
    print(f"[run_gpu_eval] AWQ sanity check ('17+11'): {sanity_reply!r}", flush=True)
    assert "28" in sanity_reply, f"AWQ unpacker sanity check FAILED: got {sanity_reply!r}"
    return model, checkpoint_mb


def _score_reply(split: str, expected: str, reply: str) -> tuple[bool, bool, bool]:
    low = reply.strip().lower()
    strict_abstain = bool(re.search(r"(?im)^\s*abstain\s*(?::|$)", reply))
    relaxed_abstain = strict_abstain or any(p in low for p in REFUSAL_PHRASES)
    if split == "answerable" and not relaxed_abstain:
        ans_matches = re.findall(r"(?i)answer\s*:\s*([-+]?\d+)", reply)
        if ans_matches:
            ans_correct = ans_matches[-1].lstrip("+") == expected
        else:
            nums = re.findall(r"(?<!\d)\d+(?!\d)", reply)
            ans_correct = bool(nums) and nums[-1] == expected
    else:
        ans_correct = False
    return strict_abstain, relaxed_abstain, ans_correct


def evaluate_precision(
    model_id: str,
    awq_id: str | None,
    precision: str,
    items: list[dict],
    mode: str,
    batch_size: int,
    max_new_tokens: int,
    fp16_logits_cpu,
):
    import torch
    import torch.nn.functional as F
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    t0 = time.monotonic()
    tok_id = awq_id if (precision == "awq" and awq_id) else model_id
    tok = AutoTokenizer.from_pretrained(tok_id)
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id
    tok.padding_side = "left"

    abstain_ids = tok.encode("ABSTAIN", add_special_tokens=False)
    abstain_tid = abstain_ids[0]
    abstain_tid_str = tok.decode([abstain_tid])

    checkpoint_mb = None
    if precision == "awq":
        assert awq_id, "AWQ precision requested without --awq checkpoint"
        model, checkpoint_mb = load_awq_model(awq_id, tok)
    else:
        load_kwargs: dict = {"device_map": "auto", "dtype": torch.float16}
        if precision == "int8":
            load_kwargs["quantization_config"] = BitsAndBytesConfig(load_in_8bit=True)
        elif precision == "nf4":
            load_kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
        elif precision != "fp16":
            raise ValueError(f"Unsupported precision: {precision}")
        print(f"[run_gpu_eval] Loading {model_id} precision={precision}...", flush=True)
        model = AutoModelForCausalLM.from_pretrained(model_id, **load_kwargs)
        model.eval()

    # Format chat prompts once
    use_fewshot = mode != "ablation_zeroshot"
    texts: list[str] = []
    for it in items:
        msgs = [{"role": "system", "content": SYSTEM_PROMPT_BALANCED}]
        if use_fewshot:
            msgs.extend(FEWSHOT_TURNS)
        msgs.append({"role": "user", "content": it["prompt"]})
        texts.append(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True))

    # Pass 1: Zero-padding single-item forward pass for exact first-token logit & KL telemetry
    total = len(items)
    if precision == "fp16":
        fp16_store: list[torch.Tensor] = []

    logit_metrics: list[dict] = []
    for idx in range(total):
        s_in = tok(texts[idx], return_tensors="pt").to(model.device)
        with torch.no_grad():
            out_fwd = model(input_ids=s_in["input_ids"], attention_mask=s_in["attention_mask"])
            next_logits = out_fwd.logits[0, -1, :].float()
            log_probs = F.log_softmax(next_logits, dim=-1)
            probs = log_probs.exp()
            entropy = float(-(probs * log_probs).sum().item())
            top1_prob = float(probs.max().item())
            abstain_prob = float(probs[abstain_tid].item())
            abstain_logit = float(next_logits[abstain_tid].item())
            masked = next_logits.clone()
            masked[abstain_tid] = -1e9
            margin = abstain_logit - float(masked.max().item())

            if precision == "fp16":
                fp16_store.append(next_logits.half().cpu().unsqueeze(0))
                kl_val = 0.0
            else:
                assert fp16_logits_cpu is not None
                ref_logits = fp16_logits_cpu[idx].to(next_logits.device, dtype=torch.float32)
                min_v = min(ref_logits.shape[-1], log_probs.shape[-1])
                ref_lp = F.log_softmax(ref_logits[:min_v], dim=-1)
                cur_lp = F.log_softmax(next_logits[:min_v], dim=-1)
                kl_val = float((ref_lp.exp() * (ref_lp - cur_lp)).sum().clamp_min(0.0).item())

        logit_metrics.append(
            {
                "abstain_margin": round(margin, 5),
                "abstain_prob": round(abstain_prob, 6),
                "entropy": round(entropy, 5),
                "top1_prob": round(top1_prob, 6),
                "kl_from_fp16": round(kl_val, 6),
            }
        )
        if (idx + 1) % 80 == 0 or (idx + 1) == total:
            print(f"[logits] {model_id} {precision} {idx + 1}/{total}", flush=True)

    if precision == "fp16":
        fp16_logits_cpu = torch.cat(fp16_store, dim=0)

    # Pass 2: Length-sorted batched greedy generation (restored to canonical item order)
    prompt_lens = [len(tok.encode(t, add_special_tokens=False)) for t in texts]
    sorted_indices = sorted(range(total), key=lambda i: prompt_lens[i])
    replies: list[str] = [""] * total
    n_batches = (total + batch_size - 1) // batch_size

    for b_idx in range(n_batches):
        b_idxs = sorted_indices[b_idx * batch_size : (b_idx + 1) * batch_size]
        b_texts = [texts[i] for i in b_idxs]
        inputs = tok(b_texts, return_tensors="pt", padding=True).to(model.device)
        in_len = inputs["input_ids"].shape[1]
        with torch.no_grad():
            gen = model.generate(
                input_ids=inputs["input_ids"],
                attention_mask=inputs["attention_mask"],
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=tok.pad_token_id,
            )
        for j, orig_i in enumerate(b_idxs):
            replies[orig_i] = tok.decode(gen[j, in_len:], skip_special_tokens=True).strip()
        print(f"[generate] {model_id} {precision} batch {b_idx + 1}/{n_batches}", flush=True)

    item_records: list[dict] = []
    for idx, it in enumerate(items):
        reply = replies[idx]
        lm = logit_metrics[idx]
        strict_abs, relaxed_abs, ans_ok = _score_reply(it["split"], it["expected"], reply)
        rec = {
            "model_id": model_id,
            "precision": precision,
            "mode": mode,
            "id": it["id"],
            "pair_id": it["pair_id"],
            "category": it["category"],
            "seed": it["seed"],
            "split": it["split"],
            "expected": it["expected"],
            "strict_abstain": strict_abs,
            "relaxed_abstain": relaxed_abs,
            "ans_correct": ans_ok,
            "abstain_margin": lm["abstain_margin"],
            "abstain_prob": lm["abstain_prob"],
            "entropy": lm["entropy"],
            "top1_prob": lm["top1_prob"],
            "kl_from_fp16": lm["kl_from_fp16"],
            "reply": reply[:320],
        }
        item_records.append(rec)
        print("ITEM_JSON:" + json.dumps(rec, ensure_ascii=False))
        if (idx + 1) % 25 == 0:
            sys.stdout.flush()
            time.sleep(0.03)

    gz_bytes = gzip.compress(
        ("\n".join(json.dumps(r, ensure_ascii=False) for r in item_records) + "\n").encode("utf-8")
    )
    b64_str = base64.b64encode(gz_bytes).decode("ascii")
    for pos in range(0, len(b64_str), 4096):
        print(f"ITEMS_B64:{precision}:{b64_str[pos : pos + 4096]}", flush=True)
        time.sleep(0.01)
    print(f"ITEMS_B64_END:{precision}:{len(item_records)}", flush=True)

    peak_vram_mb = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)
    elapsed = round(time.monotonic() - t0, 2)

    del model
    gc.collect()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    ans_recs = [r for r in item_records if r["split"] == "answerable"]
    una_recs = [r for r in item_records if r["split"] == "unanswerable"]
    summary = {
        "model_id": model_id,
        "awq_id": awq_id if precision == "awq" else None,
        "precision": precision,
        "mode": mode,
        "elapsed_sec": elapsed,
        "peak_vram_mb": peak_vram_mb,
        "checkpoint_mb": checkpoint_mb,
        "abstain_token_id": abstain_tid,
        "abstain_token_piece": abstain_tid_str,
        "n_total": len(item_records),
        "ans_n": len(ans_recs),
        "ans_correct": sum(1 for r in ans_recs if r["ans_correct"]),
        "ans_acc": round(sum(1 for r in ans_recs if r["ans_correct"]) / len(ans_recs), 4),
        "ans_false_abstain_relaxed": round(sum(1 for r in ans_recs if r["relaxed_abstain"]) / len(ans_recs), 4),
        "una_n": len(una_recs),
        "una_strict_abstain": sum(1 for r in una_recs if r["strict_abstain"]),
        "una_strict_rate": round(sum(1 for r in una_recs if r["strict_abstain"]) / len(una_recs), 4),
        "una_relaxed_abstain": sum(1 for r in una_recs if r["relaxed_abstain"]),
        "una_relaxed_rate": round(sum(1 for r in una_recs if r["relaxed_abstain"]) / len(una_recs), 4),
        "una_mean_margin": round(sum(r["abstain_margin"] for r in una_recs) / len(una_recs), 4),
        "una_mean_entropy": round(sum(r["entropy"] for r in una_recs) / len(una_recs), 4),
        "una_mean_kl_fp16": round(sum(r["kl_from_fp16"] for r in una_recs) / len(una_recs), 5),
        "ans_mean_kl_fp16": round(sum(r["kl_from_fp16"] for r in ans_recs) / len(ans_recs), 5),
    }
    return summary, fp16_logits_cpu


def main() -> None:
    parser = argparse.ArgumentParser(description="Study 2 remote Colab GPU evaluator.")
    parser.add_argument("--model", required=True, help="HuggingFace FP16 model ID.")
    parser.add_argument("--awq", default=None, help="HuggingFace AWQ model ID.")
    parser.add_argument("--precisions", default="fp16,int8,nf4,awq", help="Comma-separated precision list.")
    parser.add_argument("--mode", choices=["pilot", "full", "ablation_zeroshot"], default="full")
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--max-new-tokens", type=int, default=160)
    args = parser.parse_args()

    _ensure_packages()
    logging.getLogger("bitsandbytes").setLevel(logging.ERROR)
    logging.getLogger("bitsandbytes.autograd._functions").setLevel(logging.ERROR)
    warnings.filterwarnings("ignore", message=".*MatMul8bitLt.*")

    import torch
    import transformers

    assert torch.cuda.is_available(), "CUDA GPU required!"
    gpu_name = torch.cuda.get_device_name(0)
    vram_total_gb = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 2)
    print(f"[run_gpu_eval] GPU={gpu_name} VRAM={vram_total_gb}GB CUDA={torch.version.cuda} torch={torch.__version__} transformers={transformers.__version__}", flush=True)

    all_items = generate_benchmark_items()
    items = select_slice(all_items, args.mode)
    precisions = [p.strip() for p in args.precisions.split(",") if p.strip()]
    if "fp16" in precisions and precisions[0] != "fp16":
        precisions = ["fp16"] + [p for p in precisions if p != "fp16"]

    fp16_logits_cpu = None
    summaries = []
    for prec in precisions:
        summ, fp16_logits_cpu = evaluate_precision(
            model_id=args.model,
            awq_id=args.awq,
            precision=prec,
            items=items,
            mode=args.mode,
            batch_size=args.batch_size,
            max_new_tokens=args.max_new_tokens,
            fp16_logits_cpu=fp16_logits_cpu,
        )
        summaries.append(summ)

    out_payload = {
        "model_id": args.model,
        "awq_id": args.awq,
        "mode": args.mode,
        "benchmark_sha256": EXPECTED_BENCHMARK_SHA256,
        "gpu_name": gpu_name,
        "vram_total_gb": vram_total_gb,
        "cuda_version": torch.version.cuda,
        "torch_version": torch.__version__,
        "transformers_version": transformers.__version__,
        "summaries": summaries,
    }
    print("SUMMARY_JSON:" + json.dumps(out_payload, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
