# NotepadCP plugin template

Choose the smallest API that meets your goal. **The default sample still works
in NotepadCP 0.1.0.** Paired themes and new Wasm commands require the 0.2.0
candidate host or a later compatible build.

| Starter | What you can install |
| --- | --- |
| [API v1: legacy sample](example-notepadcp-plugin.json) | Sample Night, .samplecfg highlighting and Wrap in bold |
| [API v1: paired theme](example-paired-theme.json) | One Sample Day and Night theme with separate light and dark palettes |
| [API v2: Rust/Wasm command](starter-wasm/README.md) | A portable ASCII uppercase command with independent source and a prebuilt manifest |

**AI 开发指南 / AI authoring guide:** [`.agent/skills/notepadcp-plugin/SKILL.md`](.agent/skills/notepadcp-plugin/SKILL.md). The guide covers manifest format, permissions, runtime limits, migration and local acceptance.

## Try it

1. From NotepadCP's **Plugins Admin**, choose **Install JSON manifest** and select the sample. API v2 additionally requires review and approval.
2. For the legacy sample, switch to **Sample Night** and open [example.samplecfg](example.samplecfg). Check the comment, keywords, quoted text and number. Select `Hello` and invoke **Wrap in bold**, then Undo.
3. For the paired sample, select **Sample Day and Night** in the light and dark theme preferences. Switch modes or test the system-following mode using your operating system appearance setting.
4. For the Wasm starter, select `hello 世界`, invoke **Uppercase ASCII**, then Undo. Disable the plugin and verify it disappears from the command menu.

Use a disposable profile by setting `NOTEPADCP_CONFIG_DIR` to an empty
absolute directory. Uninstall a sample to remove it, or before installing a revision.

## Make your own

For API v1, copy and customize the appropriate JSON, choose unique prefixed
IDs, set the version, and keep only the contributions you need. Permissions must
match exactly: `themes` for palettes, `syntax` for languages, `commands` for built-in
text transformations. Colors are decimal RGB integers, and extensions omit the dot.

For API v2, follow the [standalone Rust starter](starter-wasm/README.md).
A v2 manifest only provides explicit selection commands. It has no WASI,
file/network access, native DLL compatibility or background callbacks. The host
uses the exact file digest for review; replacing the file requires another review.

The original template examples are [CC0 1.0](LICENSE). The copied helper
`starter-wasm/src/sdk.rs` is [MIT](starter-wasm/LICENSE-SDK-MIT), including when
redistributed in the compiled example. Preserve its copyright and license.
