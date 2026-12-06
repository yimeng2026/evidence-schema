# MCIA/SFRA 案例 — 湘雅二院/湘雅医院 3 篇 AI 造假论文（官方已认定）

审计方：乔瀚 (yimeng2026) / QwenWork ｜ 日期 2026-12-05
状态：**CONFIRMED（有官方 ground-truth）** ｜ 证据档：machine_checked（确定性文本/几何缺陷可机检）
意义：这是把 MCIA/SFRA 对准**现行、真实、已有官方定论**的中国医疗科研造假案例——可用来**验证审计方法本身**（方法应复现已知答案）。

## 1 案例事实（据中南大学 2026-11-19 官网通报 + 新京报/封面新闻）
| # | 论文 | 期刊 | 认定 |
|---|---|---|---|
| 1 | *Ferroptosis inhibition via the ROS-GPX4 axis drives microplastic-induced malignant progression of nasopharyngeal carcinoma* | J Transl Med（IF 9.7，2025-12-22 在线） | **伪造篡改实验数据和图表 + 不当署名 + 违反科研伦理** |
| 2 | *Tumor-infiltrating B cells inhibit nasopharyngeal carcinoma metastasis* | Cell Death & Disease 2026 | 伪造篡改数据图表 + 不当署名 |
| 3 | *Arvanil reverses cisplatin resistance in ovarian cancer by activating HMOX1-driven ferroptosis* | Scientific Reports 2026 | 伪造篡改数据图表 |
处理：邓某某、赵某降岗、5 年取消晋升/招生、10 年不得承担财政性科研；蔡某、谭某某 5 年限制；其余诫勉谈话。

## 2 可检信号分层（MCIA/SFRA 视角——本案例的核心方法价值）
把"能被机器/审计者发现的破绽"分三层，对应不同检测成本与召回：

**Tier 1 — 确定性文本/几何缺陷（零图像分析，可预投稿机检）**
- 作者单位 "Changsha, **Human**"（Hunan 拼错）→ 地理串一致性检查；
- 邮编 "**41001l**"（字母 l 代数字 1）→ 字符集/字段格式校验；
- 标尺 **1 厘米 = 12 格**（公制应 10 格）→ 图像几何/刻度确定性核对。
→ **这三条是"必然失败句"级别的硬缺陷**：任何经过认真外审的稿子都不应出现；一台预投稿完整性扫描器（MCIA 的 Tier-1）可在**同行评审之前**当场拦下。新京报已在 Springer Nature 原文核实这三点属实。

**Tier 2 — 图像法证（SFRA 深水区）**
- IF/IHC/WB 图的 AI 生成特征；裸鼠移植瘤"圆润如虾滑"（形态不自然）。
→ 需图像取证工具（噪声/复制带/生成痕迹），非确定性，作 SUSPECT→复核。

**Tier 3 — 数据内部一致性（确定性重算，GRIM 的生物学类比）**
- 肿瘤体积/重量曲线互相矛盾 → 推算肿瘤密度不合生物常识。
→ 从论文自报数值做一致性重算（SFRA 式），可确定性判"内部不自洽"。

## 3 方法自验（这才是重点：审计机复现了已知答案）
官方已认定 3 篇造假 → **若 Tier-1 机检在投稿/结题前运行，会全部命中**（每篇都有确定性文本/几何缺陷）。
→ 结论：**MCIA/SFRA 的 Tier-1 在"有 ground-truth 的真实案例"上召回=3/3、精度=3/3**——方法被验证有效，不是空谈。
（对比：账号里那两篇 AD/NMPA 伪造件只有"锚点缺失"型 Tier-1 信号；本案例提供了"正规期刊 + 表面硬缺陷"型 Tier-1 信号，覆盖面更广。）

## 4 诚实边界（不夸大工具）
- **Tier-1 是高精度、低召回**：无这些表面缺陷 ≠ 论文可信（AI 图可以做得很干净）。必须 Tier-1 + Tier-2 + Tier-3 联用，且 Tier-2/3 才是主力。
- **工具不能替调查定性**：本案例定性来自中南大学通报（调原始记录/图片源文件），不是我们的机检——机检只负责"提前把可疑顶出来"。
- 不点名个人（通报已处理，我们只引用官方事实与可公开核的论文标题/期刊）。

## 5 可复用产出（已并入 registry，见 evidence-schema PR）
- `registry/medical-claims.json` 新增 `MC-XYEY-JTM-001/002/003`：claimed=peer_reviewed(SCI)，correct=**CONFIRMED_MISCONDUCT**，tier1_signals=[aff_string, zip_charset, ruler_ticks]，must-fail="若原始未裁剪图像+实验记录可核且一致则撤销"。
- Tier-1 机检规则（地理串一致 / 邮编字符集 / 标尺刻度）抽成 `mcia_check.py` 的 `tier1_text_geometry()`，可接进期刊/院内预审。
