# NotepadCP plugin template

A single data-only JSON file adds the **Sample Night** palette, highlighting for **Sample Config** files and the **Wrap in bold** text command. No compiler or network access is needed to use the plugin.

**AI 开发指南 / AI authoring guide:** [`.agent/skills/notepadcp-plugin/SKILL.md`](.agent/skills/notepadcp-plugin/SKILL.md). The repository-local skill describes the v1 manifest, exact permissions, working examples, limits and a local test plan. It is not part of the installed plugin.

## Try it

1. Open NotepadCP's plugin manager and choose **Install JSON manifest…**. Select [example-notepadcp-plugin.json](example-notepadcp-plugin.json).
2. Select **Sample Night** and open [example.samplecfg](example.samplecfg). Check the comment, keywords, quoted text and number.
3. Select `Hello` and run **Wrap in bold**. Expect `**Hello**`; Undo should restore the selection's original text.
4. Disable or uninstall the sample in the plugin manager. Uninstall an older copy before installing a revision.

## Make your own

Copy the manifest, choose unique, prefixed IDs for each contribution and set your plugin name and version. Keep `api_version` at 1. Keep only the contributions you need and match `permissions` exactly: `themes` for palettes, `syntax` for languages, `commands` for explicitly invoked selection transforms or snippets.

Colors are decimal RGB integers (0–16777215). Extensions are lowercase without a leading dot. The host rejects unknown capabilities and fields; this API never executes plugin code or loads native DLLs. See `docs/plugins.md` in the NotepadCP editor repository for the full API and limits.

The example and template are CC0 1.0; you may choose another license for your own plugin.
