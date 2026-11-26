# UPSTREAM.md 登记模板

规范版本：1.0.0　·　Schema：[`schemas/upstream-registry.schema.json`](../schemas/upstream-registry.schema.json)　·　模板：[`templates/UPSTREAM.template.md`](../templates/UPSTREAM.template.md)

## 1. 目的

`UPSTREAM.md` 是仓库的**上游采用账本**：谁影响了本仓库的规范或实现、固定在哪个提交、实际读了什么、采用了什么、没有采用什么。它让「参考了某个项目」从一句空话变成可复核的记录。

它不是：

- 依赖清单（依赖由包管理器负责）；
- 致谢名单（致谢可以更宽，但账本必须窄而准）；
- 对上游科学主张的认可。

## 2. 表模板

```markdown
# 上游登记

| 项目 | 许可证 | 固定提交 | 实际读取 | 采用方式与边界 |
|---|---|---|---|---|
| [owner/repo](https://github.com/owner/repo) | MIT | 0123456789abcdef | README；src/module.py | 采用其格式定义与字段语义；不复制实现，不继承其结论。 |
```

## 3. 列定义与校验规则

| 列 | 必填 | 规则 |
|---|---|---|
| 项目 | 是 | 项目名或 Markdown 链接；链接必须是 `http(s)://`；同一项目不得重复出现。 |
| 许可证 | 是 | SPDX 标识符或 `未声明`；复合许可用 `；` 分隔，第一段必须可识别。 |
| 固定提交 | 是 | 7–40 位十六进制；不接受 `latest`、`main`、空值。长期引用用完整 40 位。 |
| 实际读取 | 是 | 真正打开过的文件或目录；不写「整个仓库」。 |
| 采用方式与边界 | 是 | 至少 10 个字符；必须同时说明采用了什么与没有采用什么。 |

校验命令：

```bash
python3 tools/evidence_check.py upstream UPSTREAM.md
```

同时校验机器可读登记：

```bash
python3 tools/evidence_check.py upstream UPSTREAM.md --json-file mappings/formats.json
```

## 4. 机器可读登记

`upstream-registry.schema.json` 定义了与表格等价的 JSON 结构：

```json
{
  "$schema": "https://github.com/yimeng2026/evidence-schema/blob/main/schemas/upstream-registry.schema.json",
  "schemaVersion": "1.0.0",
  "registryType": "upstream",
  "updatedAt": "2026-11-27",
  "entries": [
    {
      "project": "owner/repo",
      "url": "https://github.com/owner/repo",
      "license": "MIT",
      "commit": "0123456789abcdef0123456789abcdef01234567",
      "readScope": "README；src/module.py",
      "adoption": "采用格式定义与字段语义",
      "boundary": "不复制实现，不继承其结论。"
    }
  ]
}
```

`commit` 必须是完整 40 位；表格中的短提交只用于阅读，机器登记以完整值为准。

## 5. 更新流程

1. **新增上游**：先确认许可证允许参考；固定提交；只读必要文件；写清采用边界。
2. **升级上游**：新增一行或在原行更新提交；在 `history` 或变更记录中说明差异；不要静默改提交。
3. **停止采用**：保留记录，写明「已停止采用」与原因；不要删除历史。
4. **跨仓库引用**：`mappings/formats.json` 保存七套格式的完整提交与逐字段映射；本文件保存人读摘要。
5. **年度复核**：至少每年检查一次上游是否仍存在、许可证是否变化、固定提交是否仍可解析。

## 6. 反模式

| 反模式 | 问题 | 修正 |
|---|---|---|
| 「参考了 GitHub 上很多项目」 | 不可复核 | 逐项列出仓库、提交、读取文件 |
| 固定提交写 `main` | 内容会漂移 | 写具体提交 |
| 「读取了整个仓库」 | 无法界定范围 | 写实际打开的文件 |
| 「采用其思想」 | 思想不受版权保护，但表述可能受 | 写清采用了格式、命名还是实现 |
| 只写许可证不写版本 | 许可证可能随版本变化 | 固定提交 + 许可证 |

## 7. 与格式映射的关系

`UPSTREAM.md` 回答「我们参考了谁」；`mappings/formats.json` 回答「对方的字段如何映射到本规范」。两者必须使用同一组完整提交号。校验器会在 `upstream --json-file` 时同时检查两者结构，但**不自动比对项目名与提交**；这项比对留给人工复核，避免因仓库改名而误报。
