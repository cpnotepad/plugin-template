# NotepadCP 插件模板

[English](README.md)

使用一种 NotepadCP 插件格式开发主题、语法高亮和文本命令。

- [组合示例](example-notepadcp-plugin.json)：浅深主题、语法高亮和文本命令。
- [主题示例](example-paired-theme.json)：同一个主题的两套配色。
- [Rust/Wasm 示例](starter-wasm/examples/starter-wasm.json)：用户批准并主动调用后才运行的选区命令。

## SDK 示例（NotepadCP 0.3.6+）

- [界面贡献：快捷键、工具栏及右键菜单](examples/preview-ui.json)
- [会话生命周期计数](examples/preview-lifecycle-counter.json)
- [宿主静态停靠面板](examples/preview-panels.json)
- [审核式当前文档上下文](examples/preview-document-context.json)
- [确认式另存新文本](examples/preview-text-export.json)
- [有界文档查找/选区](examples/preview-document-search.json)
- [类型化插件本地配置](examples/sample-settings.json)
- [确认式文档匹配替换](examples/sample-document-replace.json)
- [主动选择导入 UTF-8 文本](examples/sample-text-import.json)
- [确认式剪贴板文本输出](examples/sample-clipboard-write.json)
- [十类生命周期及最近64类别](examples/sample-event-history.json)
- [临时原生面板控件](examples/sample-panel-controls.json)
- [确认式 UTF-8 范围编辑](examples/sample-document-edit.json)

这十三份独立示例面向兼容的 NotepadCP **0.3.6 或更高版本**宿主，不承诺 0.3.5 支持新增能力。详见[SDK 约定](docs/sdk-preview.md)和真实宿主管理器离线验证；原三个入门清单保持不变。

[开发与移植](docs/development.md) · [AI 开发技能](.agent/skills/notepadcp-plugin/SKILL.md)

[MIT 许可证](LICENSE) · [许可说明](docs/licensing.md)
