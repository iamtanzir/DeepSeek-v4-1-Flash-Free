# Mac Cluster — Role-Based + Distributed Inference

Verified from Apple Machine Learning Research (15 Oct 2026):
https://machinelearning.apple.com/research/mlx-distributed-inference

## Two different kinds of "cluster"

| Mode | What it means | RAM behavior | Compute behavior |
|---|---|---|---|
| **Role-based dispatch** (recommended here) | Each Mac runs its own models; router sends each task to the right node | RAM pools stay separate; total usable memory = sum of installed RAM, but one model must fit on one node | Throughput adds for independent tasks running at the same time |
| **Single-model parallel inference** (MLX distributed) | One model is split across Macs (tensor or pipeline parallel) | Model shards are spread across nodes; effective capacity grows | Adds for one request, but limited by interconnect and parallel scheme |

Apple's reference numbers for a single model (Muse Spark Open 816B active 42B, NVFP4):
- 1 Mac Studio M5 Ultra: does not fit alone (~493 GB weights + KV cache)
- 2 M5 Ultra, pipeline parallel: 15.74 tok/s
- 2 M5 Ultra, tensor parallel: 24.99 tok/s
- 4 M5 Ultra, tensor parallel: 36.73 tok/s
Requirements: macOS 26.2 RDMA over Thunderbolt 5, MLX 0.30.1+ (`jaccl`),
`mlx.launch --hostfile hostfile.json --backend jaccl`. Apple used a Thunderbolt
mesh with two cables per link. Bottleneck is interconnect, not just RAM.

## Maximum number of Macs

- Apple has published a working **4-Mac Studio** tensor-parallel cluster.
- Software does not publish a fixed hard cap, but going beyond 4 needs a very
  low-latency network and gives diminishing returns. Practical target: **2–4 Macs**
  for one large model; more Macs are better used as role-based independent nodes.
- For role-based dispatch, you can add more nodes because they do not share one
  model; the limit is your router/scheduler and network.

## Your proposed 3-Mac role cluster

| Node | RAM | Models |
|---|---|---|
| `code-node` | 12 GB | `deepseek-coder:6.7b-instruct` |
| `vision-payload-node` | 32 GB | `qwen2.5-vl:7b`, `hidra-30b-a3b`, `wan2.2-ti2v-5b` (sequential) |
| `video-node` | 256 GB | `deepseek-v4.1-flash`, `deepseek-coder:33b`, `qwen3-coder:30b`, `lorea-30b`, video, etc. |

Use:
```bash
python multi-agent/router.py --profile mac-cluster-3 --task code
python multi-agent/router.py --profile mac-cluster-3 --task payload
python multi-agent/router.py --profile mac-cluster-3 --task vision --image
python multi-agent/router.py --profile mac-cluster-3 --task video
```

Each call prints `model`, `node`, and `endpoint`. The router also falls back
automatically when the preferred model is not available.

## Important limits

- Ollama/GGUF do not merge RAM into one pool by themselves.
- A 30B model cannot run on the 12 GB node; keep that node for 6–8B code models.
- HIDra 30B (~18 GB) and Wan 2.2 (~10 GB) should load sequentially on the 32 GB node.
- Tensor parallel needs similar memory per node; heterogeneous 12/32/256 nodes are
  best used with role-based dispatch, not as one tensor-parallel group.
- Video generation is memory-heavy; keep it on the 256 GB node.

## Legal
Use offensive payload capability only in authorized environments.
ICT Act 2006 / Cyber Security Act 2023 / DMCA apply.
Models © DeepSeek, Qwen, SAPSAN-SKLEP, Soaperloafidksum, Wan team.
Setup © Tanzir Ahmed — MIT.
