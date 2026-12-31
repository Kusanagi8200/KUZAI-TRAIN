#### **`KUZAI-TRAIN - STEP 02A / TRAINING STRATEGY FEASIBILITY`**

##### **`SCOPE AND VERIFIED INPUTS`**

Planning only. STEP 01F is closed. Use the immutable [01C inventory](../../reports/assistant-results/history/KUZAI-TRAIN-01C-READONLY-INVENTORY-001.json) and [01F closure](../../reports/assistant-results/history/KUZAI-TRAIN-01F-FINAL-AUDIT-001.json); FHC2 is an i9-13900H (14 cores / 20 threads), 31,776 MiB RAM, 830 GiB free disk at inventory, Ubuntu 24.04, Python 3.12.3 in its own venv and NVIDIA GeForce RTX 5060 Laptop GPU (0x2D1910DE). Total VRAM: 8,151 MiB. Free VRAM at inventory: 1,667 MiB, not a current measurement. Existing inference and other services must be preserved. PyTorch is not installed in the dedicated venv at closure. The driver reports 580.178.04 and nvcc 13.2.86; installed toolkit does not prove that a training library is compatible.

##### **`METHODS AND TRADE-OFFS`**

| Approach | What is updated | Advantages | Limits / direction |
| --- | --- | --- | --- |
| From scratch | All weights initialized anew | Full control of architecture and tokenizer | Requires more data and compute; small 10M-100M educational candidates only, separate from Mini-Kuzai |
| Full fine-tuning | All pretrained weights | Maximum flexibility | Conventional mixed-precision AdamW state exceeds physical VRAM at 500M and above under the modeled assumptions |
| LoRA | Low-rank trainable adapters; base frozen | Compact trainable state; simple comparison baseline | Activations and base weights remain; first evaluate 100M-500M candidates |
| QLoRA | Adapters over a 4-bit frozen base | Lower base weight memory; candidate for larger models | Quantization overhead, compatible kernels and extra activations; evaluate 0.5B-1B only after qualifying software and live memory |

##### **`DETERMINISTIC MEMORY SCREENING - MIB`**

Each parameter scale is hypothetical, not a selected or downloaded model. Mixed precision conventional AdamW assumes 18 bytes per parameter (6 weights + 8 optimizer state + 4 gradients); both from scratch and full fine-tuning share this estimate for stored tensors. LoRA base BF16/FP16 uses 2 bytes/parameter and QLoRA ideal packed 4-bit base uses 0.5 bytes/parameter. All estimates round up to the nearest MiB (1 MiB = 1,048,576 bytes).

| Parameters | Full AdamW stored tensors | LoRA 16-bit base only | QLoRA ideal 4-bit base only |
| --- | ---: | ---: | ---: |
| 10M | 172 | 20 | 5 |
| 100M | 1,717 | 191 | 48 |
| 500M | 8,584 | 954 | 239 |
| 1B | 17,167 | 1,908 | 477 |
| 3B | 51,499 | 5,723 | 1,431 |
| 7B | 120,163 | 13,352 | 3,338 |
| 8B | 137,330 | 15,259 | 3,815 |

These are incomplete static estimates, not measured peaks or universal lower bounds for every optimizer/implementation. LoRA/QLoRA omit adapters, optimizer, gradients, nonquantized modules, quantization metadata and dequantization buffers. All columns omit activations, sequence/batch-dependent tensors, framework/context, workspace and temporary allocations. An estimate below total VRAM does not establish feasibility. The 1,024 MiB planning reserve is a conservative proposed minimum, not a runtime guarantee: total less reserve = 7,127 MiB; historical free less reserve = 643 MiB. Even a raw-weight fit under 643 MiB is not authorization. 7B/8B QLoRA is deferred; CPU offload and checkpointing are possible research options, not proven solutions.

##### **`RECOMMENDED BASELINE AND GATES`**

- Primary candidate: small pretrained 100M-500M parameter model, ordinary LoRA as the simplest adapter baseline. A 0.5B-1B QLoRA comparison is secondary, contingent on the verified software stack and sufficient live VRAM.
- From scratch: optional architecture/control experiment in the 10M-100M range, independent of Mini-Kuzai. Full conventional fine-tuning above 500M is excluded from the initial local scope; alternative optimizers/offloading are not modeled.
- STEP 02B proposal: review candidate model provenance/license, tokenizer, architecture, expected sequence lengths (e.g. 128-512), adapter target modules/rank, microbatch 1 and controlled gradient accumulation. Freeze no choice until explicit review.
- Later separate authorization: select pinned PyTorch/CUDA and, if required, PEFT/bitsandbytes versions supporting the GPU architecture, qualify isolated runtime and live available memory without disturbing services. PyTorch 2.7 documented Blackwell support with CUDA 12.8 wheels; this is evidence of support history, not a version recommendation. NVIDIA CUDA minor compatibility is subject to driver/features/compiled kernels; exact package qualification is mandatory.
- Before any future pilot: establish dataset provenance/license and isolated splits, measured memory headroom, compute/time/energy and checkpoint budget, bounded stop conditions, deterministic seeds, evaluation and rollback. No training execution authorized by this study.

##### **`PRIMARY REFERENCES`**

- [Hugging Face - GPU memory anatomy](https://huggingface.co/docs/transformers/main/model_memory_anatomy): conventional stored-tensor memory components and variable activations.
- [LoRA paper](https://arxiv.org/abs/2106.09685): low-rank adapters on frozen pretrained weights.
- [QLoRA paper](https://arxiv.org/abs/2305.14314): 4-bit quantized base, NF4, double quantization and paged optimizers.
- [Hugging Face - bitsandbytes](https://huggingface.co/docs/transformers/v4.50.0/quantization/bitsandbytes): 4-bit adapter training and NF4.
- [PyTorch 2.7 release](https://pytorch.org/blog/pytorch-2.7/): historical Blackwell support.
- [NVIDIA - CUDA minor version compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/latest/minor-version-compatibility.html): driver family compatibility and limitations.

##### **`GOGIT VALIDATION`**

GitHub-hosted CPU, standard-library calculations, no dependency install, model or dataset download, GPU allocation, training, BLIND access or service restart. The GOGIT report binds historical evidence and study source by SHA-256. STEP 02A PASS verifies the study calculation and technical tests only, not runtime feasibility or scientific results.

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2027`**
