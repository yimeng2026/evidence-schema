# 示例证据文件

本目录的 `.evidence.json` 文件是**格式夹具**，不是对任何真实命题的验证结论。

| 文件 | 覆盖级别 | 用途 |
|---|---|---|
| `01-lean-machine-checked.evidence.json` | `machine_checked` | 演示机器回执、源码哈希、回执哈希与 attestation 字段。 |
| `02-roszman1-erratum.evidence.json` | `executed` + `retraction` | 演示负结果、撤销链与勘误引用。 |
| `snapshot.example.json` | 快照（不是证据记录） | 演示 `payloadSha256`、`records[].sha256` 与 `bytes` 的真实计算。 |

两份文件都标记 `synthetic: true`，`attestation.kind` 为 `self_computed_example`。文件内的 SHA-256 都是对内嵌 `receiptPayload` / `sourceText` / 示例字符串按 JCS 规范化后计算的，只证明夹具内部一致，**不证明**示例中提到的 Lean 检查或数值实验真实发生过。

校验：

```bash
python3 tools/evidence_check.py check examples/*.evidence.json
```
