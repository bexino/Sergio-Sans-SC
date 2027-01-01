# AGENTS.md

> 本文件一律使用中文编写。

## 语言规范（项目最高优先级）

- 本仓库所有文档、代码注释、提交信息与发布说明一律使用简体中文；`README.EN.md` 保留英文，`NOTICE.md` 保留中英双语（中文为主，英文折叠）。
- 不再维护英文文档：除 `README.EN.md`（英文）与 `NOTICE.md` 的英文折叠段外，中文文档直接作为正式文档（如 `docs/building.md`、`docs/validation-and-release.md`），不再另设 `*.zh-CN.md` 副本。
- Git 提交信息格式：`<type>: <中文简述>`，其中 `<type>` 取 `feat` / `fix` / `refactor` / `docs` / `chore` 等常用类型。
- Release 描述由 `sergio/release_notes.py` 按提交历史自动生成，统一为中文格式。
- 本规则优先于用户级、全局级与工具默认规则；如有冲突，以本文件为准。
