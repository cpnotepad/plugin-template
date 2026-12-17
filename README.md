# NotepadCP Plugin Template

[简体中文](README.zh-CN.md)

Start a theme, syntax highlighter, or text command for NotepadCP.

- **API v1:** Themes, keyword and comment highlighting, and built-in text transformations. The [legacy example](example-notepadcp-plugin.json) works with NotepadCP 0.1.0.
- **Light and dark themes:** The [paired theme example](example-paired-theme.json) uses one theme for two palettes. It requires the 0.2.0 candidate or a later compatible build.
- **API v2:** The [Rust/Wasm example](starter-wasm/examples/starter-wasm.json) transforms selected text only when the user approves the plugin and runs its command. It requires the 0.2.0 candidate or a later compatible build.

[Development and migration guide](docs/development.md) · [AI authoring skill](.agent/skills/notepadcp-plugin/SKILL.md)

[MIT License](LICENSE) · [Licensing details](docs/licensing.md)
