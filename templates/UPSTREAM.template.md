# 上游登记

> 复制本模板到仓库根目录的 `UPSTREAM.md`，逐行替换。至少保留一行真实登记。
> 用 `python3 tools/evidence_check.py upstream UPSTREAM.md` 校验。

本文件登记**影响本仓库规范或实现**的上游仓库、固定提交、实际读取范围与采用边界。它不是依赖清单，也不表示本仓库认可上游的科学主张。

| 项目 | 许可证 | 固定提交 | 实际读取 | 采用方式与边界 |
|---|---|---|---|---|
| [owner/repo](https://github.com/owner/repo) | MIT | 0123456789abcdef | README；src/module.py | 采用其格式定义与字段语义；不复制实现，不继承其结论。 |

## 登记规则

1. **固定提交**：7–40 位十六进制；不接受 `latest`、`main` 或空值。
2. **实际读取**：只写真正打开过的文件或目录。
3. **采用方式与边界**：说明采用了什么、没有采用什么；至少 10 个字符。
4. **许可证**：SPDX 标识符或 `未声明`；复合许可用 `；` 分隔。
5. **机器校验**：`python3 tools/evidence_check.py upstream UPSTREAM.md`。
