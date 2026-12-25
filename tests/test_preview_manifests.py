# SPDX-License-Identifier: MIT
"""Check SDK fixtures; the Rust host remains the authoritative validator."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
ID = re.compile(r"[a-z][a-z0-9._-]{0,63}\Z")
SYNCED = {
    "sample-settings", "sample-document-replace", "sample-text-import",
    "sample-clipboard-write", "sample-event-history", "sample-panel-controls",
    "sample-document-edit",
}
AUTHORED = {
    "preview-ui", "preview-lifecycle-counter", "preview-panels",
    "preview-document-context", "preview-text-export", "preview-document-search",
}
OLD_EVENTS = {"document_new", "document_opened", "document_activated",
              "document_saved", "document_changed", "document_closed"}
ALL_EVENTS = OLD_EVENTS | {"document_selection_changed", "document_language_changed",
                          "document_dirty_changed", "document_read_only_changed"}

def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate field {key}")
        result[key] = value
    return result

def read(name):
    raw = (EXAMPLES / (name + ".json")).read_bytes()
    if len(raw) > 256 * 1024:
        raise ValueError("manifest size")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)

def permission_set(m):
    p = {"commands"}
    for field, role in (("events","events"),("panels","panels"),("settings","plugin_settings")):
        if m.get(field): p.add(role)
    for c in m["commands"]:
        inp, out, op = c.get("input","selection"), c.get("output","replace_selection"), c["action"]["op"]
        if inp in ("current_line","selection_or_document","document_metadata"): p.add("document_context")
        if inp == "panel_state": p.add("panel_state")
        if inp == "picked_text": p.add("file_import")
        if out == "save_text_file": p.add("file_export")
        if out == "copy_text": p.add("clipboard_write")
        if op == "find_matches": p.add("document_search")
        if op == "replace_matches": p.add("document_replace")
        if op == "edit_ranges": p.add("document_edit")
    return p

def check_mask(rows):
    if len(rows)!=16 or not all(re.fullmatch(r"[0-9a-fA-F]{1,4}",s) for s in rows) or not any(int(s,16) for s in rows):
        raise ValueError("toolbar mask")

def check_edits(edits):
    if not 1<=len(edits)<=128: raise ValueError("edit count")
    previous=None; total=0
    for e in edits:
        if set(e)!={"start","end","replacement"} or type(e["start"]) is not int or type(e["end"]) is not int or not isinstance(e["replacement"],str):
            raise ValueError("edit record")
        a,b=e["start"],e["end"]
        if not 0<=a<=b<=256*1024 or "\0" in e["replacement"]: raise ValueError("range")
        if previous and (previous[1]>a or (previous[1]==a and (previous[0]==previous[1] or a==b))):
            raise ValueError("overlap")
        total+=len(e["replacement"].encode("utf-8"));previous=(a,b)
    if total>1024*1024: raise ValueError("replacement budget")

class Preview(unittest.TestCase):
    def test_exact_inventory_and_manifest_common_shape(self):
        self.assertEqual({p.stem for p in EXAMPLES.glob("*.json")}, SYNCED|AUTHORED)
        ids=set()
        for name in SYNCED|AUTHORED:
            m=read(name);self.assertEqual(m["format"],"notepadcp-plugin")
            self.assertRegex(m["id"],ID);self.assertNotIn(m["id"],ids);ids.add(m["id"])
            self.assertEqual(m["version"],"1.0.0" if name in SYNCED else "0.1.0-preview.1")
            self.assertEqual(set(m["permissions"]),permission_set(m))
            self.assertEqual(len(m["permissions"]),len(set(m["permissions"])))
            cs=[c["id"] for c in m["commands"]]
            self.assertTrue(1<=len(cs)<=32);self.assertEqual(len(cs),len(set(cs)))
            for c in cs:self.assertRegex(c,ID);self.assertTrue(c.startswith(m["id"]+"."))
            self.assertNotIn("wasm_hex",m)

    def test_ui_masks_and_context(self):
        m=read("preview-ui");a,b=m["commands"]
        self.assertEqual(a["context_menu"],"selection");self.assertEqual(b["context_menu"],"editor")
        self.assertEqual(set(a["toolbar"]),{"light"});self.assertNotEqual(b["toolbar"]["light"],b["toolbar"]["dark"])
        for c in m["commands"]:
            for rows in c["toolbar"].values():check_mask(rows)
        for rows in (["0"]*16,["1"]*15,["10000"]*16):
            with self.assertRaises(ValueError):check_mask(rows)

    def test_legacy_counter(self):
        m=read("preview-lifecycle-counter");self.assertEqual(set(m["events"]),OLD_EVENTS)
        self.assertEqual(m["commands"][0]["action"],{"op":"report_event_summary"})

    def test_history_explicit_and_all_categories(self):
        m=read("sample-event-history");self.assertEqual(set(m["events"]),ALL_EVENTS)
        self.assertEqual(len(m["events"]),10);self.assertEqual(m["commands"][0]["action"],{"op":"report_event_history"})
        self.assertEqual(m["commands"][0]["output"],"new_document")

    def test_panels_local_references(self):
        m=read("preview-panels");ids={c["id"] for c in m["commands"]}
        self.assertEqual(len(m["panels"]),2)
        for panel in m["panels"]:
            self.assertTrue(1<=len(panel["buttons"])<=6);self.assertTrue(set(panel["buttons"])<=ids)

    def test_context_inputs_nonmutating(self):
        m=read("preview-document-context")
        self.assertEqual({c["input"] for c in m["commands"]},{"current_line","selection_or_document","document_metadata"})
        self.assertTrue(all(c["output"] in ("status","new_document") for c in m["commands"]))

    def test_text_export_create_only_fixture(self):
        c=read("preview-text-export")["commands"][0]
        self.assertEqual((c["input"],c["output"],c["action"]["op"]),("selection","save_text_file","uppercase"))

    def test_search_fixed_patterns_scopes(self):
        m=read("preview-document-search");self.assertEqual({c["action"]["select"] for c in m["commands"]},{"all","next"})
        for c in m["commands"]:
            self.assertEqual(c["output"],"select_matches");self.assertTrue(1<=len(c["action"]["pattern"].encode())<=1024)

    def test_settings_schema(self):
        m=read("sample-settings");self.assertEqual({x["type"] for x in m["settings"]},{"boolean","enum","integer"})
        self.assertTrue(all(c["input"]=="plugin_settings" and c["output"] in ("status","new_document") for c in m["commands"]))

    def test_replacement_literal_dollar(self):
        m=read("sample-document-replace")
        self.assertEqual(m["commands"][1]["action"]["replacement"],"$1")
        self.assertTrue(all(c["output"]=="preview_replace" for c in m["commands"]))

    def test_picked_text_only(self):
        m=read("sample-text-import");self.assertTrue(all(c["input"]=="picked_text" and c["output"] in ("status","new_document") for c in m["commands"]))

    def test_clipboard_isolated_selection(self):
        m=read("sample-clipboard-write");self.assertEqual(set(m["permissions"]),{"commands","clipboard_write"})
        self.assertTrue(all(c.get("input","selection")=="selection" and c["output"]=="copy_text" for c in m["commands"]))

    def test_panel_control_types_and_unique_ownership(self):
        m=read("sample-panel-controls");self.assertEqual({c["type"] for c in m["panels"][0]["controls"]},{"text","boolean","enum","integer"})
        ids=[b for p in m["panels"] for b in p["buttons"]]
        self.assertCountEqual(ids,[c["id"] for c in m["commands"]])
        self.assertTrue(all(c["input"]=="panel_state" and c["output"] in ("status","new_document") and "toolbar" not in c and "context_menu" not in c and "default_shortcut" not in c for c in m["commands"]))

    def test_edit_exact_ranges_and_negative_validation(self):
        c=read("sample-document-edit")["commands"][0];self.assertEqual(c["output"],"preview_edit")
        self.assertEqual(c["action"]["scope"],"selection");check_edits(c["action"]["edits"])
        for ranges in ([],[{"start":4,"end":2,"replacement":"x"}],[{"start":0,"end":3,"replacement":"x"},{"start":3,"end":3,"replacement":"!"}],[{"start":0,"end":1,"replacement":"\0"}],[{"start":i*2,"end":i*2,"replacement":"x"} for i in range(129)]):
            with self.assertRaises(ValueError):check_edits(ranges)

    def test_old_examples_unchanged_shape(self):
        for name in ("example-notepadcp-plugin.json","example-paired-theme.json","starter-wasm/examples/starter-wasm.json"):
            m=json.loads((ROOT/name).read_text());self.assertFalse(set(m["permissions"])-{"commands","themes","syntax"})
            self.assertFalse({"events","settings","panels"}&m.keys())

    def test_docs_and_compatibility(self):
        for name in ("README.md","README.zh-CN.md","docs/sdk-preview.md"):
            text=(ROOT/name).read_text()
            self.assertIn("0.3.6",text);self.assertIn("0.3.5",text)
            for example in SYNCED|AUTHORED:self.assertIn(example+".json",text)
        self.assertIn("sample-document-edit.json",(ROOT/".agent/skills/notepadcp-plugin/SKILL.md").read_text())
