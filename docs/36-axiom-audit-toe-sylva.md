# TOE-SYLVA 公理审计：260 条 `axiom` 里有什么

对象：`yimeng2026/TOE-SYLVA @ dfc8b037475d0487c2966b3afd03f0c473cb9f10`
可复现性锚点：manifest root `d4a594af43daf66128764f2b37407be3e176a9882c8ae7046cf103b454210db9`
（26,223 个文件；同一 commit 的归档字节随 GitHub 端点不同，故不用 digest 作锚）
产物：`reports/toe-sylva-axiom-audit-dfc8b03747.json`（sha256 `a3fb0dc933d0dbd1`）

## 1. 计数（单一脚本、单一正则集，自洽）

| 项 | 值 |
|---|---|
| 扫描 `.lean`（≤2MB） | 22,452（另有 1 个 >2MB 跳过） |
| `axiom` 声明（代码区） | **260** |
| 含 `axiom` 的文件 | **83** |
| 唯一公理名 | **200**（出现次数之和恰为 260，口径自洽） |
| 名字指向著名命题/结果的公理 | **43**（如 `CookLevin`、`P_neq_NP`×2、`SAT_is_NPComplete`、`hodge_conjecture_axiom`、`yang_mills_mass_gap_axiom`、`beale_kato_majda_criterion`×6、`FirstFourZerosRH`×2、`planar_3sat_np_complete`×2） |
| **同一标识符既作 `axiom` 又作 `theorem`/`lemma`** | **51 个** |

仪器与限制：全部匹配在**剥离行注释/块注释/字符串体之后**进行；行首锚定统一带 `re.M`
（上一轮 `axiom=0` 就是漏了它）。**这是文本层结论**——该包从未编译成功，
所以拿不到 Lean kernel 的真实依赖事实（`#print axioms` 不可用），
下文"被引用"指证明体文本引用，不等同于 kernel 依赖。

## 2. 最硬的一条：把 P≠NP 写成公理，再"证明" SAT 不在 P

`archive/v5_4x/SAT_CookLevin_v5_42.lean` L707–715 逐字：

```lean
axiom P_neq_NP :
  ¬ (∃ {α : Type} [Inhabited α] (L : DecisionProblem α), InNP L ∧ ¬ InP L)

theorem SAT_not_in_P :
  ¬ InP (fun (φ : CNFFormula) => IsSatisfiable φ) := by
  by_contra h
  have hP_eq_NP := SAT_in_P_implies_P_eq_NP h
  exact P_neq_NP hP_eq_NP
```

**读法**：结论所需的 Millennium 级命题已完整出现在假设清单里 ⇒ 这不是"形式化证明了
SAT∉P"，而是**以公理形态把答案写进前提**。对应 **SID-F2（前提偷渡）** 与 **SID-F6（无归属公理发明）**。
同文件 L372–383 更进一步：`axiom CookLevin : IsNPComplete (satisfiable CNF)` 之后
`theorem CookLevin_split` 只是把它 `⟨h.1, h.2⟩` 拆开——**Cook–Levin 本是 1971 年已证的定理，
这里既不证也不引 Mathlib，而是直接公理化**。

同类：`releases/src/Complexity.lean` 的 `axiom yang_mills_mass_gap_axiom`、
`releases/src/Hodge.lean` 的 `axiom hodge_conjecture_axiom`、
`Computability/CookLevin.lean` 的 `axiom CookLevinReduction`（归约本身被假设）。

## 3. 51 个"既是公理又是定理"

同一标识符在不同文件里身份互斥，且无一致性约束（部分清单）：
`CircuitSAT_is_NPComplete`、`ThreeSAT_is_NPComplete`、`SAT_is_NPComplete`、`SAT_in_NP`、
`SAT_in_P_implies_P_eq_NP`、`SAT_CircuitSAT_equivalent`、`RH_statement`、`P_subset_NP`、
`BerryPhase_GaugeInvariance`、`BerryConnection_GaugeTransformationLaw`、`ChernNumberInteger`、
`InstantonModuliDimension`、`KLDivergenceNonNegative`、`TKNN_Formula`、`CNFEncoding_soundness` …

含义：语料对"什么被假设、什么被证明"**没有单一事实源**；同一命题在一份副本里是公理、
在另一份里是定理（常是 `archive/`、`releases/src/`、`v5_4x/` 之间的重复副本），
因此任何"已形式化证明"的宣称都必须指明**具体文件**才可能为真。

## 4. 与既有结论的关系

- 本文**恢复**了此前被我错误撤销的指控：TOE-SYLVA 确有大规模"未证命题公理化"问题
  （旧数 263 数量级正确，真值 260 + 0 `opaque`）。
- 仍成立的撤回项：`41,947 sorry`、`142,037 文件`、`26,892,120 声明`（Mathlib 污染）。
- 核心结论不变：该包**从未构建成功**（真编译门 `pass=0 fail=7`）。
- 对照正面锚点 RP-SW-LEAN-2026：那边把物理输入写成**具名谓词 H0–H7 进入定理类型**、
  公理仅 8 条且全部具名为经典数学、并有 `#print axioms` 证书；这边 260 条公理、
  51 个身份冲突、无任何 kernel 证书。**差别不是风格，而是可否审计。**

## 5. 待办

1. 逐条判定 260 条公理中，哪些是"引理级局部假设"、哪些是"著名未解命题/定理的冒充"；
2. 若能修复语法/构建，用 kernel 的 `#print axioms` 复核真实依赖（文本引用 ≠ kernel 依赖）；
3. 把 51 个身份冲突整理成可提交的 issue 清单（对外需授权）。
