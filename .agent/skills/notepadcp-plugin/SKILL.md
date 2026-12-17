---
name: notepadcp-plugin
description: 在 NotepadCP plugin-template 中创建、修改或验证 v1 主题、词法高亮与声明式命令，以及 v2 的独立 Rust/Wasm 选区插件。适用于配色、Notepad++ 命令迁移、权限审核与安装验证。
---

# NotepadCP 插件开发

先读仓库根目录的 [可安装示例](../../../example-notepadcp-plugin.json) 和 [高亮样本](../../../example.samplecfg)。如有主仓库，以目标版本的 `docs/plugins.md` 和 `crates/plugins/src/{lib,commands}.rs` 为准；不要为通过校验而放宽宿主限制。

## API v1：声明式扩展

- 一个插件只交付一个 UTF-8 JSON 普通文件（≤ 256 KiB），不依赖压缩包、符号链接、外部资源或可执行代码。另附 README 和最小样例供人工验收，不在清单中引用它们。
- 新插件换掉示例里的插件、主题、语言、命令 ID，以项目名为前缀；升级保留原 ID，递增 `version`，不要改 `api_version`。ID 按类别全局唯一，满足 `[a-z][a-z0-9._-]{0,63}`。所有名称和版本都是非空、无控制字符的字符串，最长 100 个 UTF-8 字节。
- 根对象必填 `api_version: 1`、`id`、`name`、`version` 和 `permissions`。仅保留需要的非空贡献数组，至少一个；权限必须与下表精确对应，不加未知字段。

| 贡献数组 | 权限字符串 | 数量上限 |
|---|---|---:|
| `themes` | `themes` | 32 |
| `languages` | `syntax` | 64 |
| `commands` | `commands` | 32 |

API v1 不运行插件代码。两个版本都不兼容 Notepad++ DLL，不提供文件、网络、进程、任意回调或系统命令权限。选择 API v2 之前先判断 v1 的内置变换是否已经足够。

## 可安装示例

下面是完整清单，展示深色主题、`.leafcfg` 语法与“用星号包裹选区”。做单一能力时同步删除其他贡献数组和对应权限。

```json
{
  "api_version": 1,
  "id": "leaf.editor",
  "name": "Leaf tools",
  "version": "1.0.0",
  "permissions": ["themes", "syntax", "commands"],
  "themes": [{
    "id": "leaf.dark", "name": "Leaf Dark",
    "background": 1774374, "foreground": 16181498, "selection": 3426152,
    "gutter_background": 1515052, "gutter_foreground": 9149115, "caret": 16777215,
    "keyword": 13017343, "comment": 9151139, "string": 11066276,
    "number": 16762506, "markup": 9358836, "accent": 16035318
  }],
  "languages": [{
    "id": "leaf.config", "extensions": ["leafcfg"],
    "keywords": ["setting", "enabled"], "line_comments": ["#"],
    "block_comments": [["/*", "*/"]], "quotes": ["\""]
  }],
  "commands": [{
    "id": "leaf.bold", "name": "Wrap in bold",
    "action": {"op": "wrap", "before": "**", "after": "**"}
  }]
}
```

- **主题**：上面 12 个颜色字段全部必填，使用十进制 RGB 整数 0–16777215，不写 `#RRGGBB`、`0x` 字面量或透明通道。旧版 0.1.0 只识别上述平铺格式。支持双配色的 0.2.0 候选版还可用 [双配色 v1 示例](../../../example-paired-theme.json)：同一主题 ID 的 `light` 和 `dark` 各写完整 12 字段，不能与平铺字段混用；两组背景分别使用实际浅色和深色。检查选中、未选中、行号和光标对比度。
- **高亮**：语言只要求 `id`、`extensions`；扩展名 1–64 个，满足 `[a-z][a-z0-9_-]{0,63}`，同一清单中不得重复。关键词最多 4096 个，每个 1–64 字节，仅字母、数字、下划线或美元符。三类分隔符数组各最多 8 项，单个标记 1–16 字节且无空白；块注释为开始与结束标记对。可选布尔值 `case_insensitive`（ASCII）、`markup`、`markdown`。不支持正则、嵌套语法或注入。超过 2 MiB 的文档不高亮；最多 100000 个高亮区间。
- **命令**：仅由用户显式调用。除上述 `wrap` 外，可用 `insert_snippet`（`text`）、`uppercase`、`lowercase`、`title_case`、`number_lines`（可选 `start` 为 0–999999，默认 1）、`sort_lines`（可选布尔 `descending`，默认 false）、`dedupe_lines`、`json_pretty`、`json_compact`。参数放在 `action` 中。包裹前后缀合计或片段最大 16 KiB，选区最大 256 KiB，输出最大 1 MiB，行操作最多 32768 行。空选区时片段会插入光标处，wrap 会插入两侧标记；用非空选区验证文本变换。不得把数据当代码执行。

