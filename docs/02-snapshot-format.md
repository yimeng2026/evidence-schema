# SHA-256 证据快照格式

规范版本：1.0.0　·　Schema：[`schemas/evidence-snapshot.schema.json`](../schemas/evidence-snapshot.schema.json)

## 1. 目的

快照把「某一时刻的证据状态」固定成**可哈希、可比较、不可覆盖**的文件。它解决三个问题：

1. 读者能确认读到的 `payload` 没有被改动；
2. 快照引用的每个外部文件都能按字节复核；
3. 新版本必须显式声明替代关系，不能静默覆盖历史。

快照只证明**完整性**，不证明**真实性**。一个哈希正确的快照仍然可能装着错误的结论。

## 2. 文件结构

```json
{
  "$schema": "https://github.com/yimeng2026/evidence-schema/blob/main/schemas/evidence-snapshot.schema.json",
  "schemaVersion": "1.0.0",
  "snapshotType": "evidence_snapshot",
  "id": "SNAP-2026-11-27-001",
  "source": "/api/research/law-packages",
  "generatedAt": "2026-11-27T04:00:00Z",
  "payloadSha256": "<64 位小写十六进制>",
  "canonicalization": "JCS",
  "note": "作者时不可变证据快照；不含浏览器凭据，不自动更新。",
  "supersedes": "snapshots/history/law-packages-2026-10-31T065454-886Z.json",
  "records": [
    {
      "id": "R-1",
      "path": "validation/record-01.json",
      "sha256": "<64 位小写十六进制>",
      "bytes": 1234,
      "mediaType": "application/json"
    }
  ],
  "payload": { }
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `$schema` | 是 | 必须指向 `evidence-snapshot.schema.json`。 |
| `schemaVersion` | 是 | 固定 `1.0.0`。 |
| `snapshotType` | 是 | 固定 `evidence_snapshot`。 |
| `id` | 是 | 稳定标识；同一 `id` 不得复用到不同内容。 |
| `source` | 是 | 快照来源：API 路径、脚本名或上游仓库路径。 |
| `generatedAt` | 是 | RFC 3339 时间戳。 |
| `payloadSha256` | 是 | `payload` 的 JCS 规范化 SHA-256。 |
| `canonicalization` | 是 | 固定 `JCS`。 |
| `note` | 是 | 快照边界说明，至少 10 个字符。 |
| `supersedes` | 否 | 被替代的旧快照路径或 id；首次快照可省略。 |
| `records` | 是 | 至少一条；每条指向一个外部文件。 |
| `payload` | 是 | 快照主体，必须是对象。 |

`records[]` 字段：

| 字段 | 说明 |
|---|---|
| `id` | 快照内唯一。 |
| `path` | 相对快照文件所在目录；禁止绝对路径与 `..`。 |
| `sha256` | 该文件**原始字节**的 SHA-256，不是规范化 JSON 的哈希。 |
| `bytes` | 文件字节数；用于快速发现截断。 |
| `mediaType` | IANA 媒体类型，例如 `application/json`、`text/plain`。 |

## 3. 规范化与哈希

### 3.1 JCS 规则

`payloadSha256` 按以下顺序计算：

1. 取 `payload` 字段的值（不含 `payloadSha256` 本身）；
2. 按 JSON Canonicalization Scheme（RFC 8785）规范化：
   - 对象键按 UTF-16 码元升序；
   - 无多余空白；
   - 字符串使用 UTF-8，转义最小化；
   - 数字使用 ECMAScript `Number::toString` 风格；
   - 禁止 `NaN`、`Infinity`、`-Infinity`；
3. 对规范化结果的 UTF-8 字节计算 SHA-256；
4. 以小写十六进制写入 `payloadSha256`。

本仓库的 `tools/evidence_check.py` 实现了该规则的常用子集；对超出双精度浮点范围或需要特定指数格式的数字，结果可能与严格 JCS 实现有差异，遇到此类输入应改用标准 JCS 库并记录实现版本。

### 3.2 文件哈希

`records[].sha256` 直接对文件原始字节计算：

```bash
python3 -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" path/to/file
```

不要对文件内容做换行转换、编码转换或 JSON 重排后再哈希。

## 4. 不可覆盖历史

- 每次生成新快照写入**新文件**，文件名建议包含 UTC 时间与内容哈希前缀，例如 `law-packages-2026-11-27T040000-1a2b3c4d.json`。
- 新快照用 `supersedes` 指向旧快照。
- 旧快照不得删除或改写；需要修正时新增勘误快照，并在 `note` 说明。
- `history/` 目录只增不改。

## 5. 校验流程

```bash
python3 tools/evidence_check.py snapshot snapshots/law-packages.json
```

校验器依次检查：

1. JSON Schema 结构；
2. `payloadSha256` 与重算值一致；
3. `records[].path` 为相对路径且不向上遍历；
4. 引用文件存在、字节数一致、`sha256` 一致；
5. `records[].id` 唯一。

加 `--no-files` 可跳过本地文件校验，只验证 `payload` 哈希。

## 6. 边界

- 快照不是实时仪表盘；它反映 `generatedAt` 时刻的状态。
- 快照不提升证据等级；`payload` 内的 `level` 仍按 `01-evidence-levels.md` 判定。
- 哈希正确只说明内容未被改动，不说明内容正确。
- 不要把含凭据、个人信息或未授权数据的内容放进快照。
