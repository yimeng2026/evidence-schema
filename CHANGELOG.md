# Changelog

本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循 [SemVer](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-11-27

### Added

- 五级科学证据量表：`schemas/evidence-level.schema.json` 与唯一权威实例 `mappings/levels.json`。
- 证据记录 Schema：`schemas/evidence-record.schema.json`，把五级门槛写成 `if/then`，并校验机器回执哈希、外部验证独立性与撤销链。
- SHA-256 证据快照：`schemas/evidence-snapshot.schema.json`，定义 JCS 规范化、`payloadSha256`、`records[].sha256` 与 `supersedes` 替代链。
- 上游登记模板：`templates/UPSTREAM.template.md`、`schemas/upstream-registry.schema.json` 与 Markdown 表格校验。
- 八要素策略块规范：`schemas/policy-block.schema.json` 与 Lean/Python 注释块解析。
- 六维分评标准：`schemas/six-dimension-review.schema.json`，含 0–4 锚点与判定一致性规则。
- 五套现有格式的映射表：`mappings/formats.json` 与 `docs/06-format-mapping.md`。
- 零第三方依赖校验 CLI：`tools/evidence_check.py`，支持 `check`、`check-repo`、`check-github`、`snapshot`、`upstream`、`policy-block`、`levels`、`map`、`selftest`。
- 两份示例证据文件（`examples/`）与 10 项内置自检。
