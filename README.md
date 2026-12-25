# NotepadCP Plugin Template

[简体中文](README.zh-CN.md)

Build themes, syntax highlighting and text commands with one NotepadCP plugin format.

- [Combined example](example-notepadcp-plugin.json): a light/dark theme, syntax highlighting and a text command.
- [Theme example](example-paired-theme.json): two palettes for the same theme.
- [Rust/Wasm example](starter-wasm/examples/starter-wasm.json): a selection command that runs only after approval and explicit invocation.

## SDK examples (NotepadCP 0.3.6+)

- [Command UI: shortcut, toolbar and context menu](examples/preview-ui.json)
- [Session-only lifecycle counters](examples/preview-lifecycle-counter.json)
- [Static docked command panels](examples/preview-panels.json)
- [Reviewed active-document context](examples/preview-document-context.json)
- [Create-only text export](examples/preview-text-export.json)
- [Bounded document search and selection](examples/preview-document-search.json)
- [Typed private plugin settings](examples/sample-settings.json)
- [Preview-confirmed matching replacement](examples/sample-document-replace.json)
- [Explicit picked UTF-8 text](examples/sample-text-import.json)
- [Confirmed clipboard text proposals](examples/sample-clipboard-write.json)
- [Ten lifecycle categories and last 64 names](examples/sample-event-history.json)
- [Ephemeral typed panel state](examples/sample-panel-controls.json)
- [Preview-confirmed UTF-8 range editing](examples/sample-document-edit.json)

These thirteen separate examples target a compatible NotepadCP **0.3.6 or later** host; stock 0.3.5 does not support these added capabilities. See the [SDK contract](docs/sdk-preview.md) and offline real-manager probe. The three original starters remain unchanged.

[Development and migration](docs/development.md) · [AI authoring skill](.agent/skills/notepadcp-plugin/SKILL.md)

[MIT License](LICENSE) · [Licensing details](docs/licensing.md)
