# NotepadCP 0.3.6 SDK contributions / SDK 扩展能力

These thirteen separate examples require a compatible **0.3.6 or newer** host.
They are not compatible with stock 0.3.5. The six template-authored fixtures
retain independent plugin version 0.1.0-preview.1 and the seven same-name
host-synced examples use plugin version 1.0.0; these are not host release
numbers. The original three starter manifests remain unchanged. Exact manifest
bytes and actual target host validation are authoritative. No native DLL or
Notepad++ ABI is supported.

## Command UI and lifecycle

- [preview-ui.json](../examples/preview-ui.json): optional shortcut suggestion
  (host may reject reserved/conflicting keys), 16×16 toolbar masks as exactly 16
  rows of 1–4 hexadecimal digits, bit 15 leftmost; at least one light/dark
  variant, one shared if the other is omitted. Up to four buttons and four
  context items per plugin; `editor` or `selection` visibility hint.
  No SVG, remote images, scripts or privileged toolbar permission.
- [preview-lifecycle-counter.json](../examples/preview-lifecycle-counter.json)
  declares the original six categories. [sample-event-history.json](../examples/sample-event-history.json)
  adds selection/language/dirty/read-only change categories (ten unique in all).
  `events` + `commands`, separate explicit session consent tied to enabled and
  approved exact bytes; no automatic consent from installing/reviewing.
  `report_event_summary` outputs counts/latest to a new document. Explicit
  `report_event_history` opens JSON `format`, `counts`, `recent`, `discarded`:
  saturating u32 counts and last 64 observed category names. Legacy summary-only
  packages allocate no history. Revoke, disable, uninstall, bytes/update or
  restart clears grant and counts. No document IDs, names, paths, actual
  positions/flags/languages, content, timestamps, callbacks or guest execution.
  Frame-coalesced observations, not a lossless audit log.

## Panels and private settings

- [preview-panels.json](../examples/preview-panels.json): `commands` and `panels`,
  ≤2 host-native panels, ≤6 distinct same-namespace command buttons each, reviewed
  exact bytes even for data-only manifest; opening never runs commands.
- [sample-panel-controls.json](../examples/sample-panel-controls.json):
  `panel_state` in addition to commands/panels. At most eight fields with unique
  IDs/labels, text (1–256 Unicode characters, no control characters), bool,
  enum (1–12 unique option IDs/labels), integer −10000…10000. Only owning panel
  button runs `input:"panel_state"`, pure transform or bounded import-free Wasm,
  JSON snapshot ≤16 KiB; status/new document only. No direct shortcuts, toolbar or
  context-menu calls, document data, paths, settings, other panel values or
  file import/export/clipboard-write combinations. Close/switch/disable/revoke/
  uninstall/approval change clears temporary fields; reopen uses defaults.
- [sample-settings.json](../examples/sample-settings.json): separate
  `plugin_settings` capability; ≤8 bool/enum/integer fields (same enum/integer
  bounds; no free text/paths/secrets). Host-native details persist per plugin ID
  and setting ID; disable/revoke hides but retains; uninstall clears, approved
  upgrade invalidates changed types/ranges/enum IDs. Explicit own settings-only
  JSON commands, status/new tab; no document/other-plugin/settings mutation
  inputs or file-export combination.

## Context, search, replacement and range editing

- [preview-document-context.json](../examples/preview-document-context.json):
  `document_context` exact review; current line without EOL, selection or active
  buffer only if selection empty, or fixed document metadata (byte/line,
  caret/selection geometry, EOL/encoding/read-only; no title/path/content).
  Non-selection outputs status (plain sanitized ≤512 scalars) or unsaved new tab;
  no mutation. Input ≤256 KiB, output ≤1 MiB; contiguous ranges/read-only allowed.
- [preview-document-search.json](../examples/preview-document-search.json):
  reviewed `document_search` with `find_matches` + `select_matches`, literal
  or bounded Rust regex pattern 1–1024 UTF-8 bytes, document/selection/from_caret
  scope and next/all. Input ≤256 KiB, ≤2048 nonoverlapping matches; zero-width,
  no match, invalid or excessive scans refuse rather than truncate. Host computes
  UTF-8 ranges, never gives guest arbitrary editor offsets; next wraps only in
  document scope. Selection results do not mutate source.
- [sample-document-replace.json](../examples/sample-document-replace.json):
  `document_replace` + `replace_matches` + `preview_replace`. Same search
  limits; literal replacement ≤16 KiB (including literal $1, no NUL).
  Separate Apply, one Undo, no save; stale source/selection/revision/epoch,
  read-only, revoke/reapprove, cancel or error cannot apply.
- [sample-document-edit.json](../examples/sample-document-edit.json):
  isolated `commands`, `document_edit`; `preview_edit`, default selection
  input, declared scope. Fixed `edit_ranges` or import-free bounded
  `wasm_edit_ranges` proposes strict JSON array of exact
  `{start,end,replacement}` records. 1–128 ordered nonoverlapping half-open
  **scope-relative UTF-8 byte** ranges on scalar boundaries, no duplicate or
  endpoint-touching insertions, NUL or net no-op. Scope ≤256 KiB, replacement
  bytes and result each ≤1 MiB. Wasm fuel/memory/module limits unchanged.
  Inert themes/syntax may coexist; no other active capabilities. Explicit
  foreground plan, paginated diff, separate Apply after rechecking tab,
  selection/revision/content epoch/read-only/approval/picker/modal/flow/macro.
  Multiple selections, macro recording, cancel/invalid/stale plans do not
  modify; one atomic Undo/Redo, no disk save. Select only 中文 in a中文z; apply
  yields a好文!z. Guest has no direct mutation API.

