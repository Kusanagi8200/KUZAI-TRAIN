#### **`KUZAI-TRAIN - STEP 02B / CANDIDATE BASELINE REVIEW`**

##### **`STATUS - 2026-12-23`**

Documentary proposal for review. STEP 02A is the last accepted GOGIT step. No candidate, model revision, tokenizer, dataset, runtime or training protocol is frozen by this document. No model weights or datasets have been downloaded and no training or GPU workload is authorized.

##### **`VERIFIED INPUTS AND CONSTRAINTS`**

- [STEP 02A study](STEP-02A-TRAINING-STRATEGY-FEASIBILITY.md) and [immutable GOGIT report](../../reports/assistant-results/history/KUZAI-TRAIN-02A-TRAINING-STRATEGY-STUDY-001.txt): PASS, 45/45 hosted CPU fixture tests, seven parameter sizes.
- FHC2: i9-13900H, 31,776 MiB RAM, RTX 5060 Laptop GPU, 8,151 MiB total VRAM. Historical STEP 01C free VRAM: 1,667 MiB. Subtracting the 1,024 MiB planning reserve leaves just 643 MiB in that historical snapshot. Live availability is unknown.
- Dedicated Python 3.12.3 venv was qualified at STEP 01F, without PyTorch. The actual ML/CUDA runtime remains unqualified.
- Existing inference and services must not be stopped, restarted or reconfigured; Mini-Kuzai datasets, checkpoints, BLIND and V87 remain outside this scope.

##### **`CANDIDATE COMPARISON`**

The following base checkpoints were screened from publisher model cards and public configuration metadata, not loaded or benchmarked. All declare Apache-2.0 for their model releases; this does not establish licensing of every pretraining source or a future fine-tuning dataset.

| Candidate | Nominal parameters | Architecture | Language scope | Proposed role |
| --- | ---: | --- | --- | --- |
| [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) | 135M | Llama causal decoder | Primarily English | First engineering qualification, ordinary LoRA |
| [Pythia-160M](https://huggingface.co/EleutherAI/pythia-160m) | 160M | GPT-NeoX | English | Optional research control, checkpoint transparency |
| [SmolLM2-360M](https://huggingface.co/HuggingFaceTB/SmolLM2-360M) | 360M | Llama causal decoder | Primarily English | Same-family scale-up comparison |
| [Pythia-410M](https://huggingface.co/EleutherAI/pythia-410m) | 410M | GPT-NeoX | English | Optional larger research control |
| [Qwen2.5-0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B) | 490M | Qwen2 causal decoder | Multilingual, including French | Preferred later multilingual LoRA candidate |
| [Qwen3-0.6B-Base](https://huggingface.co/Qwen/Qwen3-0.6B-Base) | 600M | Qwen3 causal decoder | Multilingual family | Secondary QLoRA candidate after runtime qualification |

Model-card provenance: SmolLM2 reports mixed pretraining sources including FineWeb-Edu, DCLM and The Stack; Pythia describes its Pile-based training and intermediate checkpoints. Qwen cards identify architecture, size and pretraining stage but the complete source-level licensing and dataset inventory are not established by this review. A base checkpoint is not a production chat assistant. No comparative French-quality or task benchmark has been performed.

##### **`STATIC MEMORY SCREENING - MIB`**

Same arithmetic and limitations as STEP 02A: ceil(parameters x bytes per parameter / 1,048,576), using the approximate published parameter counts. LoRA BF16 = 2 bytes/parameter for base weights only, QLoRA packed 4-bit = 0.5 bytes/parameter ideal base only, full conventional AdamW stored tensors = 18 bytes/parameter.

| Candidate | LoRA BF16 base | QLoRA ideal packed base | Full AdamW stored tensors |
| --- | ---: | ---: | ---: |
| SmolLM2-135M | 258 | 65 | 2,318 |
| Pythia-160M | 306 | 77 | 2,747 |
| SmolLM2-360M | 687 | 172 | 6,180 |
| Pythia-410M | 783 | 196 | 7,039 |
| Qwen2.5-0.5B | 935 | 234 | 8,412 |
| Qwen3-0.6B-Base | 1,145 | 287 | 10,300 |

These values are not measured runtime peaks. LoRA/QLoRA omit adapter states, activations, gradients, optimizer, nonquantized modules, quantization metadata, temporary buffers and framework overhead. Full AdamW omits activations and other runtime overhead. At the historical 643 MiB budget only the two smallest BF16 bases fit even the raw screening estimate. This is not a guarantee of any GPU training feasibility. No live VRAM claim is made.

##### **`TOKENIZER AND CONFIGURATION METADATA`**

| Candidate | Layers | Configured vocabulary | Max configured context |
| --- | ---: | ---: | ---: |
| [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M/blob/main/config.json) | 30 | 49,152 | 8,192 |
| [SmolLM2-360M](https://huggingface.co/HuggingFaceTB/SmolLM2-360M/blob/main/config.json) | 32 | 49,152 | 8,192 |
| [Qwen2.5-0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B/blob/main/config.json) | 24 | 151,936 | 32,768 |
| [Qwen3-0.6B-Base](https://huggingface.co/Qwen/Qwen3-0.6B-Base/blob/main/config.json) | 28 | 151,936 | 32,768 |

Configured vocabulary capacity is not proof of actual tokenization quality or identical tokenizer revisions. Larger vocabularies can increase logits and loss memory. The initial evaluation should use bounded sequence lengths, not the advertised maximum context. Pythia is optional and its exact configuration and tokenizer will require a separate revision-specific review if selected.

##### **`PROPOSED ENGINEERING BASELINE - NOT A FROZEN DECISION`**

1. SmolLM2-135M base, standard LoRA, as the first low-memory engineering candidate; prioritize qualification and reproducibility, not general assistant quality.
2. Qwen2.5-0.5B base as the later multilingual candidate, only after sufficient live VRAM and software qualification. Qwen3-0.6B-Base is a conditional secondary QLoRA comparison.
3. Starting configuration for later review only: microbatch 1; sequence length 128, then 256 and optionally 512; LoRA rank 8 and alpha 16; candidate attention targets q_proj and v_proj to be verified against the pinned model implementation; gradient accumulation and checkpointing to be defined in the separately approved pilot protocol. These are engineering hypotheses, not benchmark results.
4. Keep independent from-scratch 10M-100M research as a separate optional track. Do not combine with Mini-Kuzai.

##### **`REVIEW AND EXECUTION GATES`**

- Obtain explicit baseline selection approval, then pin exact upstream model and tokenizer revision, verify release license and file manifests, and record immutable SHA-256 evidence before any approved download.
- Separately authorize ML dependency selection and qualification in the existing dedicated venv; verify Python, driver, supported CUDA wheel and GPU architecture compatibility without changing system or production services.
- Obtain live read-only GPU memory/usage evidence; preserve the reserve and existing inference workload. Stop if resources are inadequate.
- Establish independent data provenance, licensing, fixed TRAIN/VALIDATION/evaluation splits, reproducibility, checkpoint and resource budgets, abort conditions and evaluation metrics before any separately approved pilot.
- GitHub Actions remains CPU-only. Existing CI currently verifies STEP 02A fixture tests; a successful CI run is a regression proof only and must not be relabeled as a finalized STEP 02B GOGIT report.

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2026`**