## API v2：移植选区算法

参考 [开发与移植指南](../../../docs/development.md)。把 Notepad++ DLL 里的纯文本算法与窗口消息分开：`getFuncsArray` 对应稳定命令 ID 和显示名称；`SCI_GETSELTEXT` 对应显式调用后传入的 UTF-8 选区；`SCI_REPLACESEL` 对应返回文本，由宿主作为一次撤销事务提交。快捷键由 NotepadCP 用户设置；不要声明系统快捷键。没有 HWND、Scintilla、Lexilla、EOL/路径回调、生命周期通知或停靠窗口兼容层；在文档中如实列出迁移缺口。

- v2 清单只含 `commands` 贡献，权限恰为 `["commands"]`。每个命令的 `action` 为 `{"op":"wasm","export":"sample_upper"}`，命令 `id` 在以后版本保持稳定。编译 `wasm32-unknown-unknown`，不能用 WASI。将二进制模块写为清单内的 `wasm_hex`，不要放链接或外部载入指令。
- 导出线性 `memory`、`ncp_buffer() -> i32`、`ncp_capacity() -> i32` 和每个 `(input_len: i32) -> i32` 命令。命令就地写入 UTF-8，返回字节数，负值拒绝，返回零表示空替换。不允许导入或 start 函数；每次调用创建全新实例。
- 单清单 ≤256 KiB，模块 ≤64 KiB，命令最多 32 个；选区 ≤256 KiB，输出 ≤1 MiB，线性内存 ≤2 MiB，表 ≤1024 项，每次调用 800 万 fuel。异常、非法地址、非法 UTF-8 或超限结果不得写回文档。不得伪造权限或绕过配额。
- v2 安装前需要审核。宿主对整个清单的原始字节计算 BLAKE3，启用授权只对审核过的哈希有效；改动版本、模块甚至空白后都要重新审核。手动投放到插件目录不会授权也不会执行代码。命令仅由用户显式调用；无后台任务与文件、网络、进程能力。

## 本地验收

1. 用 `python -m json.tool example-notepadcp-plugin.json`（替换为目标文件）检查 JSON 语法。这不等于通过宿主验证。
2. 在新进程中把 `NOTEPADCP_CONFIG_DIR` 指向空的绝对路径，避免改动日常配置。在 NotepadCP 插件管理中选择「安装 JSON 清单…」。对同一 ID 再次安装应被拒绝；升级测试先卸载旧版再安装。
3. 仓库示例选择 **Sample Night**、打开 `example.samplecfg`；本页示例选择 **Leaf Dark**、将样本副本另存为 `.leafcfg`。核对关键字、注释、带中文的字符串及数字。选中 `Hello` 运行 **Wrap in bold** 应得到 `**Hello**`，一次撤销恢复原文。只验收实际声明的能力。
4. 禁用后确认贡献不生效，再启用、重启验证，然后卸载。用临时副本删掉一项必需权限，确认宿主拒绝且不影响已安装插件。不要提交故意损坏的文件。双配色版要切换浅色与深色，确认是同一个已安装主题 ID。v2 使用新隔离配置，核对审核摘要、明确批准再调用；未批准的副本不得出现在命令菜单。执行并撤销一次，然后重启，核对相同文件的授权保留。编辑安装后的测试清单一个格式字符并重新启动，旧哈希不应授权改动后的文件。
5. 若主仓库与本模板同级，在主仓库运行下列 POSIX 命令。该集成测试依赖原示例 ID 和关键词，仅用于未改名的模板，不能代替新插件的独立验证。

```sh
NOTEPADCP_TEMPLATE_MANIFEST="$PWD/../plugin-template/example-notepadcp-plugin.json" \
  cargo test --locked -p notepadcp-plugins --test registry installation_reload_and_uninstall
```

交付时列出清单文件名、版本、各项权限用途、安装和回退方法，区分已实测、仅静态检查与待验证的内容。

## 从 Notepad++ UDL 迁移语法

按 [UDL 导入指南](../../../docs/import-udl.md) 使用本地 Python 标准库转换器。
输出仅是 API v1 `syntax` 清单。先检查省略警告，再用代表性文件验证高亮；
需要无省略交付时用 `--strict`。不要把不支持的前缀词、成组分隔符、数字配置、
词法嵌套、颜色或折叠规则写进宿主不认识的字段，也不要宣称 DLL 或 UDL 完全兼容。

## 许可

本仓当前自有内容使用 MIT；保留 SDK 的 MIT 版权与许可文本。历史 CC0 授权不撤回。
导入或修改第三方 UDL 时，保留原始许可与所需声明；不得因转换格式而改标 MIT。
详见 [许可说明](../../../docs/licensing.md)。