## Explicit file and clipboard capabilities

- [preview-text-export.json](../examples/preview-text-export.json):
  `file_export`, nonempty contiguous selection, pure transform ≤256 KiB
  input/1 MiB output, no NUL; `save_text_file` host picker chooses new local
  .txt only. Reject existing targets, links, source/open docs and unsafe
  locations. No automatic overwrite, direct path or handle, background/file
  access. Cancel/stale/failed authorization: no write or source change.
- [sample-text-import.json](../examples/sample-text-import.json):
  isolated `file_import`, explicit `picked_text` native single local ordinary
  .txt picker, UTF8 with optional BOM ≤256 KiB, reject invalid UTF8/NUL,
  hidden/protected/credential/profile paths and links. No arbitrary path or
  handle exposure. No picker fallback. Status/new tab only, no source mutation.
- [sample-clipboard-write.json](../examples/sample-clipboard-write.json):
  isolated `clipboard_write`, nonempty contiguous selection only, no NUL,
  input/output 256 KiB/1 MiB. Host preview identifies plugin, counts and escaped
  excerpt; separate confirmation before native clipboard request. Warns clipboard
  history may sync. Stale selection/revision/approval, cancel and macro recording
  prevent copy; no read/monitoring or background permission. A bridge request is
  not proof native paste succeeded.

## Verification and 中文摘要

Run `python3 -m unittest discover -s tests -v`, then
`python3 scripts/verify_preview_host.py /absolute/path/to/notepadcp` on a
compatible local source checkout. The probe installs all 16 fixtures with
the actual manager, compares seven exact host examples and tests declarations,
bounded inputs, permission gates and stale approval. It does not apply an
editor plan or contact any real file picker or clipboard.

最低兼容 **NotepadCP 0.3.6**，旧0.3.5 不使用以下新增字段。六份模板示例与七份主仓同名逐字节同步示例独立，版本是插件自身版本，原三份 starter 不变。所有敏感权限精确审核，不允许 DLL、后台回调、任意原生/网络/文件权限。

- [界面](../examples/preview-ui.json)：快捷键仅建议；工具栏最多4个、两套16行位图；右键 editor/selection 仅显示条件。
- [事件计数](../examples/preview-lifecycle-counter.json)及[历史](../examples/sample-event-history.json)：明确当前会话授权，旧六类/新十类，最近64类别及饱和u32计数/丢弃。无身份、正文、路径、实际光标位置、时间戳、回调；禁用、撤销、更新、卸载、重启清除；非完整审计。
- [静态面板](../examples/preview-panels.json)、[字段控件](../examples/sample-panel-controls.json)：最多2面板、6本插件命令按钮、8字段（文本≤256字符/布尔/枚举1–12/整数−10000…10000）。专属面板主动点击命令接收字段JSON≤16KiB，只读状态/新标签；关闭或授权变化清零、禁止任意控件/文档读取/快捷键直接调用和文件剪贴板混合权限。
- [配置](../examples/sample-settings.json)：最多8项布尔、枚举、小整数，按插件与setting ID持久化，禁用/撤销保留不可访问，卸载清理，类型/范围/枚举ID变化无效；仅主动读取自己的配置，不能访问其他配置/文档或写回。
- [上下文](../examples/preview-document-context.json)：当前行、连续选区或当前文档、固定元数据，无路径，256KiB/1MiB，非选区仅状态/新标签。
- [查找](../examples/preview-document-search.json)：固定 literal/regex 1–1024字节，≤2048 UTF-8 匹配，256KiB 扫描范围，next/all；无结果/零宽/超限拒绝，不改文档。
- [替换](../examples/sample-document-replace.json)：字面 replacement≤16KiB，不展开$1；[范围编辑](../examples/sample-document-edit.json)：独立权限，固定或受限无导入Wasm严格数组，1–128相对UTF-8半开字节范围，禁止重叠、重复插入及相邻端点插入、拆字符、NUL、无变化，输入256KiB/替换及结果各1MiB。宿主预览另行 Apply，源/选区/修订/授权/只读/宏等复核后一次撤销，不保存。
- [导出](../examples/preview-text-export.json)、[导入](../examples/sample-text-import.json)、[剪贴板](../examples/sample-clipboard-write.json)：仅主动用户选择新本地.txt或有界UTF8普通文本/确认后文本写入，不提供路径、句柄、任意磁盘/API、剪贴板读取；取消/失效不改源。输入256KiB、输出1MiB，禁止NUL、危险路径、既有目标覆盖，剪贴板另行确认并提示历史可能同步。

真实 manager 离线只验证提案、授权、声明与有限合成数据；不承诺真实桌面窗口、系统剪贴板粘贴或实际 picker/Apply 验收。
