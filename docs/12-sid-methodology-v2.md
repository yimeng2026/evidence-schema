# SID v2 — 方法论升级：从"判定纪律"到"可复现研究规程"

版本 v2.0（2026‑12‑03）｜ 承接 v1.0（`SID_complete.md`）+ docs/09~11 三规则（降档不删除 / Circular‑Pending / 去自相关）｜ MIT ｜ 状态 Under Suspicion

> 本版新增 R4–R8 五条，来源不是凭空设计，而是**从本仓库已经自发做对的样例**（`toe-nullcone-pilot/map`、`room_temp_sc/critical_manifold`、`*-audit` 系列）**逆向提炼**——即"把实践里已经出现的纪律，升成明文规则"。这是对本仓库做"推而广之"，而非再造一个新框架。

---

## 0. 反思（先审自己，再审仓库）

这一路我自己违反过正在提炼的规则，据实列出：
- **违反 R6（自我否证优先）**：前半程我大量做拆仓/CI/门径工程，却回避"读内容、否证具体断言"——直到你点破才转。
- **违反 R7（可复现三件套）**：早期我说过"全线跑绿/已掌握"，那是**对自己工作的乐观总结**，非独立可复算证据；后来改为"逐条等 Validation Scripts 出结果再报"才对。
- **违反 R8（证据溯源）**：一开始引用 0.4501%、287K/119K 等数时口径混；后来都以 `git ls-files` / 脚本实测为准。
把作者自己放进判据，正是命题一"不能自证"的要求。

## 1. 从样例提炼的共性（现有 v1.0 未明文的）

| 样例 | 它做对了什么 | 归纳为 |
|---|---|---|
| `toe-nullcone-pilot`（6 件） | claim + verify.py + test.py + results.json + REPORT + RUN_LOG | **R7** |
| `toe-nullcone-map` | 每模块 analytic + grid + `*_VERIFICATION.md`，6 路独立 | **R5** |
| `critical_manifold/REVIEW.md:19` | 用自己的计算**反驳稿件"Necessity"**标题 | **R6** |
| `critical_manifold` §4 | 解析根 vs 网格 `grid_class_disagreements=0` | **R5** |
| `room-temp-*-audit/sources/*.pdf` | 结论前**下载真源论文**做逻辑↔证据映射 | **R8** |
| RT‑SC `README:3` | 顶部声明"探索性假说，非材料级预测" | **R4 + 降档** |

## 2. 新增规则 R4–R8（SID v2 核心）

**R4 条件图原则（condition-map）**：任何"必然 / 全域 / 万物"型 headline，必须重写为**"在哪些参数区域内成立"的条件图**，并给出区域外的反例；否则该 headline 判 Suspended。
> 判据句：「该结论是否存在使其失效的参数区？」答不出即未闭合。

**R5 双通道验证（dual-method）**：关键数值/结构须有**两条独立通道**（解析 vs 数值网格、主张 vs 源论文、Lean vs 手算），且**分歧数必须为 0** 并写入 `*_results.json`。

**R6 自我否证优先（counterexample-first）**：每个 pilot 必须**先拿自己的产物去打自己的 headline**（如 critical_manifold 打"Necessity"）。存活 → 升一档；失败 → 记 Reconciled/降档并留痕。审计者与作者同一人时，这是唯一可信的自检。

**R7 可复现六件套（the pilot shape）**：一个可信前沿断言 = 目录内**必须齐备**：`README`（含本体类标签）、`verify_*.py`、`test_*.py`、`*_results.json`（机器可读）、`REPORT.md`、`RUN_LOG.md`（真实退出码）。缺件 = 未完成。

**R8 证据溯源（provenance）**：凡引用外部结果，须**留存原始件**（下载的 PDF / 数据集 / commit 哈希），不接受"仅提作者年份"的占位引用。对应 v1.0 的 F1（虚构）根治。

## 3. 与 v1.0 的关系
v1.0 的三本体类、四命题、R1–R3（降档/Circular‑Pending/去自相关）全部保留。R4–R8 是**把 v1.0 的"判定"补成"规程"**——不只判对错，还给"怎样才算做完"。合并后 SID 有 R1–R8 八条操作规则 + 四命题。

## 4. 推而广之：仓库项目对照（本次实测筛选）

| 项目 | R4 | R5 | R6 | R7 | R8 | 综合 |
|---|:--:|:--:|:--:|:--:|:--:|---|
| `toe-nullcone-map` | ◐ | ✅ | ◐ | ✅ | ◐ | **最达标**（6 路双通道+机器可读） |
| `toe-nullcone-pilot` | ◐ | ◐ | ✗ | ✅ | ✗ | 形状达标，缺独立否证/溯源 |
| `room_temp_sc/critical_manifold` | ✅ | ✅ | ✅ | ✅ | ◐ | **RT‑SC 样板**，已自证否 Necessity |
| `room-temp-*-audit` / `physical-intuition-audit` | ◐ | ✗ | ◐ | ◐ | ✅ | 证据溯源强，缺数值双通道 |
| `surface-code-threshold` | ◐ | ◐ | ✗ | ◐ | ✅ | 有 verify/test，venv 已清 |
| `TOE-SYLVA framework/11·16·09` | ✗ | ✗ | ✗ | ✗ | ✗ | **最不达标**：手调拟合 + 散文越界（已在 PR 中降档） |
| `toe-k0-universal / critical / floquet`（重复基座） | ✗ | ✗ | ✗ | ✗ | ✗ | 510KB 单体复制，非 pilot |

## 5. 全面推进 = 按优先级补差，而非再开仓

诚实的"推进"顺序（每步都是窄、可核、不注水）：
1. **把 nullcone‑map / critical_manifold 当"金标准模板"**，写进 evidence‑schema `docs/12`，作为所有后续断言的目录形状规范。
2. **给"最不达标"的 framework/*.md 散文断言补 R6**：对 α、M_W、Λ、"统一定理"各跑一次"自我否证"（多数会自我降档，已由本次 PR 部分完成）。
3. **给 nullcone‑pilot / surface‑code 补 R5+R6+R8**：加一条独立否证 + 原始件溯源。
4. **清理重复基座**（k0/critical/floquet 的 510KB 复制），只保留满足 R7 六件套的净 pilot。
5. 每步产物落 `registry/incompleteness-breakpoints.json` 新行，走 PR + CI。

## 6. 边界与自我限制
- R4–R8 仍是**有限类型学**，受 v1.0 命题三约束：**不宣称穷尽**；出现无法归入 R1–R8 的失效，登记新行、不改旧判。
- SID v2 是**研究规程**（怎么做才算可核），不是**世界理论**；它对自己同样"Under Suspicion"。
