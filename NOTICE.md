# NOTICE

本仓库（`evidence-schema`）是规范与校验器仓库，不包含业务代码。

## 上游格式

本仓库的七套格式定义分别派生自以下仓库，版权归其各自作者所有：

| 上游 | 许可证 | 采用内容 |
|---|---|---|
| `yimeng2026/garden-ecosystem` | MIT | 五级证据量表的枚举名、顺序与「不得推断为」语义。 |
| `yimeng2026/frontier-breakthrough` | MIT | `evidenceTier`、`evidenceClass`、`status` 的术语与边界。 |
| `yimeng2026/observer-method-gardener` | MIT | 六维分评的维度名与「可肯定之处／主要缺口」结构。 |
| `yimeng2026/garden-widgets` | MIT | `payloadSha256`、`sources[].sha256`、`records[].sha256` 快照字段。 |
| `yimeng2026/PFE` | MIT | 八要素策略块的字段名与注释语法。 |
| `yimeng2026/bloombloomgarden` | MIT | law package 的 `status` / `validations[].status`、ProtocolEvidence 的 `level` / `verification` 术语与边界。 |
| `yimeng2026/TOE-SYLVA` | CC BY 4.0 | 四级人工标签、模块健康度、公理分类与五类证据（F / N / C / E / P）的术语与边界；仅采用字段语义，不复制源码或数据。 |

本仓库不复制上述仓库的代码、数据、审计结论或 Lean 证明。所有上游引用都固定在 [`UPSTREAM.md`](UPSTREAM.md) 登记的提交。

## 原创内容

以下内容为本仓库原创，采用 MIT 许可证：

- `schemas/` 下的 7 个 JSON Schema；
- `mappings/` 下的量表实例与映射表；
- `tools/evidence_check.py`；
- `docs/` 下的规范说明；
- `examples/` 与 `templates/`。

## 边界

- 本仓库不认可上游的任何科学、物理或数学主张。
- 示例文件均为 `synthetic: true` 的格式夹具；其哈希只证明夹具内部一致。
- 本仓库不是同行评议、实验复现或安全审计的替代品。
