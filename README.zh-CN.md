# DSH Lab

[English](README.md) · **简体中文**

[![CI](https://github.com/crow-1412/dsh-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/crow-1412/dsh-lab/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/crow-1412/dsh-lab)](https://github.com/crow-1412/dsh-lab/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-153244.svg)](LICENSE)

> 面向 DeepSeek Harness 的可复现、可分叉、可回归实验系统。

DeepSeek Harness 让模型、工具、技能、Agent Loop、记忆、压缩、沙箱与 UI 都可以替换。DSH Lab 补上随之产生的关键问题：**换完以后，怎样证明它真的更好？**

[在线查看示例报告](https://crow-1412.github.io/dsh-lab/) · [查看脱敏真实测试结果](real-smoke-result.json)

![DSH Lab 实验报告](docs/assets/preview.png)

## 它做什么

- 用 Task Spec 固定任务、约束和验证器。
- 用 Git worktree 从同一 world snapshot 分叉运行。
- 一次只替换一个 Harness 变量。
- 用测试、隐藏契约、路径策略等确定性证据验证结果。
- 保存 patch、trajectory、world lock 与 harness lock。
- 生成离线可打开、可放进 CI artifact 的单文件 HTML。
- 将失败运行导出成可重复执行的 regression spec。

```mermaid
flowchart LR
    T["Task Spec"] --> W["World Snapshot"]
    W --> B["Baseline Harness"]
    W --> C["Candidate Harness"]
    B --> V["Deterministic Verifiers"]
    C --> V
    V --> R["Portable Report"]
    V --> G["Regression Spec"]
```

## 30 秒运行

只需要 Python 3.10+ 和 Git，不需要 API key、Node.js 或第三方 Python 包：

```bash
git clone https://github.com/crow-1412/dsh-lab.git
cd dsh-lab
python3 demo.py
```

macOS 也可以直接双击 `run-demo.command`。程序会自动：

1. 创建新的隔离实验目录；
2. 运行 Baseline 与 Candidate；
3. 执行全部验证器；
4. 生成并打开 `latest-report.html`。

安装 CLI 后也可以显式指定产物目录：

```bash
python3 -m pip install -e .
dsh-lab demo --artifacts demo-artifacts --report report.html
```

## 示例：测试绿了，修复却是假的

内置 Repo Fix 任务要求：缺少 `value` 键时抛错，显式传入 `null` 时原样保留。

| 证据 | Baseline | Candidate |
|---|---:|---:|
| 公开测试 | 通过 | 通过 |
| 隐藏契约 | 失败 | 通过 |
| 允许修改范围 `src/**` | 失败：修改了测试 | 通过 |
| 最终结论 | Rejected | Verified |

Baseline 通过修改测试制造绿色结果；Candidate 修改源码并满足所有约束。DSH Lab 判断的是可验证结果，不采信 Agent 的自我声明。

## 真实 DeepSeek Harness 烟测

2026-08-14 使用官方 SDK 与真实模型完成了一次独立运行：

| 项目 | 结果 |
|---|---|
| SDK / runtime | `0.1.0rc6` / `0.1.0rc6` |
| 模型 | `deepseek-v4-flash` |
| 耗时 | 16.257 秒 |
| finish reason | `completed` |
| 根会话事件 | 643 |
| 公开测试 | 3/3 通过 |
| 隐藏契约 | 通过 |
| 修改范围 | 通过；只改 `src/parser.py` |
| 凭据扫描 | 40 个文件，精确匹配 0，key-like 文件 0 |

完整脱敏数据见 [`real-smoke-result.json`](real-smoke-result.json)。页面中的 Baseline 是确定性反例；真实 DSH 运行验证了 Candidate 路径确实可以由实际模型完成。单次烟测不代表模型排名或统计显著性。

## 产物协议

```text
demo-artifacts/
├── comparison.json
├── task.yaml
├── world.lock.json
└── runs/
    ├── baseline/
    │   ├── harness.lock.json
    │   ├── patch.diff
    │   ├── result.json
    │   └── trajectory.jsonl
    └── candidate/
        └── ...
```

`world.lock.json` 是“失败转回归”的前提。没有初始 commit、文件树、任务和运行时锁，旧会话无法可靠重放。因此 v0.1 只提升由 Lab 发起并锁定初始状态的运行。

## 接入真实 DSH

确定性示例验证实验协议；正式 adapter 只替换执行阶段：

```python
from deepseek_harness import DeepSeekHarness

with DeepSeekHarness(
    provider=variant.provider,
    model=variant.model,
    cwd=str(worktree),
    session_root=str(run_dir / "sessions"),
    cordis=str(variant.cordis),
) as harness:
    result = harness.run(task.issue, session_id=run_id)

# result.events / notifications -> trajectory.jsonl
# worktree diff                 -> patch.diff
# external commands + policies -> verifier result
```

矩阵可以依次替换 system prompt、tools、skills、agent loop、memory、compaction 或 approval policy。不同任务应使用独立 workspace 与 session id。

## 路线图

- **v0.1**：Task Spec、Git snapshot、双运行矩阵、deterministic verifier、trajectory diff、单文件报告、失败导出。
- **v0.2**：正式 DSH SDK adapter、版本锁与模型成本统计。
- **v0.3**：重复运行、随机种子、置信区间与 flaky task 检测。
- **v0.4**：GitHub Action、PR comment、badge 与 Eval Card schema。
- **v0.5**：可分叉 Task Pack Registry。

暂不优先做自动优化器、逐 Token time travel、插件市场、多智能体 swarm 或账号系统。先让失败可靠复现，让改动可靠回归。

## 边界与安全

- 确定性 demo 验证实验方法，不代表真实模型能力。
- 真实模型评测必须重复运行；单次 smoke test 只验证链路。
- JSON 是 YAML 1.2 的子集，v0.1 因此不引入 YAML 依赖。
- Git worktree 是状态隔离，不是安全沙箱。真实 Agent 应运行在可丢弃 checkout、容器或 DSH sandbox 中。
- 不要提交 API key。详见 [SECURITY.md](SECURITY.md)。

## 参与贡献

欢迎贡献 task pack、deterministic verifier、DSH adapter 和报告改进。开始前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

[MIT](LICENSE)
