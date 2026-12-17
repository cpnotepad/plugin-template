# NotepadCP plugin template

A data-only starter adding the **Sample Night** palette and highlighting for the **Sample Config** language.

1. Copy example-notepadcp-plugin.json and choose unique IDs for your plugin, theme, and language.
2. Keep api_version at 1. permissions must list "themes" and/or "syntax" for your nonempty contributions.
3. Change theme colors (decimal RGB integers, 0–16777215), or extensions, keywords, comment delimiters and quotes.
4. Install the JSON in NotepadCP's Plugins pane. Select Sample Night and open example.samplecfg to verify highlighting. Uninstall a prior copy with the same ID before installing a revision.

No compiler, network access, runtime scripting or executable files are needed. See docs/plugins.md in the NotepadCP editor repository for the full API and limits. The example and template are CC0 1.0; you may choose another license for your own plugin.
