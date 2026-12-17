/* Portable edition. The cabinet shares a single WebGL context with the set. */
#cabinet[open]{width:100vw;max-width:none;height:100vh;height:100dvh;max-height:none;background:#101a19;inset:0;border:0;margin:0}
.kit-panel{display:grid;grid-template-columns:1fr clamp(280px,23vw,363px);grid-template-rows:60px minmax(0,1fr);height:100%;overflow:hidden}
.kit-panel header,.kit-change,.kit-selection,.kit-motion,.kit-shade{display:flex;align-items:center;gap:12px}
.kit-panel header{grid-column:1/-1;padding:0 24px;border-bottom:1px solid var(--hair)}
.kit-panel .brand{font:18px var(--serif);letter-spacing:.1em}
.kit-kind{color:var(--fade);font:12px var(--mono);letter-spacing:.04em}
.kit-panel header button{margin-left:auto;color:var(--ice);font-size:14px}
.scoutTop .pack-open{font-size:14px;color:var(--ice);gap:10px}
.scoutTop .pack-open b{font:12px var(--mono)}
#turntable{position:relative;isolation:isolate;min-height:0;background:radial-gradient(closest-side at 50% 51%,#3b5050,#223331 75%,#1e2929 98%,#1b2827 153%);overflow:hidden;touch-action:none;user-select:none}
#turntable:before{position:absolute;content:'';top:80%;left:16%;width:68%;height:13%;background:radial-gradient(closest-side,#060b0bb5,#0000);filter:blur(5px);z-index:-1}
#turntable canvas{position:absolute;left:0;top:0;width:100%;height:100%;touch-action:none;cursor:grab}
#turntable #rig{pointer-events:none}
#turntable canvas:active{cursor:grabbing}
#kit-tools{padding:24px;overflow:auto;display:flex;gap:18px;flex-direction:column;border-left:1px solid var(--hair)}
#kit-tools .kit-selection{align-items:stretch;flex-direction:column}
.kit-selection select,#kit-act{font-size:14px;height:43px;background:#151d1a;border:1px solid var(--hair);color:var(--ink)}
#kitQuick,.kit-change,.kit-motion,.kit-shade{display:flex;gap:6px;align-items:center}
#kitQuick{flex-wrap:wrap}
#kitQuick button,.kit-shade button,.kit-motion button,.kit-change button,#different button{font-size:13px;border:1px solid var(--hair);background:#1d2927;border-radius:3px;height:40px;padding:0 12px}
#kitQuick button{font-size:12px;height:32px;white-space:nowrap}
#kitQuick button:hover,.kit-panel button:hover{color:var(--amber);border-color:var(--amber)}
#kitQuick button[aria-pressed=true],.kit-panel button[aria-pressed=true]{color:#172624;background:#d8d9c9;border-color:#dfd7c4}
.kit-motion button,.kit-shade button,#kit-act{flex:1;white-space:nowrap;padding:0 6px}
.kit-change{justify-content:space-between;color:var(--weak);font:13px var(--mono);letter-spacing:.08em}
.kit-legend{position:absolute;top:24px;left:30px;text-shadow:0 1px 5px #090c0d;pointer-events:none}
#kit-id{color:var(--amber);font:15px var(--mono);letter-spacing:.1em}
#kit-title{font:25px var(--serif);margin:8px 0;letter-spacing:.05em}
#kit-meta,#notes{color:var(--weak);font-size:13px;line-height:1.85}
#notes{color:var(--fade)}
#kit-voice{position:absolute;bottom:24px;left:28px;max-width:min(72%,510px);color:var(--cream);font-size:13px;background:#0a1313a6;border-radius:3px;padding:8px 15px;pointer-events:none;line-height:1.8}
#kit-voice:empty{display:none}
#different{position:absolute;right:16px;bottom:20px;display:flex;gap:3px}
#different button{height:38px;width:38px;font:20px var(--sans);padding:0;background:#0f1b1ccc}
#cabinet .kit-change button{width:54px}
@media(max-width:740px){
 .scoutTop .pack-open{font-size:13px;gap:5px}
 .scoutTop .pack-open b{display:none}
 .kit-panel header{padding:0 14px;gap:13px}
 .kit-kind{font-size:11px}
 .kit-panel header button{font-size:13px}
 .kit-panel{grid-template-columns:100%;grid-template-rows:51px minmax(0,1fr) auto}
 .kit-legend{left:16px;top:14px}
 #kit-id{font-size:12px}
 #kit-title{font-size:18px;margin:3px 0}
 #kit-meta{font-size:11px}
 #kit-voice{left:12px;bottom:12px;max-width:calc(100% - 72px);font-size:11px;padding:6px 8px}
 #different{right:10px;bottom:12px;flex-direction:column}
 #different button{height:33px;width:33px}
 #kit-tools{padding:11px 12px calc(10px + env(safe-area-inset-bottom));display:grid;grid-template-columns:1fr 1.16fr;gap:8px;border-left:0;border-top:1px solid var(--hair)}
 #kit-tools .kit-selection{grid-column:1/-1;display:flex;flex-direction:row;gap:6px}
 .kit-selection select,#kit-act{font-size:13px;flex:1;height:38px}
 #kit-tools #asset{flex:2}
 #kitQuick{grid-column:1/-1;flex-wrap:nowrap;overflow:auto;scrollbar-width:none}
 #kitQuick button{height:33px;padding:0 10px;flex-shrink:0}
 #cabinet .kit-change button{height:36px;width:33px}
 #kit-count{font-size:11px;white-space:nowrap}
 .kit-change{gap:2px}
 .kit-motion,.kit-shade{gap:4px}
 .kit-shade button{height:36px;font-size:12px}
 .kit-motion{grid-column:1/-1}
 .kit-motion button{height:36px}
 #notes{display:none}
}
@media(max-height:520px){
 .kit-panel{grid-template-columns:minmax(0,1fr) 249px;grid-template-rows:41px minmax(0,1fr)}
 #kit-tools{display:flex;gap:9px;padding:12px}
 #kit-tools .kit-selection{flex-direction:column}
 .kit-legend{left:15px;top:9px}
 #kit-meta,#kit-voice,#notes{display:none}
 #kit-title{font-size:15px;margin:3px 0}
 #different{bottom:8px;right:8px;flex-direction:row}
 #different button{height:29px;width:29px}
 #kitQuick{flex-wrap:nowrap;overflow:auto;min-height:34px;scrollbar-width:none}
 #kitQuick button{flex-shrink:0}
}
@media(max-width:740px) and (min-height:521px){
 .kit-legend{display:grid;grid-template-columns:auto 1fr;align-items:baseline;gap:2px 12px;max-width:calc(100% - 24px)}
 #kit-meta{grid-column:1/-1;font-size:11px}
 #kit-title{font-size:17px;margin:0;line-height:1.46}
}
@media(max-width:355px) and (max-height:710px){#kit-voice{font-size:10px;line-height:1.5}}
