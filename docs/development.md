# NotepadCP plugin development

## Choose a starter

- **0.1.0-compatible v1:** [legacy manifest](../example-notepadcp-plugin.json)
  and [sample text](../example.samplecfg). Install the JSON in Plugins Admin,
  enable Sample Night, and try the highlighting and Wrap in bold command.
- **Paired-theme v1:** [light and dark manifest](../example-paired-theme.json).
  Requires the 0.2.0 candidate or later compatible host. Select the same theme
  family for light and dark in Settings and switch appearance.
- **Portable v2:** [Rust source](../starter-wasm/src/lib.rs) and
  [prebuilt manifest](../starter-wasm/examples/starter-wasm.json). Requires
  the 0.2.0 candidate or a later compatible host.

Use a separate profile by setting `NOTEPADCP_CONFIG_DIR` to an empty absolute
directory. Keep unique, stable contribution IDs and require only permissions
that match your contributions. API v1 recognizes `themes`, `syntax` and
`commands`. Colors are decimal RGB integers; extensions omit the dot.
For exact v1 schema, see the [repository skill](../.agent/skills/notepadcp-plugin/SKILL.md).
Uninstall a sample before replacing it with a revised file.

## Portable selection command

This standalone Rust example converts ASCII letters in selected text to
uppercase, preserving every non-ASCII byte. It depends on no crates and can
be loaded on any platform whose NotepadCP build supports API v2. NotepadCP
0.1.0 does not support it.

## Build exactly what you install

From the repository root, with Rustup and Python 3 available:

```sh
cd starter-wasm
cargo build --locked --release --target wasm32-unknown-unknown
python3 package.py target/wasm32-unknown-unknown/release/notepadcp_wasm_starter.wasm starter-local.json
```

The toolchain file pins Rust 1.100.1 and the checked-in Cargo configuration pins
the 64 KiB guest stack. No network is needed once that Rust compiler and target
are installed. The Python packager refuses to overwrite output. Compare the
module and manifest with [SHA256SUMS](../starter-wasm/examples/SHA256SUMS); confirm the generated
JSON matches [starter-wasm.json](../starter-wasm/examples/starter-wasm.json) before use. A
different compiler or link configuration may produce a different binary; treat
it as a distinct artifact for review. Do not build with a WASI target.

Use the included JSON or the file you built. In a disposable profile, select
**Plugins Admin → Install JSON manifest** and inspect the name, permission and
fingerprint before accepting. Select `hello 世界` and invoke **Uppercase ASCII**
from the plugin menu. Expect `HELLO 世界`. Undo once; disable and check that the
command disappears; re-enable then restart and confirm the same artifact runs.

Optional negative test: put a copy directly in a new disposable profile's
`plugins` folder. It must not be offered or runnable until that exact copy is
approved. With the app closed, change an approved test manifest's formatting
and re-open: the previous BLAKE3 approval no longer applies. This check is
separate from the SHA-256 file-integrity checks above.

## Port an existing Notepad++ command

1. Extract the pure algorithm; do not carry over DLL glue, Win32 handles or
   SDK headers. Port only code that you have permission to redistribute.
2. Map `getFuncsArray` entries to JSON command IDs, display names and exports
   in `package.py`. Replace `SCI_GETSELTEXT` and `SCI_REPLACESEL` with the
   shared byte buffer and returned length. The host owns Undo and shortcuts.
3. Customize `src/lib.rs`; keep the handler signature and replace the manifest
   ID and command ID with your own stable IDs. Choose another transform for
   Unicode case mapping rather than treating arbitrary UTF-8 bytes as letters.
4. Do not claim support for lifecycle hooks, file notifications, plugin
   settings APIs, docking, Lexilla, Win32 calls, networking or background work.
   For keyword/comment highlighters and themes use a separate API v1 manifest.

See the [upstream Notepad++ developer guide](https://npp-user-manual.org/docs/plugins/#how-to-develop-a-plugin)
and [message reference](https://npp-user-manual.org/docs/plugin-communication/)
when mapping an existing command. This starter contains no Notepad++ code.

## Contract

The guest has no imports and no start function. Each explicit command receives
the UTF-8 selection in exported linear memory and returns a length for its
in-place output. A negative length declines the request. The host validates
all ranges and output UTF-8; no edits are applied on a trap or invalid result.
Instances are fresh per invocation, and receive no access to other documents,
I/O, time, processes, network or persistent state.

A v2 JSON supports up to 32 `commands`, with exact permission
`["commands"]`. Limits: JSON 256 KiB, module 64 KiB, guest memory 2 MiB, table
1024 elements, input 256 KiB, output 1 MiB, 8 million interpreter fuel units.
See the [repo skill](../.agent/skills/notepadcp-plugin/SKILL.md) for exact ABI
exports. See [Licensing](licensing.md) for the starter, SDK and historical versions.

## Import an existing syntax definition

See [Notepad++ UDL import](import-udl.md) for the stdlib converter, supported
syntax mappings, diagnostics and a bilingual fixture. This is a partial
syntax-data conversion, not a Notepad++ plugin compatibility layer.
