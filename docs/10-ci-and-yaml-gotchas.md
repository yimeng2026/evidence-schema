# 10 · CI 与贡献约定（含 GitHub Actions YAML 坑）

> 本文件只记**可复用的工程约定与已踩过的坑**，不放业务结论。

## 1. 提交前必做：本地校验 workflow YAML

GitHub Actions 在 workflow 文件解析失败时，会创建一个 `conclusion=failure` 的 run，但 **`jobs=0`、无日志（logs 返 404）、`started_at == updated_at`、rerun 返 403**。这个签名**极易被误判为"拿不到 runner / 额度耗尽"**，实际是 YAML 本身非法、整个 workflow 被拒。

**约定**：任何改动 `.github/workflows/*.yml` 的 PR，合并前先本地：

```bash
python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1],encoding='utf-8')); print('YAML OK')" .github/workflows/ci.yml
```

解析不过就不许提。

## 2. 已踩坑：step `name:` 含裸冒号

```yaml
# 错误：plain scalar 里出现 ": " → 整个 workflow 解析失败
- name: SID evidence gate selftest (single source: evidence-schema)

# 正确：加引号
- name: "SID evidence gate selftest (single source: evidence-schema)"
```

YAML 规则：**plain（未加引号）scalar 中不能出现 `": "`（冒号紧跟空格）**。凡 `name:` / 值里带冒号，一律加双引号。同理警惕未加引号的 `key: a: b`。

## 3. 单一事实源：门禁脚本只在 evidence-schema

`tools/synthesis_check.py`（SID 第 8 号规范的门禁）是**唯一权威副本**。其他仓（如 `garden-ecosystem`）的 CI **不复制**该脚本，而是运行时从 `raw.githubusercontent.com/.../evidence-schema/main/tools/synthesis_check.py` 拉取并跑 `selftest`，避免分叉。

## 4. 加 schema 必须同步的计数断言

`tools/evidence_check.py` 的 `selftest` 曾硬编码 `assert len(schema_names) == 7`。新增第 8 号 schema 时已改为 `>= 7`。

**约定**：再新增 schema/格式时，同步检查 `selftest` 里所有"恰好 N"的断言（schema 数、格式数），优先用 `>=` 或动态计数，避免每次加文件都破 CI。

## 5. meta-validator 只接受 draft 2020-12

本仓 `schemas/*.schema.json` 必须声明 `"$schema": "https://json-schema.org/draft/2020-12/schema#"`；draft-07 会被 `validate_schema_document` 拒绝。

## 6. Windows clone 的 CRLF 假阳性

在 Windows 本地 clone 跑 `evidence_check.py check-repo` 时，`examples/snapshot.example.json` 可能因 CRLF 换行导致字节数/哈希对不上而 FAIL。这是**本地 checkout 产物**，GitHub 的 ubuntu runner 上是 LF、不会复现。排查时先 `git config core.autocrlf false` 再判。
