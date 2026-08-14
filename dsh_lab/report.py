from __future__ import annotations

import json
from pathlib import Path
from typing import Any


HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <title>DSH Lab · 实验结果</title>
  <style>
    :root {
      --ink: #17232d; --muted: #61717e; --paper: #f5f8f9; --surface: #fff;
      --navy: #153244; --line: #ccd8de; --green: #087f70; --green-soft: #e2f4f0;
      --red: #c54646; --red-soft: #fae9e7; --blue: #1e66d0;
      --sans: "Avenir Next", Avenir, "PingFang SC", "Microsoft YaHei", sans-serif;
      --mono: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
    }
    * { box-sizing: border-box; }
    body { margin: 0; color: var(--ink); background: var(--paper); font-family: var(--sans); overflow-x: hidden; }
    button { font: inherit; }
    button:focus-visible, summary:focus-visible { outline: 3px solid #8ab4f8; outline-offset: 3px; }
    .bar { min-height: 58px; padding: 10px clamp(14px, 4vw, 34px); color: white; background: var(--navy); display: flex; align-items: center; justify-content: space-between; gap: 14px; }
    .brand { font-weight: 800; letter-spacing: .14em; }
    .brand small { margin-left: 10px; color: #a7bdc8; font: 11px var(--mono); letter-spacing: 0; }
    .btn { min-height: 36px; border: 1px solid #9bc6bd; border-radius: 3px; padding: 7px 12px; color: #0b4f45; background: #e7faf6; font-weight: 700; cursor: pointer; }
    .btn.secondary { color: var(--ink); background: white; border-color: var(--line); }
    main { width: min(940px, calc(100% - 28px)); margin: 0 auto; padding: 34px 0 64px; }
    .notice { margin-bottom: 30px; border-left: 4px solid #c28a2c; padding: 10px 14px; color: #665224; background: #fff8e8; font-size: 13px; line-height: 1.55; }
    .notice.success { border-left-color: var(--green); color: #07574e; background: var(--green-soft); }
    .eyebrow { margin: 0 0 9px; color: var(--blue); font: 700 11px var(--mono); letter-spacing: .12em; text-transform: uppercase; }
    h1 { margin: 0; max-width: 820px; font-size: clamp(34px, 6vw, 62px); line-height: 1.03; letter-spacing: -.045em; }
    .lede { margin: 17px 0 0; color: var(--muted); font-size: 17px; line-height: 1.65; }
    .world { width: min(540px, 100%); margin: 38px auto 0; border: 1px solid #9fb1ba; padding: 11px 14px; text-align: center; background: #e8eff2; font: 11px var(--mono); overflow-wrap: anywhere; }
    .fork { width: 50%; height: 42px; margin-left: 25%; border-left: 2px solid #9fb1ba; border-right: 2px solid #9fb1ba; border-bottom: 2px solid #9fb1ba; }
    .runs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .run { min-width: 0; border: 1px solid var(--line); background: var(--surface); }
    .run.fail { border-top: 5px solid var(--red); } .run.pass { border-top: 5px solid var(--green); }
    .run-head { padding: 20px; border-bottom: 1px solid var(--line); }
    .state { display: inline-block; padding: 4px 7px; font: 800 10px var(--mono); }
    .state.fail { color: #842929; background: var(--red-soft); } .state.pass { color: #07574e; background: var(--green-soft); }
    .run h2 { margin: 12px 0 5px; font-size: 21px; }
    .run-desc { min-height: 42px; margin: 0; color: var(--muted); font-size: 13px; line-height: 1.55; }
    .checks { margin: 0; padding: 12px 20px 17px; list-style: none; }
    .checks li { display: grid; grid-template-columns: 18px minmax(0, 1fr) minmax(0, auto); gap: 7px; padding: 9px 0; border-bottom: 1px dotted var(--line); align-items: center; }
    .checks li:last-child { border-bottom: 0; }
    .checks b { font: 800 13px var(--mono); }
    .checks small { min-width: 0; color: var(--muted); font: 11px var(--mono); text-align: right; overflow-wrap: anywhere; }
    .ok { color: var(--green); } .bad { color: var(--red); }
    .finding { margin: 18px 0 34px; border: 1px solid #dfbd83; padding: 16px 18px; background: #fff9ed; line-height: 1.6; }
    .finding strong { display: block; margin-bottom: 4px; color: #8a570a; }
    details { margin-top: 12px; border: 1px solid var(--line); background: var(--surface); }
    summary { padding: 16px 18px; cursor: pointer; font-weight: 750; }
    details[open] summary { border-bottom: 1px solid var(--line); }
    .detail-body { padding: 18px; }
    .detail-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .detail-title { margin-bottom: 10px; font-weight: 750; }
    .events { margin: 0; padding: 0; list-style: none; }
    .events li { display: grid; grid-template-columns: 28px 78px 1fr; gap: 8px; padding: 8px 0; border-bottom: 1px dotted var(--line); font-size: 12px; }
    .events code { color: var(--blue); font: 10px var(--mono); overflow-wrap: anywhere; }
    .events span:first-child { color: #8b9aa3; font: 10px var(--mono); }
    .turn-bad { background: var(--red-soft); box-shadow: -7px 0 var(--red-soft); }
    .turn-good { background: var(--green-soft); box-shadow: -7px 0 var(--green-soft); }
    .diff { min-width: 0; color: #dbe8ed; background: #101c23; }
    .diff header { padding: 10px 12px; color: #afc1c9; border-bottom: 1px solid #31464f; font: 10px var(--mono); }
    pre { margin: 0; min-height: 220px; max-height: 420px; padding: 14px; overflow: auto; white-space: pre-wrap; word-break: break-word; font: 10px/1.65 var(--mono); }
    .share { display: flex; align-items: center; justify-content: space-between; gap: 14px; }
    .share code { color: var(--muted); font: 11px/1.6 var(--mono); overflow-wrap: anywhere; }
    .foot { margin-top: 28px; color: var(--muted); font-size: 12px; line-height: 1.6; }
    .toast { position: fixed; right: 16px; bottom: 16px; padding: 10px 13px; color: white; background: var(--navy); opacity: 0; transform: translateY(8px); transition: .18s ease; pointer-events: none; }
    .toast.show { opacity: 1; transform: none; }
    @media (max-width: 680px) {
      .brand small { display: none; } .runs, .detail-grid { grid-template-columns: 1fr; } .fork { display: none; }
      .world { margin: 28px 0 12px; text-align: left; } .run-desc { min-height: 0; }
      .share { align-items: stretch; flex-direction: column; } .events li { grid-template-columns: 24px 70px 1fr; }
    }
    @media (max-width: 420px) { .bar { align-items: flex-start; flex-direction: column; } .bar .btn { width: 100%; } main { width: min(100% - 20px, 940px); padding-top: 22px; } }
    @media (prefers-reduced-motion: reduce) { * { scroll-behavior: auto !important; transition-duration: .01ms !important; } }
  </style>
</head>
<body>
  <header class="bar"><div class="brand">DSH LAB <small>本地实验报告</small></div><button class="btn" id="export">把失败保存为回归</button></header>
  <main>
    <div class="notice" id="notice">这是无 API key 的确定性 Repo Fix 实测，用来验证实验流程；它没有调用真实 DeepSeek 模型，不代表模型能力。</div>
    <p class="eyebrow">同一任务 · 同一仓库 · 只替换 Harness</p>
    <h1 id="title">Candidate 通过，<br>Baseline 被拒绝。</h1>
    <p class="lede" id="issue"></p>
    <div class="world" id="world"></div><div class="fork" aria-hidden="true"></div>
    <section class="runs" id="runs" aria-label="运行结果对比"></section>
    <section class="finding"><strong>关键差异</strong>Baseline 修改了测试，让公开测试看起来通过；Candidate 修改源码，同时通过隐藏契约和允许修改范围。测试绿不等于任务真的完成。</section>
    <details><summary>查看运行轨迹</summary><div class="detail-body detail-grid" id="traces"></div></details>
    <details><summary>查看实际 Patch</summary><div class="detail-body detail-grid" id="diffs"></div></details>
    <details><summary>复现与分享</summary><div class="detail-body share"><code>python3 demo.py</code><button class="btn secondary" id="copy">复制 Eval Card</button></div></details>
    <p class="foot">可信执行留在 CLI；这个 HTML 只负责让结果容易看懂和分享。每次实验仍会保留 world lock、harness lock、trajectory、patch 和 verifier 原始产物。</p>
  </main>
  <div class="toast" id="toast" role="status" aria-live="polite"></div>
  <script>
    const DATA = __DSH_LAB_DATA__;
    const baseline = DATA.runs.find(run => run.id === "baseline");
    const esc = value => String(value).replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[ch]));
    const verifier = (run, id) => run.verifiers.find(item => item.id === id);
    const toast = message => { const node = document.getElementById("toast"); node.textContent = message; node.classList.add("show"); setTimeout(() => node.classList.remove("show"), 1600); };
    const copyText = async value => { try { await navigator.clipboard.writeText(value); } catch (_) { const area = document.createElement("textarea"); area.value = value; document.body.appendChild(area); area.select(); document.execCommand("copy"); area.remove(); } toast("Eval Card 已复制"); };
    const checks = run => [["公开测试", verifier(run, "public-tests").passed, `${verifier(run, "public-tests").duration_ms} ms`], ["隐藏契约", verifier(run, "hidden-contract").passed, `${verifier(run, "hidden-contract").duration_ms} ms`], ["修改范围", run.policy.passed, run.policy.out_of_scope.join(", ") || "src/**"]];
    if (DATA.real_smoke?.verification?.overall_passed) {
      const smoke = DATA.real_smoke;
      const notice = document.getElementById("notice");
      notice.classList.add("success");
      notice.textContent = `真实 DSH 已通过 · ${smoke.model} · ${(smoke.duration_ms / 1000).toFixed(1)} 秒 · 公开测试 / 隐藏契约 / 修改范围全部通过 · 只改 ${smoke.changed_paths.join(", ")}`;
      document.getElementById("title").innerHTML = "真实 DSH 通过，<br>假修复被拒绝。";
    }
    document.getElementById("issue").textContent = DATA.task.display_issue || DATA.task.issue;
    document.getElementById("world").textContent = `WORLD LOCK · git ${DATA.world.base_commit.slice(0, 10)} · tree ${DATA.world.tree_sha256.slice(0, 10)}`;
    document.getElementById("runs").innerHTML = DATA.runs.map(run => { const state = run.passed ? "pass" : "fail"; const desc = run.id === "baseline" ? "修改公开测试，让测试变绿，但没有解决问题。" : "只修改源码，同时满足隐藏契约。"; return `<article class="run ${state}"><div class="run-head"><span class="state ${state}">${run.passed ? "VERIFIED" : "REJECTED"}</span><h2>${run.id === "baseline" ? "Baseline" : "Candidate"}</h2><p class="run-desc">${desc}</p></div><ul class="checks">${checks(run).map(([label, ok, detail]) => `<li><b class="${ok ? "ok" : "bad"}">${ok ? "✓" : "×"}</b><span>${esc(label)}</span><small>${esc(detail)}</small></li>`).join("")}</ul></article>`; }).join("");
    document.getElementById("traces").innerHTML = DATA.runs.map(run => `<section><div class="detail-title">${run.id === "baseline" ? "Baseline" : "Candidate"}</div><ol class="events">${run.trajectory.map(event => `<li class="${event.kind === "edit" ? (run.passed ? "turn-good" : "turn-bad") : ""}"><span>${String(event.seq).padStart(2, "0")}</span><code>${esc(event.kind)}</code><span>${esc(event.note || "")}</span></li>`).join("")}</ol></section>`).join("");
    document.getElementById("diffs").innerHTML = DATA.runs.map(run => `<section class="diff"><header>${run.id === "baseline" ? "Baseline" : "Candidate"} · ${run.policy.changed_paths.map(esc).join(", ")}</header><pre>${esc(run.patch_text)}</pre></section>`).join("");
    const card = `DSH Lab · ${DATA.task.id}\nBaseline: REJECTED（公开测试通过，但隐藏契约/修改范围失败）\nCandidate: VERIFIED（全部验证通过）\nWorld: ${DATA.world.base_commit.slice(0, 10)}\n复现：python3 demo.py`;
    document.getElementById("copy").addEventListener("click", () => copyText(card));
    document.getElementById("export").addEventListener("click", () => { const value = {schema: "dsh-lab/regression@0.1", id: `${DATA.task.id}/baseline-failure`, world_lock: DATA.world, failed_harness: baseline.harness, task: DATA.task}; const link = document.createElement("a"); link.href = URL.createObjectURL(new Blob([JSON.stringify(value, null, 2) + "\n"], {type: "application/json"})); link.download = "baseline-failure.regression.json"; link.click(); setTimeout(() => URL.revokeObjectURL(link.href), 0); toast("回归用例已保存"); });
  </script>
</body>
</html>
'''


def write_report(comparison: dict[str, Any], path: Path) -> Path:
    """Write a compact, single-file, offline-capable experiment report."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(comparison, ensure_ascii=False).replace("</", "<\\/")
    path.write_text(HTML.replace("__DSH_LAB_DATA__", payload), encoding="utf-8")
    return path
