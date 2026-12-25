#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline probe of the actual local v0.3.6+ plugin manager; no desktop or user profile."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
SYNCED=("sample-settings","sample-document-replace","sample-text-import","sample-clipboard-write",
        "sample-event-history","sample-panel-controls","sample-document-edit")
PROBE=r'''
use notepadcp_plugins::{PluginManager, CommandInput, CommandOutput, ContextMenu, DocumentEvent, SearchScope,
    PluginSettingsStore, PluginSettingValue, PanelControlValue, MAX_COMMAND_INPUT};
use serde_json::{Value,json};
use std::path::{Path,PathBuf};
fn parse(s:String)->Value {serde_json::from_str(&s).unwrap()}
fn main(){
 let mut args=std::env::args_os().skip(1).map(PathBuf::from);
 let root=args.next().unwrap();let profile=args.next().unwrap();
 let mut m=PluginManager::new();
 let mut files=vec![root.join("example-notepadcp-plugin.json"),root.join("example-paired-theme.json"),root.join("starter-wasm/examples/starter-wasm.json")];
 let mut examples:Vec<_>=std::fs::read_dir(root.join("examples")).unwrap().map(|x|x.unwrap().path()).filter(|p|p.extension().and_then(|s|s.to_str())==Some("json")).collect();
 examples.sort();files.extend(examples);assert_eq!(files.len(),16);
 for path in &files {
    let r=m.prepare_install(path).unwrap_or_else(|e|panic!("{}: {e}",path.display()));
    m.install_prepared(r,&profile).unwrap_or_else(|e|panic!("{}: {e}",path.display()));
    println!("Installed {}",path.file_name().unwrap().to_string_lossy());
 }
 assert!(m.theme("sample-night").is_some());assert!(m.theme("sample-day-night").is_some());
 assert_eq!(m.detect_language(Path::new("test.samplecfg")),Some("sample-config"));
 assert_eq!(m.run_command("sample.bold","hello 世界").unwrap(),"**hello 世界**");
 assert_eq!(m.run_command("template-wasm-starter.uppercase-ascii","hello 世界").unwrap(),"HELLO 世界");
 let upper=m.commands().find(|c|c.id=="template-preview-ui.uppercase").unwrap();
 assert_eq!(upper.context_menu,ContextMenu::Selection);assert!(upper.default_shortcut.is_some());
 let btn:Vec<_>=m.toolbar_buttons().into_iter().filter(|x|x.command_id.starts_with("template-preview-ui.")).collect();
 assert_eq!(btn.len(),2);let up=btn.iter().find(|b|b.command_id.ends_with(".uppercase")).unwrap();
 let br=btn.iter().find(|b|b.command_id.ends_with(".brackets")).unwrap();assert_eq!(up.light,up.dark);assert_ne!(br.light,br.dark);
 assert_eq!(m.run_command("template-preview-ui.uppercase","hello 世界").unwrap(),"HELLO 世界");
 assert_eq!(m.run_command("template-preview-ui.brackets","abc").unwrap(),"[abc]");
 let panels:Vec<_>=m.panels().filter(|p|p.plugin_id=="template-preview-panels").collect();assert_eq!(panels.len(),2);
 assert_eq!(m.run_command("template-preview-panels.lower","ABC").unwrap(),"abc");
 assert_eq!(m.run_context_command("template-preview-document-context.line",CommandInput::CurrentLine,"hi 世界").unwrap(),"HI 世界");
 assert!(m.run_context_command("template-preview-document-context.line",CommandInput::DocumentMetadata,"x").is_err());
 assert!(m.run_command("template-preview-document-context.line","x").is_err());
 assert_eq!(m.run_context_command("template-preview-document-context.document",CommandInput::SelectionOrDocument,"hi").unwrap(),"HI");
 let export="template-preview-text-export.uppercase";
 assert_eq!(m.commands().find(|c|c.id==export).unwrap().output,CommandOutput::SaveTextFile);
 assert_eq!(m.run_command(export,"hello 世界").unwrap(),"HELLO 世界");
 let search="template-preview-document-search.all-todo";
 assert_eq!(m.run_document_search(search,SearchScope::Document,"中TODO\r\nTODO",0).unwrap(),vec![3..7,9..13]);
 assert!(m.run_document_search(search,SearchScope::Selection,"TODO",0).is_err());
 let next="template-preview-document-search.next-todo";
 assert_eq!(m.run_document_search(next,SearchScope::Document,"TODO TODO",9).unwrap(),vec![0..4]);
 let replacement=m.plan_document_replace("document-replace-demo.todo",SearchScope::Document,"中TODO").unwrap();
 assert_eq!(replacement.replacement,"DONE");
 assert_eq!(m.plan_document_replace("document-replace-demo.numbers",SearchScope::Selection,"中42").unwrap().replacement,"$1");
 let imp=m.picked_text_authorization("text-import-demo.upper").unwrap();
 assert_eq!(m.run_picked_text(&imp,"abc中文").unwrap(),"ABC中文");
 assert!(m.run_picked_text(&imp,"\0").is_err());
 assert!(m.run_command("text-import-demo.upper","x").is_err());
 let (clip,txt)=m.prepare_clipboard_text("clipboard-example.copy","hello 中文").unwrap();
 assert_eq!(txt,"HELLO 中文");assert!(m.prepare_clipboard_text("clipboard-example.copy","").is_err());
 assert!(m.run_command("clipboard-example.copy","hello").is_err());
 let mut settings=PluginSettingsStore::default();
 let sfp=m.plugins().find(|p|p.id=="sample-settings").unwrap().fingerprint;
 assert_eq!(parse(m.run_settings_command("sample-settings.report",&settings).unwrap()),json!({"count":2,"enabled":true,"mode":"brief"}));
 assert!(!m.set_plugin_setting("sample-settings","wrong","count",PluginSettingValue::Integer(4),&mut settings));
 assert!(m.set_plugin_setting("sample-settings",&sfp,"count",PluginSettingValue::Integer(7),&mut settings));
 assert!(!m.set_plugin_setting("sample-settings",&sfp,"count",PluginSettingValue::Integer(9),&mut settings));
 assert_eq!(parse(m.run_settings_command("sample-settings.status",&settings).unwrap())["count"],7);
 let pid="sample-panel-controls";let report="sample-panel-controls.report";
 let mut panel=m.open_panel_session(pid,"form").unwrap();
 let default=json!({"message":"hello","enabled":false,"mode":"compact","count":2});
 assert_eq!(parse(m.run_panel_command(&panel,report).unwrap()),default);
 for (key,val) in [("message",PanelControlValue::Text("世界".into())),("enabled",PanelControlValue::Boolean(true)),("mode",PanelControlValue::Enum("pretty".into())),("count",PanelControlValue::Integer(7))]{
  m.set_panel_control(&mut panel,key,val).unwrap();
 }
 assert_eq!(parse(m.run_panel_command(&panel,report).unwrap()),json!({"message":"世界","enabled":true,"mode":"pretty","count":7}));
 assert!(m.set_panel_control(&mut panel,"count",PanelControlValue::Integer(11)).is_err());
 assert!(m.set_panel_control(&mut panel,"message",PanelControlValue::Text("a\nb".into())).is_err());
 assert!(m.run_panel_command(&panel,"sample-panel-controls.other").is_err());
 assert!(m.run_command(report,"private document").is_err());
 assert_eq!(parse(m.run_panel_command(&m.open_panel_session(pid,"form").unwrap(),report).unwrap()),default);
 let pfp=m.plugins().find(|p|p.id==pid).unwrap().fingerprint;
 assert!(!m.revoke_approval(pid,"wrong"));assert!(m.revoke_approval(pid,&pfp));
 assert!(!m.panel_session_current(&panel));assert!(m.run_panel_command(&panel,report).is_err());
 assert!(m.approve_existing(pid,&pfp));assert!(m.set_enabled(pid,true));
 assert!(!m.panel_session_current(&panel));
 let e="document-edit-demo.fixed";
 let edit=m.plan_document_edit(e,SearchScope::Selection,"中文").unwrap();
 assert_eq!(edit.edits,vec![(0..3,"好".into()),(6..6,"!".into())]);
 assert!(m.plan_document_edit(e,SearchScope::Selection,"x中中").is_err());
 assert!(m.plan_document_edit(e,SearchScope::Document,"中文").is_err());
 assert!(m.plan_document_edit(e,SearchScope::Selection,&"x".repeat(MAX_COMMAND_INPUT+1)).is_err());
 assert!(m.run_command(e,"中文").is_err());
 let efp=m.plugins().find(|p|p.id=="document-edit-demo").unwrap().fingerprint;
 assert!(!m.revoke_approval("document-edit-demo","wrong"));assert!(m.revoke_approval("document-edit-demo",&efp));
 assert!(m.edit_authorization(e).is_none());assert!(m.approve_existing("document-edit-demo",&efp));assert!(m.set_enabled("document-edit-demo",true));
 assert_ne!(m.edit_authorization(e).unwrap(),edit.authorization);
 assert!(m.run_picked_text(&imp,"abc").is_err());
 assert_ne!(m.clipboard_authorization("clipboard-example.copy").unwrap(),clip);
 dynamic_edit(&root,&profile);
 let id="lifecycle-history-example";let cmd="lifecycle-history-example.report";
 let old="template-preview-lifecycle-counter";let old_cmd="template-preview-lifecycle-counter.report";
 let fp=m.event_candidates().into_iter().find(|c|c.0==id).unwrap().2;
 let ofp=m.event_candidates().into_iter().find(|c|c.0==old).unwrap().2;
 m.record_event(DocumentEvent::DocumentOpened);assert!(m.run_command(cmd,"hidden").is_err());
 assert!(!m.grant_events(id,"wrong"));assert!(m.grant_events(id,&fp));assert!(m.grant_events(old,&ofp));
 assert!(!m.records_event_history(old));assert!(m.records_event_history(id));
 let categories=[(DocumentEvent::DocumentNew,"document_new"),(DocumentEvent::DocumentOpened,"document_opened"),
 (DocumentEvent::DocumentActivated,"document_activated"),(DocumentEvent::DocumentSaved,"document_saved"),
 (DocumentEvent::DocumentChanged,"document_changed"),(DocumentEvent::DocumentClosed,"document_closed"),
 (DocumentEvent::DocumentSelectionChanged,"document_selection_changed"),(DocumentEvent::DocumentLanguageChanged,"document_language_changed"),
 (DocumentEvent::DocumentDirtyChanged,"document_dirty_changed"),(DocumentEvent::DocumentReadOnlyChanged,"document_read_only_changed")];
 for _ in 0..7 {for (event,_) in categories {m.record_event(event);}}
 let raw=m.run_command(cmd,"private source").unwrap();assert!(!raw.contains("private source"));
 let v=parse(raw);assert_eq!(v.as_object().unwrap().len(),4);assert_eq!(v["discarded"],6);
 assert_eq!(v["recent"],json!(categories.iter().cycle().skip(6).take(64).map(|(_,key)|*key).collect::<Vec<_>>()));
 for (_,key) in categories {assert_eq!(v["counts"][key],7);}
 assert!(m.run_command(old_cmd,"private source").unwrap().contains("document_opened: 7"));
 m.revoke_events(id);assert!(m.run_command(cmd,"").is_err());assert!(m.grant_events(id,&fp));
 assert_eq!(parse(m.run_command(cmd,"").unwrap())["recent"],json!([]));
 assert!(m.set_enabled(id,false));assert!(m.set_enabled(id,true));assert!(!m.events_granted(id));
 let mut restarted=PluginManager::new();assert!(restarted.load_dir(&profile).is_empty());assert!(restarted.run_command(cmd,"").is_err());
 m.uninstall(id).unwrap();assert!(!m.grant_events(id,&fp));
 println!("16 real manifests: old Wasm, UI masks, panels/context, export proposal, search/replace, settings, picked text, clipboard proposal, panel state, fixed range plan, 10/64 event history and revocation verified.");
}
fn dynamic_edit(root:&Path,profile:&Path){
    // Synthetic guest returns a plan based on the first input byte; no imports.
    fn hex_wat(a:&str,b:&str)->String{
        let escape=|s:&str|s.bytes().map(|v|format!("\\{v:02x}")).collect::<String>();
        let wat=format!(r#"(module
            (memory (export "memory") 2)
            (data (i32.const 65536) "{a}")
            (data (i32.const 66048) "{b}")
            (func (export "ncp_buffer") (result i32) i32.const 0)
            (func (export "ncp_capacity") (result i32) i32.const 65536)
            (func (export "plan") (param i32) (result i32)
              i32.const 0 i32.load8_u i32.const 228 i32.eq
              if (result i32)
                i32.const 0 i32.const 65536 i32.const {na} memory.copy i32.const {na}
              else
                i32.const 0 i32.const 66048 i32.const {nb} memory.copy i32.const {nb}
              end))"#,a=escape(a),b=escape(b),na=a.len(),nb=b.len());
        wat::parse_str(wat).unwrap().iter().map(|v|format!("{v:02x}")).collect()
    }
    let good=r#"[{"start":0,"end":3,"replacement":"好"},{"start":6,"end":6,"replacement":"!"}]"#;
    let alt=r#"[{"start":0,"end":1,"replacement":"X"}]"#;
    let source=root.join("examples/sample-document-edit.json");
    let mut serial=0;
    let mut make=|a:&str|{
        serial+=1;
        let folder=profile.join(format!("guest-{serial}"));
        std::fs::create_dir_all(&folder).unwrap();
        let mut v:Value=serde_json::from_slice(&std::fs::read(&source).unwrap()).unwrap();
        v["wasm_hex"]=json!(hex_wat(a,alt));
        v["commands"][0]["action"]=json!({"op":"wasm_edit_ranges","scope":"selection","export":"plan"});
        let src=folder.join("module.json");std::fs::write(&src,v.to_string()).unwrap();
        let mut guest=PluginManager::new();guest.install(&src,&folder.join("installed")).unwrap();guest
    };
    let cmd="document-edit-demo.fixed";
    let m=make(good);
    assert_eq!(m.plan_document_edit(cmd,SearchScope::Selection,"中文").unwrap().edits,vec![(0..3,"好".into()),(6..6,"!".into())]);
    assert_eq!(m.plan_document_edit(cmd,SearchScope::Selection,"abc").unwrap().edits,vec![(0..1,"X".into())]);
    for invalid in [r#"[]"#,r#"[{"start":0,"end":1,"replacement":"x"}]"#,r#"[{"start":0,"start":1,"end":3,"replacement":"x"}]"#,r#"[{"start":0,"end":3,"replacement":"x","extra":true}]"#,r#"[{"start":0,"end":3,"replacement":"\u0000"}]"#]{
        assert!(make(invalid).plan_document_edit(cmd,SearchScope::Selection,"中文").is_err());
    }
    println!("Dynamic input-dependent import-free Wasm plans and malformed outputs verified.");
}

'''
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("host",type=Path)
    args=p.parse_args()
    host=args.host.resolve(strict=True)
    dependency=host/"crates/plugins"
    if not (dependency/"Cargo.toml").is_file():p.error("local compatible NotepadCP source checkout required")
    for name in SYNCED:
        file=name+".json"
        if (ROOT/"examples"/file).read_bytes()!=(host/"crates/plugin-sdk/examples"/file).read_bytes():
            p.error(f"synced sample differs: {file}")
        print("Byte-identical host sample:",file,flush=True)
    with tempfile.TemporaryDirectory(prefix="notepadcp-template-probe-") as d:
        t=Path(d);(t/"src").mkdir();(t/"src/main.rs").write_text(PROBE)
        (t/"Cargo.toml").write_text('[package]\nname="ncp-template-host-probe"\nversion="0.0.0"\nedition="2021"\n[dependencies]\nnotepadcp-plugins={path='+json.dumps(str(dependency))+'}\nserde_json="1"\nwat="1"\n')
        if (host/"Cargo.lock").is_file():(t/"Cargo.lock").write_bytes((host/"Cargo.lock").read_bytes())
        subprocess.run(["cargo","run","--offline","--manifest-path",str(t/"Cargo.toml"),"--",str(ROOT),str(t/"profile")],check=True,cwd=t)
if __name__=="__main__":main()
