#!/usr/bin/env python3
"""
RouteX - Smart Delivery Route Optimizer
=======================================
Single-file app. Run with:   python routex_delivery_optimizer.py

* Python standard library only (http.server) hosts the page on localhost.
* All HTML / CSS / JavaScript is embedded below in HTML_PAGE.
* K-Means (farthest-first init), Nearest Neighbour and 2-Opt are implemented
  from scratch in JavaScript and executed live in the browser on YOUR input.
* Distances are straight-line (Euclidean) estimates, NOT road distances.
  The map is a custom coordinate map, NOT a live Google Maps road map.
"""
import http.server
import socketserver
import threading
import webbrowser
import sys

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RouteX – Smart Delivery Route Optimizer</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231a73e8'/%3E%3Cpath d='M8 22 L16 8 L24 22 L16 18Z' fill='white'/%3E%3C/svg%3E">
<style>
:root{
  --bg:#0a1020; --panel:#0f172a; --card:#141e36; --card2:#192544; --line:#26355a;
  --text:#e6ecf8; --mut:#8a9bc0; --blue:#3b82f6; --cyan:#22d3ee; --green:#10b981;
  --nav:#0b7a43; --appbar:#3f51b5; --route:#1a73e8; --eta:#e8710a; --red:#f43f5e; --amber:#f59e0b;
  --r:16px; --shadow:0 10px 30px rgba(0,0,0,.35);
}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--text);font-family:"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-size:15px}
button,input,select{font:inherit;color:inherit}
h1,h2,h3,h4{margin:0;font-weight:650;letter-spacing:-.01em}
.app{display:grid;grid-template-columns:240px 1fr;min-height:100vh;position:relative;z-index:1}
#bgCars{position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none}
.side{background:linear-gradient(180deg,#0c1428,#0a1020);border-right:1px solid var(--line);padding:22px 16px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column;gap:6px}
.logo{display:flex;align-items:center;gap:12px;padding:4px 8px 22px}
.logo-mark{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,var(--blue),var(--cyan));display:grid;place-items:center;box-shadow:0 6px 18px rgba(34,211,238,.35)}
.logo b{font-size:21px;letter-spacing:.2px}.logo small{display:block;color:var(--mut);font-size:11.5px;margin-top:1px}
.nav-btn{display:flex;align-items:center;gap:12px;background:none;border:0;color:var(--mut);padding:12px 14px;border-radius:12px;cursor:pointer;text-align:left;transition:.2s;font-weight:550}
.nav-btn svg{width:20px;height:20px;flex:none}
.nav-btn:hover{background:rgba(59,130,246,.1);color:var(--text)}
.nav-btn.on{background:linear-gradient(90deg,rgba(59,130,246,.28),rgba(34,211,238,.08));color:#fff;box-shadow:inset 3px 0 0 var(--cyan)}
.side-foot{margin-top:auto;color:var(--mut);font-size:12px;line-height:1.5;padding:10px;border:1px dashed var(--line);border-radius:12px}
main{padding:26px 30px 60px;min-width:0}
.tab{display:none}.tab.on{display:block;animation:fade .35s ease}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.head{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:20px}
.head h1{font-size:28px}.head p{margin:6px 0 0;color:var(--mut);max-width:760px;line-height:1.5}
.card{background:rgba(20,30,54,.88);backdrop-filter:blur(3px);border:1px solid var(--line);border-radius:var(--r);padding:20px;box-shadow:var(--shadow)}
.card h3{font-size:16px;margin-bottom:14px;display:flex;align-items:center;gap:8px}
.grid{display:grid;gap:16px}
.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}
.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}
label.f{display:flex;flex-direction:column;gap:6px;font-size:12.5px;color:var(--mut)}
.in,select.in{background:#0c1530;border:1px solid var(--line);border-radius:10px;padding:10px 12px;color:var(--text);width:100%;outline:none;transition:.15s}
.in:focus{border-color:var(--cyan);box-shadow:0 0 0 3px rgba(34,211,238,.15)}
.in.bad{border-color:var(--red);box-shadow:0 0 0 3px rgba(244,63,94,.18)}
.btn{border:1px solid var(--line);background:var(--card2);padding:10px 16px;border-radius:11px;cursor:pointer;transition:.18s;font-weight:560;display:inline-flex;align-items:center;gap:8px}
.btn:hover:not(:disabled){border-color:var(--cyan);transform:translateY(-1px)}
.btn:disabled{opacity:.4;cursor:not-allowed}
.btn.pri{background:linear-gradient(135deg,var(--blue),#06b6d4);border:0;color:#fff}
.btn.grn{background:linear-gradient(135deg,#059669,var(--green));border:0;color:#fff}
.btn.big{padding:16px 34px;font-size:17px;border-radius:14px;letter-spacing:.4px;box-shadow:0 10px 28px rgba(34,211,238,.28)}
.btn.dng:hover:not(:disabled){border-color:var(--red);color:#fecdd3}
.toolbar{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0}
.tbl-wrap{overflow-x:auto;border-radius:12px;border:1px solid var(--line)}
table{border-collapse:collapse;width:100%;font-size:14px}
th{background:#0f1a36;color:var(--mut);font-weight:600;text-align:left;padding:10px;font-size:12.5px;white-space:nowrap}
td{padding:7px 8px;border-top:1px solid var(--line)}
#locBody td .in{padding:8px 9px;min-width:70px}
#locBody td:nth-child(2) .in{min-width:150px}
td.idx{color:var(--mut);width:34px;text-align:center}
.icon-btn{background:none;border:0;color:var(--mut);cursor:pointer;font-size:16px;padding:6px 9px;border-radius:8px}
.icon-btn:hover{background:rgba(244,63,94,.15);color:var(--red)}
.chips{display:flex;gap:10px;flex-wrap:wrap}
.chip{background:#0c1530;border:1px solid var(--line);border-radius:999px;padding:7px 14px;font-size:13px;color:var(--mut)}
.chip b{color:var(--text);margin-left:4px}
.alert{border-radius:12px;padding:12px 16px;margin-top:14px;font-size:14px;line-height:1.5;display:none}
.alert.err{display:block;background:rgba(244,63,94,.12);border:1px solid rgba(244,63,94,.5);color:#fecdd3}
.note{color:var(--mut);font-size:12.5px;line-height:1.55;margin-top:10px}
.cta{display:flex;justify-content:center;margin-top:26px}
.spin{width:18px;height:18px;border:3px solid rgba(255,255,255,.35);border-top-color:#fff;border-radius:50%;animation:rot .8s linear infinite;display:none}
.loading .spin{display:inline-block}@keyframes rot{to{transform:rotate(360deg)}}
.toasts{position:fixed;right:18px;bottom:18px;display:flex;flex-direction:column;gap:10px;z-index:99}
.toast{background:#101a33;border:1px solid var(--line);border-left:4px solid var(--cyan);padding:12px 16px;border-radius:10px;box-shadow:var(--shadow);max-width:340px;animation:fade .3s}
.toast.err{border-left-color:var(--red)}.toast.warn{border-left-color:var(--amber)}.toast.ok{border-left-color:var(--green)}

/* ---------- Navigator ---------- */
.stage{display:none}.stage.on{display:block;animation:fade .4s}
.empty{text-align:center;padding:70px 20px;color:var(--mut)}
.empty svg{width:70px;height:70px;opacity:.6;margin-bottom:10px}
.stageA{position:relative;height:430px;border-radius:var(--r);overflow:hidden;background:linear-gradient(180deg,#0b1a3a,#0a1020 60%);border:1px solid var(--line)}
.stageA h2{position:absolute;top:26px;width:100%;text-align:center;font-size:24px}
.stageA p{position:absolute;top:64px;width:100%;text-align:center;color:var(--mut);margin:0}
.lane{position:absolute;left:0;right:0;height:62px;background:#1c2540;border-top:2px solid #2d3b63;border-bottom:2px solid #2d3b63}
.lane::before{content:"";position:absolute;left:0;right:0;top:50%;height:3px;background:repeating-linear-gradient(90deg,#e8c547 0 26px,transparent 26px 52px);animation:dash 1s linear infinite}
@keyframes dash{to{background-position:-52px 0}}
.truck{position:absolute;top:-12px;left:-120px;width:110px;height:62px;color:var(--c);filter:drop-shadow(0 6px 10px rgba(0,0,0,.5));animation:drive 3s cubic-bezier(.45,.05,.55,.95) forwards;animation-delay:var(--d)}
.truck span{position:absolute;left:8px;top:2px;font-weight:800;font-size:13px;color:#fff}
@keyframes drive{from{left:-130px}to{left:calc(100% + 20px)}}
.stageB{display:grid;grid-template-columns:1.1fr 1fr;gap:16px}
.scan{position:relative;background:#0b1530;border:1px solid var(--line);border-radius:var(--r);overflow:hidden;min-height:340px}
.scan svg{width:100%;display:block}
.scanline{position:absolute;top:0;bottom:0;width:90px;left:-90px;background:linear-gradient(90deg,transparent,rgba(34,211,238,.35),transparent);border-right:2px solid var(--cyan);animation:scanx 2.4s ease-in-out infinite alternate}
@keyframes scanx{to{left:calc(100% - 90px)}}
.bar{height:10px;border-radius:99px;background:#0c1530;overflow:hidden;border:1px solid var(--line)}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--blue),var(--cyan));transition:width .35s}
.bar.done i{background:linear-gradient(90deg,#059669,var(--green))}
.prow{margin:14px 0}.prow div.l{display:flex;justify-content:space-between;font-size:13.5px;margin-bottom:6px}
.status{font-size:19px;font-weight:650;color:var(--cyan);min-height:28px}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}
.stat{background:#0c1530;border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.stat small{display:block;color:var(--mut);font-size:11.5px}.stat b{font-size:17px}
.log{background:#070d1c;border:1px solid var(--line);border-radius:10px;padding:10px;height:96px;overflow:auto;font:12px/1.55 Consolas,monospace;color:#7fe3b3;margin-top:12px}

.navwrap{display:grid;grid-template-columns:1fr 340px;gap:16px;align-items:start}
.phone{border-radius:18px;overflow:hidden;border:1px solid var(--line);box-shadow:var(--shadow);background:#fff}
.appbar{background:var(--appbar);color:#fff;display:flex;align-items:center;justify-content:space-between;padding:10px 16px;font-size:13.5px;font-weight:600;gap:10px;flex-wrap:wrap}
.appbar select{background:rgba(255,255,255,.18);border:0;color:#fff;border-radius:6px;padding:5px 8px}
.appbar select option{color:#111}
.mapbox{position:relative;background:#e8eaed;aspect-ratio:1000/640;min-height:380px;user-select:none}
#mapSvg{width:100%;height:100%;display:block;cursor:grab;touch-action:none}
#mapSvg.drag{cursor:grabbing}
.banner{position:absolute;left:10px;right:10px;top:10px;background:var(--nav);color:#fff;border-radius:10px;padding:10px 14px;box-shadow:0 4px 14px rgba(0,0,0,.3);display:flex;align-items:center;gap:12px;z-index:3;pointer-events:none}
.banner .badge{background:#fff;color:#0b7a43;font-weight:800;border-radius:6px;padding:4px 9px;font-size:15px;border:2px solid #0b7a43}
.banner .t1{font-size:19px;font-weight:650;line-height:1.15}.banner .t2{font-size:13.5px;opacity:.92;margin-top:2px}
.etabox{position:absolute;left:0;right:0;bottom:0;background:#fff;color:#202124;padding:10px 18px;display:flex;justify-content:space-between;align-items:center;z-index:3;border-top:1px solid #dadce0;gap:12px}
.etabox .eta{color:var(--eta);font-size:26px;font-weight:700}.etabox .sub{color:#5f6368;font-size:13.5px}
.dots{display:flex;gap:8px}
.rbtn{width:40px;height:40px;border-radius:50%;border:0;background:#fff;color:#1a73e8;box-shadow:0 2px 8px rgba(0,0,0,.3);cursor:pointer;font-size:20px;font-weight:700;display:grid;place-items:center}
.rbtn:hover{background:#f1f3f4}
.zoomc{position:absolute;right:12px;top:92px;display:flex;flex-direction:column;gap:8px;z-index:3}
.recenter{position:absolute;left:12px;bottom:78px;background:#fff;color:#1a73e8;border:0;border-radius:20px;padding:8px 14px;font-weight:600;box-shadow:0 2px 8px rgba(0,0,0,.3);cursor:pointer;z-index:3}
.mapnote{position:absolute;right:62px;top:96px;background:rgba(255,255,255,.85);color:#5f6368;font-size:11px;padding:3px 8px;border-radius:6px;z-index:3;pointer-events:none}
.ctrls{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px;align-items:center}
.side-col{display:flex;flex-direction:column;gap:16px}
.legend .lg{display:flex;align-items:center;gap:10px;font-size:13px;margin:7px 0;color:var(--mut)}
.sw{width:22px;height:6px;border-radius:4px;flex:none}
.cmpbar{margin:9px 0;font-size:13px}.cmpbar .l{display:flex;justify-content:space-between;color:var(--mut);margin-bottom:4px}
.cmpbar .b{height:9px;background:#0c1530;border-radius:9px;overflow:hidden}.cmpbar .b i{display:block;height:100%;border-radius:9px}
.info h4{font-size:16px;margin-bottom:8px}.info dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:0;font-size:13.5px}
.info dt{color:var(--mut)}.info dd{margin:0;font-weight:560}
.stopl{cursor:pointer}.stopl:hover circle{stroke:#202124}
.mlabel{font-size:11.5px;font-weight:600;fill:#3c4043;paint-order:stroke;stroke:#fff;stroke-width:3.5px;pointer-events:none}

/* ---------- Details ---------- */
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin-bottom:18px}
.kpi{background:linear-gradient(160deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:var(--r);padding:16px}
.kpi small{color:var(--mut);display:block;margin-bottom:6px}.kpi b{font-size:24px}.kpi span{color:var(--mut);font-size:12.5px;margin-left:4px}
.vcards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin-bottom:18px}
.vcard{border-top:4px solid var(--c);cursor:pointer;transition:.2s}.vcard:hover,.vcard.sel{transform:translateY(-3px);border-color:var(--c)}
.vcard .seq{font-size:13px;color:var(--mut);margin:10px 0;line-height:1.7}
.vcard .mini{display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:13px}
.vcard .mini div{background:#0c1530;border-radius:8px;padding:7px 10px}.vcard .mini small{color:var(--mut);display:block;font-size:11px}
.pill{display:inline-block;padding:2px 9px;border-radius:99px;font-size:12px;background:rgba(34,211,238,.14);color:var(--cyan)}
.pill.p1{background:rgba(244,63,94,.16);color:#fda4af}.pill.p2{background:rgba(245,158,11,.16);color:#fcd34d}.pill.p3{background:rgba(16,185,129,.16);color:#6ee7b7}
.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin:18px 0}
svg.chart{width:100%;height:auto}
.chart text{fill:var(--mut);font-size:11px}.chart .val{fill:var(--text);font-weight:600}
.good{color:#6ee7b7}

/* ---------- Workflow ---------- */
.flow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:20px}
.fnode{background:linear-gradient(160deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-weight:600;font-size:13.5px;text-align:center;animation:glow 6s infinite;animation-delay:calc(var(--i)*.8s)}
@keyframes glow{0%,12%,100%{border-color:var(--line)}6%{border-color:var(--cyan);box-shadow:0 0 18px rgba(34,211,238,.4)}}
.farrow{color:var(--cyan);font-size:20px}
.algo{margin-bottom:18px}
.algo .cols{display:grid;grid-template-columns:1fr 1.15fr;gap:20px}
.algo ol{padding-left:20px;line-height:1.7;color:#c4d0ea;margin:8px 0}
.algo p{line-height:1.65;color:#c4d0ea;margin:8px 0}
.pl-view{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px}
svg.mini{width:100%;background:#0b1530;border:1px solid var(--line);border-radius:12px}
.pl-cap{min-height:44px;margin:10px 0;color:var(--cyan);font-size:14px;line-height:1.5}
.pl-ctl{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.pl-ctl span{color:var(--mut);font-size:13px}
.pl-ctl .btn{padding:7px 13px}

/* ---------- Splash screen ---------- */
#splash{position:fixed;inset:0;z-index:200;background:radial-gradient(ellipse at 50% 38%,#12285a 0%,#0a1020 64%);display:grid;place-items:center;overflow:hidden;transition:opacity .7s,visibility .7s}
#splash.out{opacity:0;visibility:hidden}
#splashSkip{position:absolute;top:18px;right:20px;z-index:3;background:rgba(255,255,255,.08);border:1px solid var(--line);color:var(--mut);border-radius:20px;padding:7px 16px;cursor:pointer}
#splashSkip:hover{color:#fff;border-color:var(--cyan)}
.sp-stage{position:relative;width:min(900px,100vw);height:420px}
.sp-word{position:absolute;top:70px;left:50%;transform:translateX(-50%);transition:opacity .4s}
.sp-text{display:block;font-size:clamp(56px,13vw,110px);font-weight:800;line-height:110px;height:110px;letter-spacing:-.02em;background:linear-gradient(90deg,#3b82f6,#22d3ee 60%,#10b981);-webkit-background-clip:text;background-clip:text;color:transparent;clip-path:inset(0 100% 0 0);animation:spReveal 3s linear .2s both}
.sp-car{position:absolute;width:110px;height:62px;color:var(--c);filter:drop-shadow(0 6px 8px rgba(0,0,0,.5))}
.sp-word .sp-car{top:calc(100% - 6px);transform:translateX(-85%);animation:spCar 3s linear .2s both}
@keyframes spReveal{0%,20%{clip-path:inset(0 100% 0 0)}80%,100%{clip-path:inset(0 0 0 0)}}
@keyframes spCar{0%{left:calc(0% - 50vw)}20%{left:0%}80%{left:100%}100%{left:calc(100% + 50vw)}}
.sp-road{position:absolute;left:0;right:0;top:231px;height:3px;background:repeating-linear-gradient(90deg,#3a4a75 0 22px,transparent 22px 44px);animation:dash 1s linear infinite;transition:opacity .5s}
#splash.s4 .sp-road{opacity:0}
.sp-slides{position:absolute;top:262px;left:0;right:0;height:36px;transition:opacity .4s}
.sp-slide{position:absolute;inset:0;text-align:center;font-size:21px;color:#a9bff0;opacity:0}
#splash.s2 .sp-slide{animation:spSlide .7s ease both;animation-delay:calc(var(--i)*.7s)}
@keyframes spSlide{0%{opacity:0;transform:translateX(80px)}22%{opacity:1;transform:none}78%{opacity:1;transform:none}100%{opacity:0;transform:translateX(-80px)}}
#splash.s3 .sp-word,#splash.s3 .sp-slides{opacity:0}
.sp-cw{position:absolute;left:50%;top:174px;width:110px;height:62px;opacity:0}
.sp-cw svg{width:100%;height:100%;display:block;color:var(--c);filter:drop-shadow(0 6px 8px rgba(0,0,0,.5))}
.sp-cw.r svg{transform:scaleX(-1)}
#splash.s3 .sp-cw{animation-duration:1.4s;animation-fill-mode:both;animation-timing-function:ease-in}
#splash.s3 .sp-cw.l{animation-name:spL}#splash.s3 .sp-cw.r{animation-name:spR}
@keyframes spL{0%{opacity:1;transform:translateX(-62vw)}60%{opacity:1;transform:translateX(-112px)}72%,100%{opacity:1;transform:translateX(-146px) rotate(-8deg)}}
@keyframes spR{0%{opacity:1;transform:translateX(62vw)}60%{opacity:1;transform:translateX(2px)}72%,100%{opacity:1;transform:translateX(36px) rotate(8deg)}}
#splash.s4 .sp-cw{opacity:0!important}
.sp-flash{position:absolute;left:50%;top:205px;width:760px;height:760px;margin:-380px 0 0 -380px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.95),rgba(34,211,238,.35) 35%,transparent 65%);opacity:0;pointer-events:none}
.hit .sp-flash{animation:spFlash .55s ease-out}
@keyframes spFlash{0%{opacity:1;transform:scale(.2)}100%{opacity:0;transform:scale(1)}}
.sp-ring{position:absolute;left:50%;top:205px;width:40px;height:40px;margin:-20px 0 0 -20px;border:3px solid var(--cyan);border-radius:50%;opacity:0}
.hit .sp-ring{animation:spRing .9s ease-out}
@keyframes spRing{0%{opacity:1;transform:scale(.3)}100%{opacity:0;transform:scale(9)}}
.sp-spark{position:absolute;left:50%;top:205px;width:7px;height:7px;border-radius:50%;background:#ffd166;box-shadow:0 0 10px #ffb703;animation:spSpark .8s ease-out forwards}
@keyframes spSpark{to{transform:translate(var(--dx),var(--dy)) scale(0);opacity:0}}
.sp-stage.shake{animation:spShake .45s}
@keyframes spShake{0%,100%{transform:none}20%{transform:translate(-9px,4px)}40%{transform:translate(8px,-5px)}60%{transform:translate(-5px,3px)}80%{transform:translate(4px,-2px)}}
.sp-icon{position:absolute;left:50%;top:145px;width:120px;height:120px;margin-left:-60px;opacity:0;filter:drop-shadow(0 0 28px rgba(34,211,238,.6))}
#splash.s4 .sp-icon{animation:spPop .85s cubic-bezier(.2,1.4,.4,1) both}
@keyframes spPop{0%{opacity:0;transform:scale(0) rotate(-35deg)}100%{opacity:1;transform:none}}
.sp-icon .rt{stroke-dasharray:100;stroke-dashoffset:100}
#splash.s4 .sp-icon .rt{animation:spDraw .9s .5s ease forwards}
@keyframes spDraw{to{stroke-dashoffset:0}}
.sp-final{position:absolute;left:0;right:0;top:284px;text-align:center;opacity:0}
.sp-final b{font-size:34px;letter-spacing:.5px}.sp-final small{display:block;color:var(--mut);margin-top:4px;font-size:14px}
#splash.s4 .sp-final{animation:spUp .7s .5s ease both}
@keyframes spUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}

@media (max-width:1100px){
  .navwrap{grid-template-columns:1fr}.stageB{grid-template-columns:1fr}.algo .cols{grid-template-columns:1fr}
  .desk-only{display:none}
}
@media (max-width:820px){
  .app{grid-template-columns:1fr}
  .side{position:fixed;top:auto;bottom:0;left:0;right:0;height:auto;flex-direction:row;padding:6px;z-index:50;border-right:0;border-top:1px solid var(--line);justify-content:space-around}
  .logo,.side-foot{display:none}
  .nav-btn{flex-direction:column;gap:3px;font-size:11px;padding:7px 8px;text-align:center}
  .nav-btn.on{box-shadow:inset 0 3px 0 var(--cyan)}
  main{padding:18px 14px 100px}.g2,.g3{grid-template-columns:1fr}
  .banner .t1{font-size:15px}.zoomc{top:84px}.mapnote{display:none}
}
@media (prefers-reduced-motion:reduce){*{animation-duration:.01s!important;transition:none!important}}
</style>
</head>
<body>
<canvas id="bgCars" aria-hidden="true"></canvas>
<svg width="0" height="0" style="position:absolute"><defs>
<symbol id="truck" viewBox="0 0 64 36"><rect x="2" y="3" width="38" height="23" rx="4" fill="currentColor"/><path d="M42 10h11l9 9v7H42z" fill="currentColor" opacity=".85"/><path d="M46 13h6l5 6H46z" fill="#cfe8ff"/><circle cx="14" cy="28" r="5" fill="#0a1020" stroke="#fff" stroke-width="2"/><circle cx="50" cy="28" r="5" fill="#0a1020" stroke="#fff" stroke-width="2"/></symbol>
<symbol id="car" viewBox="0 0 64 36"><path d="M3 25V20Q3 17 7 16L17 14.5 23 7Q25 5 28 5H42Q45 5 47 7L53 14.5 58 16Q61 17 61 20V25Z" fill="currentColor"/><path d="M22 14 27 8H33V14ZM36 14V8H42L47 14Z" fill="#cfe8ff"/><rect x="57" y="18" width="5" height="3" rx="1" fill="#ffe27a"/><circle cx="16" cy="26" r="6" fill="#0a1020" stroke="#fff" stroke-width="2"/><circle cx="48" cy="26" r="6" fill="#0a1020" stroke="#fff" stroke-width="2"/></symbol>
</defs></svg>

<div class="app">
<aside class="side">
  <div class="logo"><div class="logo-mark"><svg width="24" height="24" viewBox="0 0 24 24"><path d="M5 18 L12 4 L19 18 L12 14Z" fill="#fff"/></svg></div><div><b>RouteX</b><small>Smart delivery routing</small></div></div>
  <button class="nav-btn on" data-tab="input"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h10"/></svg>Input</button>
  <button class="nav-btn" data-tab="navigator"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 11 21 3l-8 18-2-8z"/></svg>Navigator</button>
  <button class="nav-btn" data-tab="details"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/></svg>Route Details</button>
  <button class="nav-btn" data-tab="workflow"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="5" cy="6" r="2"/><circle cx="19" cy="6" r="2"/><circle cx="12" cy="18" r="2"/><path d="M7 6h10M6 8l5 8M18 8l-5 8"/></svg>Workflow</button>
  <div class="side-foot">Distances are straight-line estimates on a coordinate grid, not road distances.</div>
</aside>

<main>
<!-- ================= TAB 1: INPUT ================= -->
<section class="tab on" id="tab-input">
  <div class="head"><div><h1>Plan your deliveries</h1><p>Enter the depot, fleet details and delivery stops. RouteX groups stops with K-Means, builds routes with Nearest Neighbour and polishes them with 2-Opt.</p></div>
    <div class="chips"><span class="chip">Deliveries<b id="sumN">0</b></span><span class="chip">Vehicles<b id="sumV">0</b></span><span class="chip">Service time<b id="sumS">0 min</b></span></div></div>
  <div class="grid g2">
    <div class="card"><h3>Depot &amp; fleet</h3>
      <div class="fields">
        <label class="f">Warehouse / depot name<input class="in" id="depotName" value="Guindy Depot"></label>
        <label class="f">Depot X<input class="in" id="depotX" type="number" step="any" value="50"></label>
        <label class="f">Depot Y<input class="in" id="depotY" type="number" step="any" value="45"></label>
        <label class="f">Number of delivery locations<input class="in" id="nLocs" type="number" min="1" max="60" value="0"></label>
        <label class="f">Number of vehicles<input class="in" id="nVeh" type="number" min="1" max="8" value="3"></label>
      </div></div>
    <div class="card"><h3>Costs &amp; speed</h3>
      <div class="fields">
        <label class="f">Fuel efficiency (km/litre)<input class="in" id="eff" type="number" step="any" value="12"></label>
        <label class="f">Fuel price per litre<input class="in" id="price" type="number" step="any" value="102"></label>
        <label class="f">Average speed (km/h)<input class="in" id="speed" type="number" step="any" value="35"></label>
        <label class="f">Km per grid unit<input class="in" id="scale" type="number" step="any" value="0.5"></label>
        <label class="f">Currency symbol<input class="in" id="cur" value="₹" maxlength="3"></label>
      </div></div>
  </div>
  <div class="card" style="margin-top:16px"><h3>Delivery locations</h3>
    <div class="toolbar" style="margin-top:0">
      <button class="btn pri" id="btnAdd">＋ Add location</button>
      <button class="btn" id="btnSample">✨ Add sample locations</button>
      <button class="btn dng" id="btnClear">🗑 Clear all</button>
    </div>
    <div class="tbl-wrap"><table><thead><tr><th>#</th><th>Location name</th><th>X</th><th>Y</th><th>Priority</th><th>Service (min)</th><th></th></tr></thead><tbody id="locBody"></tbody></table></div>
    <div class="alert" id="errBox"></div>
    <p class="note">Coordinates are plain grid units (any range). Distance = Euclidean straight line × “km per grid unit”. Priority 1 = high, 3 = low; it is shown on the map and in arrival schedules. Service time is optional (blank = 0).</p>
  </div>
  <div class="cta"><button class="btn pri big" id="btnOpt"><span class="spin"></span>⚡ OPTIMIZE ROUTES</button></div>
</section>

<!-- ================= TAB 2: NAVIGATOR ================= -->
<section class="tab" id="tab-navigator">
  <div class="head"><div><h1>Navigator</h1><p>Watch RouteX analyse the delivery network, then follow each vehicle on the coordinate map.</p></div></div>
  <div class="stage on" id="stIdle"><div class="card empty"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 11 21 3l-8 18-2-8z"/></svg><h3 style="justify-content:center">No routes yet</h3><p>Add deliveries on the Input tab and press Optimize Routes.</p><button class="btn pri" onclick="startOptimize()">⚡ Optimize routes</button></div></div>

  <div class="stage" id="stA"><div class="stageA" id="animA"><h2>Dispatching your fleet…</h2><p>Vehicles are leaving the depot</p></div></div>

  <div class="stage" id="stB"><div class="stageB">
    <div class="scan"><svg id="scanSvg" viewBox="0 0 400 300"></svg><div class="scanline"></div></div>
    <div class="card">
      <div class="status" id="status">Initializing delivery network...</div>
      <div class="prow"><div class="l"><span>Overall progress</span><b id="pAll">0%</b></div><div class="bar" id="bAll"><i></i></div></div>
      <div class="prow"><div class="l"><span>K-Means clustering</span><b id="pKm">0%</b></div><div class="bar" id="bKm"><i></i></div></div>
      <div class="prow"><div class="l"><span>Nearest Neighbour construction</span><b id="pNn">0%</b></div><div class="bar" id="bNn"><i></i></div></div>
      <div class="prow"><div class="l"><span>2-Opt improvement</span><b id="pOp">0%</b></div><div class="bar" id="bOp"><i></i></div></div>
      <div class="stats">
        <div class="stat"><small>Possible route orderings (Σ n!)</small><b id="sCombo">–</b></div>
        <div class="stat"><small>Candidates evaluated</small><b id="sEval">0</b></div>
        <div class="stat"><small>K-Means iterations</small><b id="sKm">0</b></div>
        <div class="stat"><small>2-Opt passes</small><b id="sOp">0</b></div>
      </div>
      <div class="log" id="log"></div>
    </div></div></div>

  <div class="stage" id="stC"><div class="navwrap">
    <div>
      <div class="phone">
        <div class="appbar"><span>RouteX Navigation</span><span>Vehicle <select id="focusSel"></select></span></div>
        <div class="mapbox" id="mapbox">
          <div class="banner"><span class="badge" id="bdg">V1</span><div><div class="t1" id="bT1">Ready</div><div class="t2" id="bT2"></div></div></div>
          <span class="mapnote">Coordinate map · not a live road map</span>
          <div class="zoomc"><button class="rbtn" id="zIn" title="Zoom in">+</button><button class="rbtn" id="zOut" title="Zoom out">−</button></div>
          <button class="recenter" id="recenter">▲ Re-center</button>
          <svg id="mapSvg" viewBox="0 0 1000 640" preserveAspectRatio="xMidYMid meet"></svg>
          <div class="etabox"><div><div class="eta" id="eEta">0 min</div><div class="sub" id="eSub"></div></div><div class="dots"><button class="rbtn" id="altBtn" title="Toggle alternative routes">⇄</button></div></div>
        </div>
      </div>
      <div class="ctrls">
        <button class="btn grn" id="bStart">▶ Start navigation</button>
        <button class="btn" id="bPause">⏸ Pause</button>
        <button class="btn" id="bResume">⏵ Resume</button>
        <button class="btn" id="bReset">↺ Reset</button>
        <button class="btn pri" id="bRerun">⚡ Re-run optimization</button>
        <select class="in" id="speedSel" style="width:auto"><option value="1">1× speed</option><option value="2">2×</option><option value="4">4×</option><option value="8">8×</option></select>
      </div>
    </div>
    <div class="side-col">
      <div class="card info" id="infoPanel"><h4>Details</h4><p class="note">Click a delivery marker, vehicle, route segment or the depot to see its details here.</p></div>
      <div class="card legend"><h3>Legend</h3><div id="legend"></div>
        <div class="lg"><span class="sw" style="background:#9aa0a6;opacity:.5"></span>Faded: alternative routes</div>
        <div class="lg">■ Depot &nbsp; ● Delivery &nbsp; ▲ Vehicle &nbsp; › Direction</div></div>
      <div class="card desk-only" id="cmpPanel"></div>
    </div></div></div>
</section>

<!-- ================= TAB 3: DETAILS ================= -->
<section class="tab" id="tab-details">
  <div class="head"><div><h1>Find &amp; route details</h1><p>Full results for every vehicle, comparison against unoptimized routes, and charts. Distances are straight-line estimates, not road distances.</p></div>
    <button class="btn grn" id="btnCsv">⬇ Download CSV summary</button></div>
  <div id="detailsBody"><div class="card empty"><p>Run an optimization to see results here.</p></div></div>
</section>

<!-- ================= TAB 4: WORKFLOW ================= -->
<section class="tab" id="tab-workflow">
  <div class="head"><div><h1>How RouteX works</h1><p>Three classic algorithms, each solving a different part of the problem. The animations below run the same code RouteX uses on your data, on a small sample.</p></div></div>
  <div class="flow" id="flow"></div>
  <div class="card algo"><h3>Algorithm 1 · K-Means clustering – who delivers where</h3><div class="cols"><div>
    <p>Splitting stops between vehicles is a grouping problem. K-Means finds <i>k</i> compact zones, one per vehicle.</p>
    <ol><li><b>Initialise</b> centroids with farthest-first: start with the stop farthest from the depot, then repeatedly pick the stop farthest from all chosen centroids.</li>
    <li><b>Assign</b> each stop to its nearest centroid.</li><li><b>Update</b> each centroid to the mean of its stops.</li><li>Repeat until nothing changes. An empty cluster takes the stop farthest from its own centroid.</li></ol>
    <p>Each final cluster becomes the delivery list of one vehicle.</p></div><div id="pKmeans"></div></div></div>
  <div class="card algo"><h3>Algorithm 2 · Nearest Neighbour – a quick first route</h3><div class="cols"><div>
    <p>A greedy rule: from where you are, drive to the closest stop you have not visited yet. Repeat, then return to the depot.</p>
    <ol><li>Start at the depot.</li><li>Measure the distance to every unvisited stop.</li><li>Go to the nearest one.</li><li>Stop when all are visited, then return.</li></ol>
    <p>It is fast and gives a decent route, but greedy choices early on can force long jumps later and leave crossing paths.</p></div><div id="pNN"></div></div></div>
  <div class="card algo"><h3>Algorithm 3 · 2-Opt – untangle and shorten</h3><div class="cols"><div>
    <p>2-Opt removes two edges of the route and reconnects it by reversing the stretch in between. If the new route is shorter, it is kept.</p>
    <ol><li>Pick two edges (A→B) and (C→D).</li><li>Replace them with (A→C) and (B→D) by reversing B…C.</li><li>Keep the change only if total distance drops.</li><li>Repeat until no swap helps.</li></ol>
    <p>Crossing edges are always longer than the uncrossed alternative, so 2-Opt removes every crossing.</p><div id="opStat" class="pill"></div></div><div id="pOpt"></div></div></div>
  <div class="card"><h3>Why use all three?</h3><p style="line-height:1.7;color:#c4d0ea;margin:0">K-Means turns one big, hard problem into several small ones by giving each vehicle a tight zone. Nearest Neighbour quickly gives each zone a sensible starting route. 2-Opt then refines that route. Comparing the result with the original order proves the improvement, and the best route is sent to the Navigator. Heuristics like these do not guarantee the mathematically perfect route, but they get close in milliseconds, where trying every ordering would take far too long.</p></div>
</section>
</main></div>
<div class="toasts" id="toasts"></div>
<div id="splash" aria-hidden="true">
  <button id="splashSkip">Skip</button>
  <div class="sp-stage" id="spStage">
    <div class="sp-word"><span class="sp-text">RouteX</span><svg class="sp-car" style="--c:#22d3ee" viewBox="0 0 64 36"><use href="#car"/></svg></div>
    <div class="sp-road"></div>
    <div class="sp-slides"><div class="sp-slide" style="--i:0">📍 Cluster your stops</div><div class="sp-slide" style="--i:1">🧭 Build the shortest route</div><div class="sp-slide" style="--i:2">🚚 Deliver faster</div></div>
    <div class="sp-cw l" style="--c:#3b82f6"><svg viewBox="0 0 64 36"><use href="#car"/></svg></div>
    <div class="sp-cw r" style="--c:#f59e0b"><svg viewBox="0 0 64 36"><use href="#car"/></svg></div>
    <div class="sp-flash"></div><div class="sp-ring"></div><div id="spSparks"></div>
    <svg class="sp-icon" viewBox="0 0 120 120"><defs><linearGradient id="spg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b82f6"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>
      <rect width="120" height="120" rx="30" fill="url(#spg)"/>
      <path class="rt" pathLength="100" d="M34 90 C34 62 62 74 62 54 S84 50 84 36" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>
      <circle cx="34" cy="90" r="9" fill="#fff"/><circle cx="34" cy="90" r="4" fill="#3b82f6"/>
      <circle cx="84" cy="32" r="12" fill="#fff"/><circle cx="84" cy="32" r="5" fill="#22d3ee"/></svg>
    <div class="sp-final"><b>RouteX</b><small>Smart Delivery Route Optimizer</small></div>
  </div>
</div>

<script>
"use strict";
//#ALGO_START
/* =====================================================================
   ALGORITHMS (implemented from scratch, Euclidean distance)
   ===================================================================== */
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));

/* Length of depot -> stops -> depot (first and last legs included) */
function routeDistance(depot,order){
  if(!order.length) return 0;
  let d=dist(depot,order[0]);
  for(let i=0;i<order.length-1;i++) d+=dist(order[i],order[i+1]);
  return d+dist(order[order.length-1],depot);
}
const tourLen=t=>{let d=0;for(let i=0;i<t.length-1;i++)d+=dist(t[i],t[i+1]);return d;};

/* Farthest-first initialisation: first centroid = stop farthest from depot,
   every next centroid = stop farthest from all centroids chosen so far. */
function farthestFirst(points,k,depot){
  let first=points[0],best=-1;
  for(const p of points){const d=dist(p,depot);if(d>best){best=d;first=p;}}
  const c=[{x:first.x,y:first.y}];
  while(c.length<k){
    let bp=points[0],bd=-1;
    for(const p of points){const m=Math.min(...c.map(q=>dist(p,q)));if(m>bd){bd=m;bp=p;}}
    c.push({x:bp.x,y:bp.y});
  }
  return c;
}

/* K-Means. hook(info) is awaited after every iteration so the UI can show real progress. */
async function kmeans(points,k,depot,hook,maxIter=100){
  let cents=farthestFirst(points,k,depot);
  const assign=new Array(points.length).fill(-1);
  const history=[{type:'init',centroids:cents.map(c=>({...c})),assign:null,iter:0}];
  let iter=0,converged=false;
  while(iter<maxIter){
    iter++;
    let changed=false;
    // 1) assign each point to the nearest centroid
    points.forEach((p,i)=>{let b=0,bd=Infinity;cents.forEach((c,ci)=>{const d=dist(p,c);if(d<bd){bd=d;b=ci;}});
      if(assign[i]!==b){assign[i]=b;changed=true;}});
    // 2) empty cluster handling: steal the point farthest from its own centroid
    for(let ci=0;ci<k;ci++){
      if(assign.includes(ci)) continue;
      let bi=-1,bd=-1;
      points.forEach((p,i)=>{
        if(assign.filter(a=>a===assign[i]).length>1){const d=dist(p,cents[assign[i]]);if(d>bd){bd=d;bi=i;}}});
      if(bi>=0){assign[bi]=ci;changed=true;}
    }
    history.push({type:'assign',centroids:cents.map(c=>({...c})),assign:[...assign],iter});
    // 3) move centroids to cluster means
    let shift=0;
    cents=cents.map((c,ci)=>{
      const m=points.filter((_,i)=>assign[i]===ci);
      if(!m.length) return c;
      const nc={x:m.reduce((s,p)=>s+p.x,0)/m.length,y:m.reduce((s,p)=>s+p.y,0)/m.length};
      shift=Math.max(shift,dist(nc,c));return nc;});
    history.push({type:'update',centroids:cents.map(c=>({...c})),assign:[...assign],iter});
    converged=!changed&&shift<1e-9;
    if(hook) await hook({iter,shift,changed,assign:[...assign],converged});
    if(converged) break;
  }
  history.push({type:'done',centroids:cents.map(c=>({...c})),assign:[...assign],iter});
  const clusters=Array.from({length:k},()=>[]);
  points.forEach((p,i)=>clusters[assign[i]].push(p));   // keeps input order inside a cluster
  return {clusters,centroids:cents,iterations:iter,history,converged};
}

/* Nearest Neighbour: always drive to the closest unvisited stop. */
async function nearestNeighbour(depot,pts,hook){
  const rem=[...pts],order=[],frames=[];let cur=depot,evals=0;
  while(rem.length){
    let bi=0,bd=Infinity;
    rem.forEach((p,i)=>{const d=dist(cur,p);evals++;if(d<bd){bd=d;bi=i;}});
    frames.push({from:cur,next:rem[bi],d:bd,order:[...order],remaining:[...rem]});
    const nxt=rem.splice(bi,1)[0];order.push(nxt);
    if(hook) await hook({from:cur,to:nxt,evals:rem.length+1});
    cur=nxt;
  }
  return {order,distance:routeDistance(depot,order),frames,evals};
}

/* 2-Opt: remove edges (t[i-1],t[i]) and (t[j],t[j+1]), reverse t[i..j], keep if shorter. */
async function twoOpt(depot,order,hook,maxIter=1000){
  const t=[depot,...order,depot],n=order.length;
  let iter=0,improved=true,evaluated=0,swaps=0;
  const frames=[{tour:[...t],removed:null,added:null,delta:0,total:tourLen(t)}];
  while(improved&&iter<maxIter){
    improved=false;iter++;
    for(let i=1;i<n;i++){
      for(let j=i+1;j<=n;j++){
        evaluated++;
        const delta=dist(t[i-1],t[j])+dist(t[i],t[j+1])-dist(t[i-1],t[i])-dist(t[j],t[j+1]);
        if(delta<-1e-9){
          const removed=[[t[i-1],t[i]],[t[j],t[j+1]]];
          t.splice(i,j-i+1,...t.slice(i,j+1).reverse());
          const added=[[t[i-1],t[i]],[t[j],t[j+1]]];
          improved=true;swaps++;
          frames.push({tour:[...t],removed,added,delta,total:tourLen(t)});
        }
      }
    }
    if(hook) await hook({iter,evaluated,improved,dist:tourLen(t)});
  }
  return {order:t.slice(1,-1),distance:tourLen(t),iterations:iter,evaluated,swaps,frames};
}

const factBig=n=>{let r=1n;for(let i=2n;i<=BigInt(n);i++)r*=i;return r;};
function fmtBig(b){const s=b.toString();return s.length<=9?Number(b).toLocaleString():s[0]+'.'+s.slice(1,3)+'e+'+(s.length-1);}

/* Turn the three route variants into per-vehicle metrics.
   Best route = shortest of (original order, Nearest Neighbour, 2-Opt). */
function buildResult(cfg,clusters,nn,opt){
  const sc=cfg.scale,depot=cfg.depot;
  const vehicles=clusters.map((stops,i)=>{
    const dO=routeDistance(depot,stops)*sc,dN=nn[i].distance*sc,dP=opt[i].distance*sc;
    let best=opt[i].order,dB=dP,src='2-Opt';
    if(dO<dB-1e-9){best=stops;dB=dO;src='Original order';}
    const seq=[depot,...best,depot],legs=[];let clock=0;
    for(let s=0;s<seq.length-1;s++){
      const km=dist(seq[s],seq[s+1])*sc,min=km/cfg.speed*60;
      clock+=min;const to=seq[s+1],isStop=s<best.length;
      legs.push({from:seq[s],to,km,min,arrive:clock,svc:isStop?to.svc:0,stopNo:isStop?s+1:0});
      if(isStop) clock+=to.svc;
    }
    const travelMin=dB/cfg.speed*60,svc=best.reduce((a,p)=>a+p.svc,0),fuel=dB/cfg.eff;
    return {id:i,stops:best,orig:stops,nnOrder:nn[i].order,dOrig:dO,dNN:dN,dOpt:dP,dist:dB,src,legs,
      fuel,cost:fuel*cfg.price,travelMin,svcMin:svc,totalMin:travelMin+svc,
      avgGap:best.length>1?(legs.slice(1,-1).reduce((a,l)=>a+l.km,0)/(best.length-1)):null};
  });
  const sum=f=>vehicles.reduce((a,v)=>a+v[f],0);
  const tot={dist:sum('dist'),fuel:sum('fuel'),cost:sum('cost'),dOrig:sum('dOrig'),dNN:sum('dNN'),dOpt:sum('dOpt'),
    travelMin:sum('travelMin'),svcMin:sum('svcMin'),
    wallMin:Math.max(0,...vehicles.map(v=>v.totalMin)),     // vehicles drive in parallel
    vehicleMin:sum('totalMin')};
  tot.saved=tot.dOrig-tot.dist;tot.pct=tot.dOrig>0?tot.saved/tot.dOrig*100:0;
  tot.fuelSaved=tot.saved/cfg.eff;tot.costSaved=tot.fuelSaved*cfg.price;
  return {cfg,vehicles,tot};
}
//#ALGO_END

/* =====================================================================
   UI HELPERS
   ===================================================================== */
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const COLORS=['#1a73e8','#e8710a','#0f9d58','#a142f4','#d93025','#00acc1','#b8a400','#e91e8c'];
const S={locs:[],result:null,running:false,focus:0,showAlt:true,
  sim:{t:0,max:1,rate:1,mult:1,playing:false,last:0},vb:{x:0,y:0,w:1000,h:640},geo:null};
const fmt=(n,d=1)=>Number(n).toLocaleString(undefined,{minimumFractionDigits:d,maximumFractionDigits:d});
const fmtMin=m=>{m=Math.round(m);return m>=60?`${Math.floor(m/60)} h ${String(m%60).padStart(2,'0')} m`:`${m} min`;};
const clock=m=>{const t=8*60+Math.round(m),h=Math.floor(t/60)%24,mm=t%60;return `${(h%12)||12}:${String(mm).padStart(2,'0')} ${h<12?'AM':'PM'}`;};
const cur=()=>$('cur').value||'';
function toast(msg,type=''){const d=document.createElement('div');d.className='toast '+type;d.textContent=msg;$('toasts').appendChild(d);setTimeout(()=>d.remove(),4200);}
function switchTab(t){document.querySelectorAll('.tab').forEach(e=>e.classList.toggle('on',e.id==='tab-'+t));
  document.querySelectorAll('.nav-btn').forEach(b=>b.classList.toggle('on',b.dataset.tab===t));window.scrollTo({top:0});}
function showStage(n){['Idle','A','B','C'].forEach(s=>$('st'+s).classList.toggle('on',s===n));}

/* ---------- Input tab ---------- */
const SAMPLE=[['Anna Nagar',28,82,1,6],['Kilpauk',38,70,2,5],['Egmore',48,66,1,8],['Mylapore',62,38,2,5],['Adyar',58,18,3,6],
 ['Velachery',40,14,2,7],['Tambaram',20,10,3,5],['Porur',15,50,2,6],['Vadapalani',30,56,1,5],['Ambattur',12,78,3,8],
 ['Perambur',58,84,2,5],['Royapuram',72,74,3,6],['Besant Nagar',70,12,2,5],['Thiruvanmiyur',82,22,1,7],['Saidapet',44,40,2,4]];
function newLoc(name,x,y,pri=2,svc=5){return {name,x,y,pri,svc};}
function renderLocs(){
  $('locBody').innerHTML=S.locs.map((l,i)=>`<tr data-i="${i}"><td class="idx">${i+1}</td>
   <td><input class="in" data-f="name" value="${esc(l.name)}"></td>
   <td><input class="in" data-f="x" type="number" step="any" value="${esc(l.x)}"></td>
   <td><input class="in" data-f="y" type="number" step="any" value="${esc(l.y)}"></td>
   <td><select class="in" data-f="pri">${[1,2,3].map(p=>`<option value="${p}" ${+l.pri===p?'selected':''}>${p} ${['High','Medium','Low'][p-1]}</option>`).join('')}</select></td>
   <td><input class="in" data-f="svc" type="number" min="0" step="any" value="${esc(l.svc)}" placeholder="0"></td>
   <td><button class="icon-btn" data-del="${i}" title="Remove">✕</button></td></tr>`).join('');
  $('nLocs').value=S.locs.length;updateSummary();
}
function updateSummary(){
  const v=parseInt($('nVeh').value)||0;
  $('sumN').textContent=S.locs.length;$('sumV').textContent=Math.min(v,Math.max(S.locs.length,0))||v;
  $('sumS').textContent=fmtMin(S.locs.reduce((a,l)=>a+(parseFloat(l.svc)||0),0));
}
function addLoc(){const n=S.locs.length+1;S.locs.push(newLoc('Stop '+n,Math.round(Math.random()*90+5),Math.round(Math.random()*90+5)));renderLocs();}
function readCfg(){
  const errs=[];document.querySelectorAll('.bad').forEach(e=>e.classList.remove('bad'));
  const bad=el=>el.classList.add('bad');
  const num=(el,label,{min=-Infinity,max=Infinity,gt=null,int=false}={})=>{
    const raw=el.value.trim(),n=Number(raw);
    if(raw===''||!isFinite(n)){bad(el);errs.push(`${label} must be a number.`);return NaN;}
    if(n<min||n>max||(gt!==null&&n<=gt)||(int&&!Number.isInteger(n))){bad(el);
      errs.push(`${label} must be ${int?'a whole number ':''}${gt!==null?'greater than '+gt:(min>-Infinity?'at least '+min:'')}${max<Infinity?' and at most '+max:''}.`);return NaN;}
    return n;};
  const depotName=$('depotName').value.trim();
  if(!depotName){bad($('depotName'));errs.push('Depot name is required.');}
  const dx=num($('depotX'),'Depot X'),dy=num($('depotY'),'Depot Y');
  const vehicles=num($('nVeh'),'Number of vehicles',{min:1,max:8,int:true});
  const eff=num($('eff'),'Fuel efficiency',{gt:0}),price=num($('price'),'Fuel price',{min:0});
  const speed=num($('speed'),'Average speed',{gt:0}),scale=num($('scale'),'Km per grid unit',{gt:0});
  if(!S.locs.length) errs.push('Add at least one delivery location.');
  const rows=[...document.querySelectorAll('#locBody tr')],locs=[],names=new Set();
  rows.forEach((tr,i)=>{
    const q=f=>tr.querySelector(`[data-f="${f}"]`),tag=`Row ${i+1}`;
    const name=q('name').value.trim();if(!name){bad(q('name'));errs.push(`${tag}: name is required.`);}
    if(names.has(name.toLowerCase())){bad(q('name'));errs.push(`${tag}: duplicate name “${name}”.`);}names.add(name.toLowerCase());
    const x=num(q('x'),`${tag} X`),y=num(q('y'),`${tag} Y`);
    const pri=parseInt(q('pri').value);
    let svc=0;if(q('svc').value.trim()!==''){svc=num(q('svc'),`${tag} service time`,{min:0});}
    locs.push({id:i,name,x,y,pri,svc});
  });
  return {errs:[...new Set(errs)],cfg:{depot:{name:depotName,x:dx,y:dy,svc:0},vehicles,eff,price,speed,scale,locs,cur:cur()}};
}
function showErr(errs){const b=$('errBox');b.className='alert err';b.innerHTML='<b>Please fix the following:</b><br>'+errs.slice(0,8).map(esc).join('<br>')+(errs.length>8?`<br>…and ${errs.length-8} more`:'');}
function hideErr(){$('errBox').className='alert';}

/* =====================================================================
   OPTIMIZATION PIPELINE: Stage A (animation) -> Stage B (analysis) -> Stage C (map)
   ===================================================================== */
async function startOptimize(){
  if(S.running) return;
  const {errs,cfg}=readCfg();
  if(errs.length){showErr(errs);toast('Some inputs need attention','err');switchTab('input');return;}
  hideErr();S.running=true;$('btnOpt').classList.add('loading');$('btnOpt').disabled=true;
  switchTab('navigator');stopSim();
  try{
    await stageA();
    const res=await stageB(cfg);
    S.result=res;S.focus=0;renderMap();renderDetails();showStage('C');
    toast('Routes optimized – '+res.vehicles.length+' vehicle route(s) ready','ok');
  }catch(e){console.error(e);toast('Optimization failed: '+e.message,'err');showStage(S.result?'C':'Idle');}
  finally{S.running=false;$('btnOpt').classList.remove('loading');$('btnOpt').disabled=false;}
}
async function stageA(){
  const box=$('animA');box.querySelectorAll('.lane').forEach(e=>e.remove());
  [['#3b82f6',0],['#22d3ee',.4],['#10b981',.8]].forEach(([c,d],i)=>{
    const lane=document.createElement('div');lane.className='lane';lane.style.top=(130+i*86)+'px';
    lane.innerHTML=`<svg class="truck" style="--c:${c};--d:${d}s" viewBox="0 0 64 36"><use href="#truck"/></svg>`;box.appendChild(lane);});
  showStage('A');await sleep(3900);
}
const logLine=t=>{const l=$('log');l.innerHTML+=`[${new Date().toLocaleTimeString()}] ${esc(t)}<br>`;l.scrollTop=l.scrollHeight;};
const setBar=(id,p)=>{p=Math.max(0,Math.min(100,p));const b=$('b'+id);b.firstElementChild.style.width=p+'%';b.classList.toggle('done',p>=100);$('p'+id).textContent=Math.round(p)+'%';};
const setStatus=t=>{$('status').textContent=t;logLine(t);};
function makeProj(pts,W,H,pad,padY=pad){
  const xs=pts.map(p=>p.x),ys=pts.map(p=>p.y),mx=Math.min(...xs),my=Math.min(...ys);
  const rx=Math.max(Math.max(...xs)-mx,1e-9),ry=Math.max(Math.max(...ys)-my,1e-9);
  const s=Math.min((W-2*pad)/rx,(H-2*padY)/ry),ox=(W-rx*s)/2,oy=(H-ry*s)/2;
  return p=>({x:ox+(p.x-mx)*s,y:H-(oy+(p.y-my)*s)});
}
async function stageB(cfg){
  showStage('B');$('log').innerHTML='';['All','Km','Nn','Op'].forEach(i=>setBar(i,0));
  ['sEval','sKm','sOp'].forEach(i=>$(i).textContent='0');$('sCombo').textContent='–';
  const P=cfg.locs,k=Math.min(cfg.vehicles,P.length);
  if(k<cfg.vehicles) toast(`Only ${k} vehicle(s) are needed for ${P.length} stop(s).`,'warn');
  // scanning picture built from the user's real points
  const pr=makeProj([cfg.depot,...P],400,300,28);
  $('scanSvg').innerHTML=`<defs><pattern id="gp" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#1b2a52" stroke-width=".6"/></pattern></defs><rect width="400" height="300" fill="url(#gp)"/><g id="scanLines"></g>`+
    P.map((p,i)=>{const q=pr(p);return `<circle id="sp${i}" cx="${q.x}" cy="${q.y}" r="6" fill="#3b4a78" stroke="#22d3ee" stroke-width="1.5"/>`;}).join('')+
    (q=>`<rect x="${q.x-8}" y="${q.y-8}" width="16" height="16" rx="3" fill="#22d3ee"/>`)(pr(cfg.depot));
  setStatus('Initializing delivery network...');await sleep(700);setBar('All',3);
  let evals=0,firstShift=null;
  // ---- K-Means ----
  setStatus('Clustering delivery locations...');
  const km=await kmeans(P,k,cfg.depot,async h=>{
    if(firstShift===null) firstShift=h.shift||1;
    h.assign.forEach((a,i)=>$('sp'+i).setAttribute('fill',COLORS[a%COLORS.length]));
    $('sKm').textContent=h.iter;evals+=P.length*k;$('sEval').textContent=evals.toLocaleString();
    setBar('Km',h.converged?100:Math.min(95,100*(1-h.shift/firstShift)));setBar('All',3+22*Math.min(1,h.iter/6));await sleep(380);});
  setBar('Km',100);logLine(`K-Means ${km.converged?'converged':'stopped'} after ${km.iterations} iteration(s).`);
  const clusters=km.clusters.filter(c=>c.length>0);
  const combos=clusters.reduce((a,c)=>a+factBig(c.length),0n);$('sCombo').textContent=fmtBig(combos);
  // ---- Nearest Neighbour ----
  setStatus('Calculating nearest routes...');
  const nn=[];let done=0;const delay=Math.max(25,Math.min(220,2200/P.length));
  for(let v=0;v<clusters.length;v++){
    nn.push(await nearestNeighbour(cfg.depot,clusters[v],async h=>{
      done++;evals+=h.evals;$('sEval').textContent=evals.toLocaleString();
      const a=pr(h.from),b=pr(h.to);
      $('scanLines').insertAdjacentHTML('beforeend',`<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="${COLORS[v%8]}" stroke-width="2.5" opacity=".9"/>`);
      setBar('Nn',100*done/P.length);setBar('All',25+30*done/P.length);await sleep(delay);}));
  }
  setBar('Nn',100);logLine('Nearest Neighbour routes built for '+clusters.length+' vehicle(s).');
  // ---- 2-Opt ----
  setStatus('Improving route efficiency...');
  const opt=[];let passes=0;
  for(let v=0;v<clusters.length;v++){
    opt.push(await twoOpt(cfg.depot,nn[v].order,async h=>{
      passes++;evals+=h.evaluated;$('sOp').textContent=passes;$('sEval').textContent=evals.toLocaleString();
      setBar('Op',100*(v+(h.improved?1-Math.pow(.5,h.iter):1))/clusters.length);
      setBar('All',55+35*(v+(h.improved?.5:1))/clusters.length);await sleep(300);}));
    logLine(`Vehicle ${v+1}: ${fmt(nn[v].distance*cfg.scale)} km → ${fmt(opt[v].distance*cfg.scale)} km (${opt[v].swaps} swap(s)).`);
  }
  setBar('Op',100);
  setStatus('Comparing alternative routes...');await sleep(700);setBar('All',96);
  const res=buildResult(cfg,clusters,nn,opt);
  setStatus('Best route identified!');setBar('All',100);await sleep(1000);
  return res;
}

/* =====================================================================
   STAGE C: INTERACTIVE COORDINATE MAP + NAVIGATION SIMULATION
   ===================================================================== */
const MW=1000,MH=640;
const mapSvg=()=>$('mapSvg');
function setVB(){const v=S.vb;mapSvg().setAttribute('viewBox',`${v.x} ${v.y} ${v.w} ${v.h}`);}
function zoomBy(f,cx=S.vb.x+S.vb.w/2,cy=S.vb.y+S.vb.h/2){
  const nw=Math.max(MW/8,Math.min(MW*1.1,S.vb.w/f)),r=nw/S.vb.w;
  S.vb={x:cx-(cx-S.vb.x)*r,y:cy-(cy-S.vb.y)*r,w:nw,h:S.vb.h*r};setVB();}
function resetView(){S.vb={x:0,y:0,w:MW,h:MH};setVB();}
function renderMap(){
  const R=S.result,cfg=R.cfg,pr=makeProj([cfg.depot,...cfg.locs],MW,MH,100,135);
  const g={pr,dep:pr(cfg.depot)};S.geo=g;
  R.vehicles.forEach(v=>{v.color=COLORS[v.id%8];v.pts=[g.dep,...v.stops.map(pr),g.dep];
    // simulation timeline: drive/serve events measured in real minutes
    v.events=[];let t=0;
    v.legs.forEach((l,i)=>{v.events.push({k:'drive',t0:t,t1:t+l.min,a:v.pts[i],b:v.pts[i+1],leg:i});t+=l.min;
      if(l.svc>0){v.events.push({k:'serve',t0:t,t1:t+l.svc,a:v.pts[i+1],b:v.pts[i+1],leg:i});t+=l.svc;}});
    v.T=t;});
  S.sim.max=Math.max(...R.vehicles.map(v=>v.T),1);S.sim.rate=S.sim.max/30;S.sim.t=0;S.sim.playing=false;
  // faded decorative map background (illustrative only)
  let bg=`<rect width="1000" height="640" fill="#f1efe9"/><path d="M640 640 C700 560 820 540 1000 520 L1000 640Z" fill="#aadaff"/><rect x="60" y="440" width="170" height="110" rx="22" fill="#c8e6c0"/><rect x="740" y="60" width="150" height="100" rx="22" fill="#c8e6c0"/><rect x="380" y="20" width="110" height="70" rx="18" fill="#dfe6d3"/>`;
  [[90,0,0],[250,0,0],[430,0,0],[620,0,0],[800,0,0],[930,0,0]].forEach(([x])=>bg+=`<line x1="${x}" y1="0" x2="${x}" y2="640" stroke="#d5d3cc" stroke-width="11"/><line x1="${x}" y1="0" x2="${x}" y2="640" stroke="#fff" stroke-width="8"/>`);
  [70,200,330,470,590].forEach(y=>bg+=`<line x1="0" y1="${y}" x2="1000" y2="${y}" stroke="#d5d3cc" stroke-width="11"/><line x1="0" y1="${y}" x2="1000" y2="${y}" stroke="#fff" stroke-width="8"/>`);
  bg+=`<line x1="0" y1="560" x2="720" y2="40" stroke="#f7c85a" stroke-width="12" opacity=".7"/><line x1="0" y1="560" x2="720" y2="40" stroke="#fde293" stroke-width="8" opacity=".9"/>`;
  let alt='',best='',hits='',marks='',veh='';
  R.vehicles.forEach(v=>{
    const pl=pts=>pts.map(p=>`${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
    const o=[g.dep,...v.orig.map(pr),g.dep],n=[g.dep,...v.nnOrder.map(pr),g.dep];
    alt+=`<g class="alt" opacity="${S.showAlt?1:0}"><polyline points="${pl(o)}" fill="none" stroke="${v.color}" stroke-width="4" stroke-dasharray="3 9" stroke-linecap="round" opacity=".28"/>
      <polyline points="${pl(n)}" fill="none" stroke="${v.color}" stroke-width="4" stroke-dasharray="14 8" opacity=".28"/></g>`;
    v.legs.forEach((l,i)=>{const a=v.pts[i],b=v.pts[i+1],ang=Math.atan2(b.y-a.y,b.x-a.x)*180/Math.PI,mx=(a.x+b.x)/2,my=(a.y+b.y)/2;
      best+=`<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#fff" stroke-width="12" stroke-linecap="round"/><line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="${v.color}" stroke-width="7" stroke-linecap="round"/>`;
      if(Math.hypot(b.x-a.x,b.y-a.y)>34) best+=`<path d="M-6 -6 L4 0 L-6 6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" transform="translate(${mx},${my}) rotate(${ang})"/>`;
      hits+=`<line class="seg" data-v="${v.id}" data-i="${i}" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="transparent" stroke-width="22" style="cursor:pointer"/>`;});
    v.stops.forEach((s,i)=>{const q=v.pts[i+1];
      marks+=`<g class="stopl" data-k="stop" data-v="${v.id}" data-i="${i}"><circle cx="${q.x}" cy="${q.y}" r="14" fill="${v.color}" stroke="#fff" stroke-width="3"/><text x="${q.x}" y="${q.y+4.5}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff" pointer-events="none">${i+1}</text><text class="mlabel" x="${q.x}" y="${q.y+30}" text-anchor="middle">${esc(s.name)}</text></g>`;});
    veh+=`<g id="veh${v.id}" data-k="veh" data-v="${v.id}" style="cursor:pointer"><circle r="19" fill="${v.color}" stroke="#fff" stroke-width="3.5"/><g id="vh${v.id}"><path d="M-8 7 L0 -10 L8 7 L0 3Z" fill="#fff"/></g></g>`;
  });
  const d=g.dep;
  marks+=`<g data-k="depot" style="cursor:pointer"><rect x="${d.x-17}" y="${d.y-17}" width="34" height="34" rx="8" fill="#202124" stroke="#fff" stroke-width="3"/><path d="M${d.x-9} ${d.y+7} V${d.y-3} L${d.x} ${d.y-10} L${d.x+9} ${d.y-3} V${d.y+7}Z" fill="#fff"/><text class="mlabel" x="${d.x}" y="${d.y+36}" text-anchor="middle">${esc(cfg.depot.name)}</text></g>`;
  mapSvg().innerHTML=bg+alt+best+hits+marks+veh;
  $('focusSel').innerHTML=R.vehicles.map(v=>`<option value="${v.id}">${v.id+1}</option>`).join('');
  $('legend').innerHTML=R.vehicles.map(v=>`<div class="lg"><span class="sw" style="background:${v.color}"></span>Vehicle ${v.id+1} · ${v.stops.length} stop(s) · ${fmt(v.dist)} km</div>`).join('');
  resetView();updateSim();updateBtns();renderCompare();
  $('infoPanel').innerHTML='<h4>Details</h4><p class="note">Click a delivery marker, vehicle, route segment or the depot to see its details here.</p>';
}
function posAt(v,t){
  const evs=v.events;if(!evs.length) return {p:v.pts[0],ang:0,ev:null};
  let ev=evs[evs.length-1];if(t<v.T) ev=evs.find(e=>t>=e.t0&&t<e.t1)||ev;
  const f=ev.t1>ev.t0?Math.min(1,Math.max(0,(t-ev.t0)/(ev.t1-ev.t0))):1;
  let drive=ev.k==='drive'?ev:[...evs].reverse().find(e=>e.k==='drive'&&e.t0<=ev.t0)||evs[0];
  const ang=Math.atan2(drive.b.y-drive.a.y,drive.b.x-drive.a.x)*180/Math.PI+90;
  return {p:{x:ev.a.x+(ev.b.x-ev.a.x)*(ev.k==='drive'?f:0),y:ev.a.y+(ev.b.y-ev.a.y)*(ev.k==='drive'?f:0)},ang,ev,f};
}
function updateSim(){
  const R=S.result;if(!R) return;const t=Math.min(S.sim.t,S.sim.max);
  R.vehicles.forEach(v=>{const tt=Math.min(t,v.T),s=posAt(v,tt);
    $('veh'+v.id).setAttribute('transform',`translate(${s.p.x},${s.p.y})`);$('vh'+v.id).setAttribute('transform',`rotate(${s.ang})`);});
  const v=R.vehicles[S.focus],tt=Math.min(t,v.T),s=posAt(v,tt),n=v.stops.length;
  $('bdg').textContent='V'+(v.id+1);$('bdg').style.color=v.color;$('bdg').style.borderColor=v.color;
  let t1,t2,delivered=0;
  v.legs.forEach((l,i)=>{if(l.stopNo&&tt>=l.arrive+l.svc-1e-9) delivered++;});
  if(tt>=v.T-1e-9){t1='Route complete';t2=`All ${n} stop(s) delivered · back at ${R.cfg.depot.name}`;}
  else if(s.ev){const l=v.legs[s.ev.leg],nextName=v.legs[s.ev.leg+1]?v.legs[s.ev.leg+1].to.name:null;
    if(s.ev.k==='serve'){t1='Delivering at '+l.to.name;t2=`Service time ${fmtMin(l.svc)}`+(nextName?` · next: ${nextName}`:'');}
    else{const rem=l.km*(1-(s.f||0));t1=(l.stopNo?'Head to ':'Return to ')+l.to.name;
      t2=`${fmt(rem)} km · ${nextName&&l.stopNo?'then '+nextName:(l.stopNo?'then return to depot':'end of route')}`;}}
  $('bT1').textContent=t1;$('bT2').textContent=t2;
  const rem=Math.max(0,v.T-tt);
  $('eEta').textContent=fmtMin(rem);
  $('eSub').textContent=`${fmt(v.dist)} km · arrive ${clock(v.T)} · ${delivered}/${n} delivered`;
}
function simTick(ts){
  if(!S.sim.playing) return;
  const dt=Math.min(.1,(ts-S.sim.last)/1000);S.sim.last=ts;
  S.sim.t+=dt*S.sim.rate*S.sim.mult;
  if(S.sim.t>=S.sim.max){S.sim.t=S.sim.max;S.sim.playing=false;toast('All vehicles finished their routes','ok');}
  updateSim();updateBtns();
  if(S.sim.playing) requestAnimationFrame(simTick);
}
function playSim(){if(!S.result) return;S.sim.playing=true;S.sim.last=performance.now();requestAnimationFrame(simTick);updateBtns();}
function stopSim(){S.sim.playing=false;}
function updateBtns(){
  const r=!!S.result,p=S.sim.playing,t=S.sim.t,m=S.sim.max;
  $('bStart').disabled=!r||p;$('bPause').disabled=!r||!p;$('bResume').disabled=!r||p||t<=0||t>=m;$('bReset').disabled=!r||(t<=0&&!p);
}
function info(html){$('infoPanel').innerHTML=html;}
function dl(rows){return '<dl>'+rows.map(([a,b])=>`<dt>${a}</dt><dd>${b}</dd>`).join('')+'</dl>';}
function mapClick(e){
  if(S.dragMoved) return;
  const R=S.result;if(!R) return;
  const el=e.target.closest('[data-k],.seg');if(!el) return;
  const cfg=R.cfg;
  if(el.dataset.k==='depot'){
    info(`<h4>🏭 ${esc(cfg.depot.name)}</h4>`+dl([['Role','Warehouse / depot'],['Coordinates',`(${cfg.depot.x}, ${cfg.depot.y})`],['Vehicles dispatched',R.vehicles.length],['Total deliveries',cfg.locs.length],['Farthest stop',fmt(Math.max(...cfg.locs.map(l=>dist(cfg.depot,l)*cfg.scale)))+' km'],['Dispatch time','08:00 AM (assumed)']]));
  }else if(el.dataset.k==='stop'){
    const v=R.vehicles[+el.dataset.v],i=+el.dataset.i,s=v.stops[i],l=v.legs[i];
    info(`<h4 style="color:${v.color}">📦 ${esc(s.name)}</h4>`+dl([['Coordinates',`(${s.x}, ${s.y})`],['Priority',`<span class="pill p${s.pri}">${['High','Medium','Low'][s.pri-1]}</span>`],['Assigned vehicle','Vehicle '+(v.id+1)],['Stop number',`${i+1} of ${v.stops.length}`],['Service time',fmtMin(s.svc)],['Arrival (est.)',clock(l.arrive)],['Leg distance',fmt(l.km)+' km']]));
  }else if(el.dataset.k==='veh'){
    const v=R.vehicles[+el.dataset.v];S.focus=v.id;$('focusSel').value=v.id;updateSim();
    info(`<h4 style="color:${v.color}">🚚 Vehicle ${v.id+1}</h4>`+dl([['Assigned stops',v.stops.length+': '+esc(v.stops.map(s=>s.name).join(' → '))],['Distance',fmt(v.dist)+' km'],['Fuel',fmt(v.fuel,2)+' L'],['Fuel cost',cfg.cur+fmt(v.cost,0)],['Travel time',fmtMin(v.travelMin)],['Total with service',fmtMin(v.totalMin)]]));
  }else if(el.classList.contains('seg')){
    const v=R.vehicles[+el.dataset.v],l=v.legs[+el.dataset.i];
    info(`<h4 style="color:${v.color}">Route segment</h4>`+dl([['From',esc(l.from.name)],['To',esc(l.to.name)],['Vehicle',v.id+1],['Distance',fmt(l.km)+' km (straight line)'],['Travel time',fmtMin(l.min)+` at ${cfg.speed} km/h`]]));
  }
}
function renderCompare(){
  const R=S.result,v=R.vehicles[S.focus],mx=Math.max(v.dOrig,v.dNN,v.dOpt,v.dist,1e-9);
  const row=(l,d,c)=>`<div class="cmpbar"><div class="l"><span>${l}</span><b style="color:var(--text)">${fmt(d)} km</b></div><div class="b"><i style="width:${d/mx*100}%;background:${c}"></i></div></div>`;
  $('cmpPanel').innerHTML=`<h3>Route alternatives · Vehicle ${v.id+1}</h3>`+row('Original order (faded dotted)',v.dOrig,'#6b7a9e')+row('Nearest Neighbour (faded dashed)',v.dNN,'#8aa4d6')+row('2-Opt result',v.dOpt,v.color)+
    `<p class="note">Best route: <b style="color:var(--text)">${v.src}</b> – ${fmt(v.dist)} km${v.dOrig>0?` (${fmt((v.dOrig-v.dist)/v.dOrig*100)}% shorter than original)`:''}.</p>`;
}
function initMapEvents(){
  const svg=mapSvg();let drag=null;
  svg.addEventListener('click',mapClick);
  svg.addEventListener('wheel',e=>{e.preventDefault();const r=svg.getBoundingClientRect(),k=Math.max(r.width/S.vb.w,r.height/S.vb.h);
    zoomBy(e.deltaY<0?1.2:1/1.2,S.vb.x+(e.clientX-r.left)/k,S.vb.y+(e.clientY-r.top)/k);},{passive:false});
  svg.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,vb:{...S.vb}};S.dragMoved=false;});
  window.addEventListener('pointermove',e=>{if(!drag) return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(Math.hypot(dx,dy)>4){S.dragMoved=true;svg.classList.add('drag');}
    if(S.dragMoved){const r=svg.getBoundingClientRect(),k=Math.max(r.width/S.vb.w,r.height/S.vb.h);
      S.vb.x=drag.vb.x-dx/k;S.vb.y=drag.vb.y-dy/k;setVB();}});
  window.addEventListener('pointerup',()=>{drag=null;svg.classList.remove('drag');setTimeout(()=>S.dragMoved=false,0);});
}

/* =====================================================================
   TAB 3: DETAILS (cards, comparison table, charts, CSV)
   ===================================================================== */
function barChart(labels,series,{unit='',colors=null,w=520,h=250}={}){
  const L=46,B=34,T=18,R=8,max=Math.max(...series.flatMap(s=>s.values),1e-9)*1.18,gw=(w-L-R)/labels.length;
  const bw=Math.min(40,(gw-14)/series.length);let o=`<svg class="chart" viewBox="0 0 ${w} ${h}">`;
  for(let i=0;i<=4;i++){const y=T+(h-T-B)*(1-i/4);o+=`<line x1="${L}" x2="${w-R}" y1="${y}" y2="${y}" stroke="#26355a"/><text x="${L-6}" y="${y+4}" text-anchor="end">${fmt(max*i/4,max>20?0:1)}</text>`;}
  labels.forEach((lb,i)=>{const gx=L+gw*i+(gw-bw*series.length)/2;
    series.forEach((s,j)=>{const v=s.values[i],bh=(h-T-B)*v/max,x=gx+j*bw,c=colors?colors[i]:s.color;
      o+=`<rect x="${x}" y="${h-B-bh}" width="${bw-3}" height="${bh}" rx="4" fill="${c}" opacity="${colors||j===series.length-1?1:.55}"><title>${esc(lb)} · ${s.name}: ${fmt(v,2)} ${unit}</title></rect>`;
      if(series.length===1) o+=`<text class="val" x="${x+bw/2-1.5}" y="${h-B-bh-5}" text-anchor="middle">${fmt(v,1)}</text>`;});
    o+=`<text x="${L+gw*i+gw/2}" y="${h-12}" text-anchor="middle">${esc(lb)}</text>`;});
  if(series.length>1) o+=series.map((s,j)=>`<rect x="${L+j*110}" y="2" width="10" height="10" rx="2" fill="${s.color}" opacity="${j===series.length-1?1:.6}"/><text x="${L+j*110+14}" y="11">${s.name}</text>`).join('');
  return o+'</svg>';
}
function renderDetails(){
  const R=S.result;if(!R) return;const {cfg,vehicles:V,tot}=R,c=cfg.cur;
  const kp=(a,b,u)=>`<div class="kpi"><small>${a}</small><b>${b}</b><span>${u||''}</span></div>`;
  const vsel=S.dsel||0;
  $('detailsBody').innerHTML=`
  <div class="kpis">${kp('Total distance',fmt(tot.dist),'km')}${kp('Fuel consumption',fmt(tot.fuel,2),'L')}${kp('Fuel cost',c+fmt(tot.cost,0),'')}
   ${kp('Delivery time (all vehicles in parallel)',fmtMin(tot.wallMin),'')}${kp('Vehicles used',V.length,'of '+cfg.vehicles)}${kp('Delivery locations',cfg.locs.length,'')}</div>
  <p class="note" style="margin:-6px 0 16px">Straight-line (Euclidean) estimates, not road distances. Time = distance ÷ speed + service time. Total vehicle-hours (sum, not parallel): ${fmtMin(tot.vehicleMin)}.</p>
  <div class="vcards">${V.map(v=>`<div class="card vcard ${v.id===vsel?'sel':''}" style="--c:${v.color}" data-vc="${v.id}">
    <h3><span class="sw" style="background:${v.color};width:12px;height:12px;border-radius:50%"></span>Vehicle ${v.id+1} <span class="pill">${v.stops.length} stops</span></h3>
    <div class="seq"><b style="color:var(--text)">Route:</b> ${esc(cfg.depot.name)} → ${v.stops.map(s=>esc(s.name)).join(' → ')} → ${esc(cfg.depot.name)}</div>
    <div class="mini"><div><small>Distance</small>${fmt(v.dist)} km</div><div><small>Fuel</small>${fmt(v.fuel,2)} L</div>
    <div><small>Fuel cost</small>${c}${fmt(v.cost,0)}</div><div><small>Travel time</small>${fmtMin(v.travelMin)}</div>
    <div><small>Avg distance between stops</small>${v.avgGap===null?'–':fmt(v.avgGap)+' km'}</div><div><small>Total incl. service</small>${fmtMin(v.totalMin)}</div></div></div>`).join('')}</div>
  <div class="card" style="margin-bottom:18px"><h3>Route comparison (same vehicle zones)</h3><div class="tbl-wrap"><table><thead><tr><th>Metric</th><th>Value</th></tr></thead><tbody>
   <tr><td>Original route distance (stops in the order you entered them)</td><td>${fmt(tot.dOrig)} km</td></tr>
   <tr><td>Nearest Neighbour distance</td><td>${fmt(tot.dNN)} km</td></tr>
   <tr><td>2-Opt optimized distance</td><td>${fmt(tot.dOpt)} km</td></tr>
   <tr><td>Distance saved vs original</td><td class="good">${fmt(tot.saved)} km</td></tr>
   <tr><td>Percentage improvement</td><td class="good">${fmt(tot.pct)} %</td></tr>
   <tr><td>Fuel saved</td><td class="good">${fmt(tot.fuelSaved,2)} L</td></tr>
   <tr><td>Cost saved</td><td class="good">${c}${fmt(tot.costSaved,0)}</td></tr></tbody></table></div>
   <p class="note">2-Opt gain over Nearest Neighbour alone: ${fmt(tot.dNN-tot.dOpt)} km (${fmt(tot.dNN>0?(tot.dNN-tot.dOpt)/tot.dNN*100:0)}%).</p></div>
  <div class="charts">
   <div class="card"><h3>Distance per vehicle (km)</h3>${barChart(V.map(v=>'V'+(v.id+1)),[{name:'km',values:V.map(v=>v.dist)}],{unit:'km',colors:V.map(v=>v.color)})}</div>
   <div class="card"><h3>Fuel per vehicle (L)</h3>${barChart(V.map(v=>'V'+(v.id+1)),[{name:'L',values:V.map(v=>v.fuel)}],{unit:'L',colors:V.map(v=>v.color)})}</div>
   <div class="card"><h3>Route efficiency (km)</h3>${barChart([...V.map(v=>'V'+(v.id+1)),'Total'],[
     {name:'Original',color:'#6b7a9e',values:[...V.map(v=>v.dOrig),tot.dOrig]},{name:'Nearest Nbr',color:'#3b82f6',values:[...V.map(v=>v.dNN),tot.dNN]},{name:'2-Opt',color:'#10b981',values:[...V.map(v=>v.dOpt),tot.dOpt]}],{unit:'km'})}</div></div>
  <div class="card"><h3>Vehicle route explorer <select class="in" id="dSel" style="width:auto;margin-left:auto">${V.map(v=>`<option value="${v.id}" ${v.id===vsel?'selected':''}>Vehicle ${v.id+1}</option>`).join('')}</select></h3><div id="dDetail"></div></div>`;
  renderVehicleDetail(vsel);
  $('dSel').onchange=e=>{S.dsel=+e.target.value;renderDetails();};
  document.querySelectorAll('[data-vc]').forEach(el=>el.onclick=()=>{S.dsel=+el.dataset.vc;renderDetails();});
}
function renderVehicleDetail(i){
  const R=S.result,v=R.vehicles[i],c=R.cfg.cur;let cum=0;
  $('dDetail').innerHTML=`<div class="tbl-wrap"><table><thead><tr><th>Leg</th><th>From → To</th><th>Priority</th><th>Distance</th><th>Cumulative</th><th>Travel</th><th>Arrive</th><th>Service</th></tr></thead><tbody>`+
   v.legs.map((l,k)=>{cum+=l.km;return `<tr><td>${k+1}</td><td>${esc(l.from.name)} → <b>${esc(l.to.name)}</b></td><td>${l.stopNo?`<span class="pill p${l.to.pri}">${['High','Medium','Low'][l.to.pri-1]}</span>`:'Depot'}</td>
   <td>${fmt(l.km)} km</td><td>${fmt(cum)} km</td><td>${fmtMin(l.min)}</td><td>${clock(l.arrive)}</td><td>${l.svc?fmtMin(l.svc):'–'}</td></tr>`;}).join('')+
   `</tbody></table></div><p class="note">Vehicle ${i+1}: ${fmt(v.dist)} km · ${fmt(v.fuel,2)} L · ${c}${fmt(v.cost,0)} · ${fmtMin(v.totalMin)} (best route source: ${v.src}). Assumes dispatch at 08:00.</p>`;
}
function downloadCsv(){
  const R=S.result;if(!R){toast('Run an optimization first','warn');return;}
  const q=s=>'"'+String(s).replace(/"/g,'""')+'"',{cfg,vehicles:V,tot}=R;
  const rows=[['RouteX route summary (straight-line estimates, not road distances)'],[],
   ['Vehicle','Stops','Route sequence','Original km','Nearest Neighbour km','2-Opt km','Best km','Fuel L','Fuel cost','Travel min','Service min','Total min']];
  V.forEach(v=>rows.push([v.id+1,v.stops.length,[cfg.depot.name,...v.stops.map(s=>s.name),cfg.depot.name].join(' > '),v.dOrig.toFixed(2),v.dNN.toFixed(2),v.dOpt.toFixed(2),v.dist.toFixed(2),v.fuel.toFixed(3),v.cost.toFixed(2),v.travelMin.toFixed(1),v.svcMin.toFixed(1),v.totalMin.toFixed(1)]));
  rows.push(['TOTAL',cfg.locs.length,'',tot.dOrig.toFixed(2),tot.dNN.toFixed(2),tot.dOpt.toFixed(2),tot.dist.toFixed(2),tot.fuel.toFixed(3),tot.cost.toFixed(2),tot.travelMin.toFixed(1),tot.svcMin.toFixed(1),tot.wallMin.toFixed(1)+' (parallel)']);
  rows.push([],['Saved km',tot.saved.toFixed(2),'Improvement %',tot.pct.toFixed(2),'Fuel saved L',tot.fuelSaved.toFixed(3),'Cost saved',tot.costSaved.toFixed(2)],[],
   ['Vehicle','Stop #','Location','X','Y','Priority','Leg km','Arrive (min after dispatch)','Service min']);
  V.forEach(v=>v.legs.forEach(l=>{if(l.stopNo)rows.push([v.id+1,l.stopNo,l.to.name,l.to.x,l.to.y,l.to.pri,l.km.toFixed(2),l.arrive.toFixed(1),l.svc]);}));
  const csv=rows.map(r=>r.map(x=>typeof x==='number'?x:q(x)).join(',')).join('\n');
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv'}));a.download='routex_route_summary.csv';a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);toast('CSV downloaded','ok');
}

/* =====================================================================
   TAB 4: WORKFLOW ANIMATIONS (real algorithm code on a small sample)
   ===================================================================== */
const DEPOT0={x:50,y:50,name:'Depot'};
const mp=p=>[20+p.x*3.6,280-p.y*2.6];
const dot=(p,fill,r=6,extra='')=>{const [x,y]=mp(p);return `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${extra}/>`;};
const seg=(a,b,stroke,w=2.5,extra='')=>{const [x1,y1]=mp(a),[x2,y2]=mp(b);return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${w}" ${extra}/>`;};
const depotIcon=p=>{const [x,y]=mp(p);return `<rect x="${x-8}" y="${y-8}" width="16" height="16" rx="3" fill="#22d3ee"/>`;};
const miniSvg=(c,t='')=>`<div><svg class="mini" viewBox="0 0 400 300">${c}</svg>${t?`<div class="note" style="text-align:center;margin-top:4px">${t}</div>`:''}</div>`;
function makePlayer(id,frames,draw,ms=1300){
  const root=$(id);root.innerHTML=`<div class="pl-view"></div><div class="pl-cap"></div><div class="pl-ctl"><button class="btn pri" data-a="play">▶ Play</button><button class="btn" data-a="step">Step ›</button><button class="btn" data-a="reset">↺ Reset</button><span></span></div>`;
  let i=0,timer=null;const view=root.querySelector('.pl-view'),cap=root.querySelector('.pl-cap'),n=root.querySelector('.pl-ctl span'),pb=root.querySelector('[data-a=play]');
  const show=()=>{const r=draw(frames[i],i,frames);view.innerHTML=r.html;cap.textContent=r.cap;n.textContent=`Step ${i+1} / ${frames.length}`;};
  const stop=()=>{clearInterval(timer);timer=null;pb.textContent='▶ Play';};
  const step=()=>{if(i<frames.length-1){i++;show();}else stop();};
  pb.onclick=()=>{if(timer){stop();return;}if(i>=frames.length-1){i=0;show();}pb.textContent='⏸ Pause';timer=setInterval(step,ms);};
  root.querySelector('[data-a=step]').onclick=()=>{stop();if(i>=frames.length-1)i=0;else i++;show();};
  root.querySelector('[data-a=reset]').onclick=()=>{stop();i=0;show();};
  show();
}
async function initWorkflow(){
  $('flow').innerHTML=['Input Locations','K-Means Clustering','Nearest Neighbour','2-Opt Optimization','Route Comparison','Best Route','Navigation'].map((t,i,a)=>`<div class="fnode" style="--i:${i}">${t}</div>${i<a.length-1?'<span class="farrow">➜</span>':''}`).join('');
  // --- K-Means demo
  const KP=[[14,18],[22,28],[17,36],[28,15],[72,20],[82,30],[76,10],[63,30],[46,82],[56,72],[38,70],[52,90]].map(([x,y])=>({x,y}));
  const km=await kmeans(KP,3,DEPOT0);const cc=['#3b82f6','#f59e0b','#10b981'];
  const kf=km.history;
  makePlayer('pKmeans',kf,(f,i,all)=>{
    const prev=i>0?all[i-1]:null;let h=seg({x:0,y:0},{x:0,y:0},'none')+depotIcon(DEPOT0);
    KP.forEach((p,pi)=>h+=dot(p,f.assign?cc[f.assign[pi]]:'#5b6b94',6));
    f.centroids.forEach((c,ci)=>{if(f.type==='update'&&prev)h+=seg(prev.centroids[ci],c,cc[ci],2,'stroke-dasharray="4 3"');
      const [x,y]=mp(c);h+=`<path d="M${x} ${y-11} L${x+10} ${y} L${x} ${y+11} L${x-10} ${y}Z" fill="${cc[ci]}" stroke="#fff" stroke-width="2"/>`;});
    const cap=f.type==='init'?'Initialise: farthest-first picks 3 centroids (◆) that are far apart.':
      f.type==='assign'?`Iteration ${f.iter} – assign: each stop joins its nearest centroid (colour = cluster).`:
      f.type==='update'?`Iteration ${f.iter} – update: each centroid moves to the mean of its cluster (dashed line shows the move).`:
      `Converged after ${f.iter} iteration(s). Each cluster is now one vehicle's delivery zone: ${cc.map((c,ci)=>'Vehicle '+(ci+1)+' = '+f.assign.filter(a=>a===ci).length+' stops').join(', ')}.`;
    return {html:miniSvg(h),cap};},1200);
  // --- Nearest Neighbour demo
  const NP=[[18,72],[36,88],[66,82],[88,60],[82,24],[56,12],[24,22],[40,60]].map(([x,y])=>({x,y}));
  const nn=await nearestNeighbour(DEPOT0,NP);
  const nf=[...nn.frames,{final:true}];
  makePlayer('pNN',nf,(f,i)=>{
    let h='',pathPts=[DEPOT0];
    for(let k=0;k<Math.min(i,nn.order.length);k++)pathPts.push(nn.order[k]);
    for(let k=0;k<pathPts.length-1;k++)h+=seg(pathPts[k],pathPts[k+1],'#22d3ee',3);
    if(f.final){h+=seg(pathPts[pathPts.length-1],DEPOT0,'#22d3ee',3,'stroke-dasharray="5 4"');}
    NP.forEach(p=>h+=dot(p,pathPts.includes(p)?'#10b981':'#5b6b94',7));
    if(!f.final){f.remaining.forEach(p=>h+=seg(f.from,p,'#8a9bc0',1,'stroke-dasharray="2 4" opacity=".7"'));h+=seg(f.from,f.next,'#f59e0b',3.5);h+=dot(f.next,'#f59e0b',9);}
    h+=depotIcon(DEPOT0);
    return {html:miniSvg(h),cap:f.final?`All stops visited – return to depot. Total length ${fmt(nn.distance)} units. Greedy choices are fast but not always globally best.`:
      `Step ${i+1}: from ${i===0?'the depot':'the last stop'}, measure ${f.remaining.length} unvisited stop(s) (dotted) and go to the nearest one (orange, ${fmt(f.d)} units).`};},1100);
  // --- 2-Opt demo (start from a deliberately crossed tour)
  const OP=[[20,40],[80,40],[20,80],[80,80]].map(([x,y])=>({x,y})),OD={x:50,y:10,name:'Depot'};
  const op=await twoOpt(OD,OP);
  makePlayer('pOpt',op.frames.length>1?op.frames:[op.frames[0]],(f,i,all)=>{
    const draw=(fr,showEdits)=>{let h='';for(let k=0;k<fr.tour.length-1;k++)h+=seg(fr.tour[k],fr.tour[k+1],'#3b82f6',3);
      if(showEdits&&fr.removed){fr.removed.forEach(e=>h+=seg(e[0],e[1],'#f43f5e',3,'stroke-dasharray="6 4"'));fr.added.forEach(e=>h+=seg(e[0],e[1],'#10b981',4));}
      fr.tour.slice(1,-1).forEach((p,k)=>{const [x,y]=mp(p);h+=`<circle cx="${x}" cy="${y}" r="9" fill="#141e36" stroke="#22d3ee" stroke-width="2"/><text x="${x}" y="${y+4}" text-anchor="middle" font-size="11" fill="#fff">${k+1}</text>`;});
      return h+depotIcon(fr.tour[0]);};
    $('opStat').textContent=`Distance ${fmt(all[0].total)} → ${fmt(f.total)} units (−${fmt(all[0].total-f.total)})`;
    return {html:miniSvg(draw(all[0],false),`Before · ${fmt(all[0].total)} units`)+miniSvg(draw(f,true),`${i===0?'Current':'After swap '+i} · ${fmt(f.total)} units`),
      cap:i===0?'Starting route has crossing edges – a clear sign it can be shortened.':`Swap ${i}: remove the red dashed edges, reverse the stretch between them and reconnect with the green edges. Saves ${fmt(-f.delta)} units.`};},1600);
}

/* =====================================================================
   WIRING
   ===================================================================== */
document.querySelectorAll('.nav-btn').forEach(b=>b.onclick=()=>switchTab(b.dataset.tab));
$('btnAdd').onclick=addLoc;
$('btnSample').onclick=()=>{const have=new Set(S.locs.map(l=>l.name.toLowerCase()));let n=0;
  SAMPLE.forEach(s=>{if(!have.has(s[0].toLowerCase())){S.locs.push(newLoc(...s.slice(0,1),s[1],s[2],s[3],s[4]));n++;}});
  $('depotName').value='Guindy Depot';$('depotX').value=50;$('depotY').value=45;
  renderLocs();toast(n?`Added ${n} sample locations`:'Sample locations are already added',n?'ok':'warn');};
$('btnClear').onclick=()=>{if(S.locs.length&&!confirm('Remove all delivery locations?')) return;S.locs=[];renderLocs();hideErr();toast('All locations cleared');};
$('locBody').addEventListener('input',e=>{const tr=e.target.closest('tr'),f=e.target.dataset.f;if(!tr||!f) return;S.locs[+tr.dataset.i][f]=e.target.value;e.target.classList.remove('bad');updateSummary();});
$('locBody').addEventListener('click',e=>{const b=e.target.closest('[data-del]');if(!b) return;S.locs.splice(+b.dataset.del,1);renderLocs();});
$('nLocs').addEventListener('change',()=>{let n=parseInt($('nLocs').value);if(!(n>=0)){toast('Enter a valid number of locations','err');$('nLocs').value=S.locs.length;return;}
  n=Math.min(n,60);while(S.locs.length<n)addLoc();if(S.locs.length>n)S.locs.length=n;renderLocs();});
$('nVeh').addEventListener('input',updateSummary);
$('btnOpt').onclick=startOptimize;$('bRerun').onclick=startOptimize;
$('bStart').onclick=()=>{S.sim.t=0;playSim();};
$('bPause').onclick=()=>{stopSim();updateBtns();};
$('bResume').onclick=playSim;
$('bReset').onclick=()=>{stopSim();S.sim.t=0;updateSim();updateBtns();};
$('speedSel').onchange=e=>S.sim.mult=+e.target.value;
$('focusSel').onchange=e=>{S.focus=+e.target.value;updateSim();renderCompare();};
$('zIn').onclick=()=>zoomBy(1.4);$('zOut').onclick=()=>zoomBy(1/1.4);$('recenter').onclick=resetView;
$('altBtn').onclick=()=>{S.showAlt=!S.showAlt;document.querySelectorAll('#mapSvg .alt').forEach(g=>g.setAttribute('opacity',S.showAlt?1:0));toast(S.showAlt?'Alternative routes shown':'Alternative routes hidden');};
$('btnCsv').onclick=downloadCsv;
initMapEvents();
SAMPLE.forEach(s=>S.locs.push(newLoc(s[0],s[1],s[2],s[3],s[4])));
renderLocs();updateBtns();
initWorkflow().catch(e=>console.error(e));

/* =====================================================================
   SPLASH SCREEN: car writes the logo -> slide show -> head-on crash -> route icon
   ===================================================================== */
function runSplash(){
  const sp=$('splash');if(!sp) return;
  const timers=[];let done=false;const at=(ms,fn)=>timers.push(setTimeout(fn,ms));
  const finish=()=>{if(done) return;done=true;timers.forEach(clearTimeout);sp.classList.add('out');setTimeout(()=>sp.style.display='none',800);};
  $('splashSkip').onclick=finish;
  document.addEventListener('keydown',e=>{if(e.key==='Escape') finish();},{once:true});
  if(matchMedia('(prefers-reduced-motion:reduce)').matches){sp.classList.add('s4');at(1500,finish);return;}
  function impact(){
    sp.classList.add('hit');$('spStage').classList.add('shake');
    let h='';for(let i=0;i<20;i++){const a=Math.random()*Math.PI*2,d=70+Math.random()*150;
      h+=`<i class="sp-spark" style="--dx:${Math.cos(a)*d}px;--dy:${Math.sin(a)*d-20}px;animation-delay:${Math.random()*.08}s"></i>`;}
    $('spSparks').innerHTML=h;
  }
  at(2700,()=>sp.classList.add('s2'));          // taglines slide in one by one
  at(4800,()=>sp.classList.add('s3'));          // two cars drive towards each other
  at(4800+840,impact);                          // head-on collision
  at(5750,()=>sp.classList.add('s4'));          // route icon bursts out
  at(8000,finish);
}
/* =====================================================================
   BACKGROUND: autonomous cars wandering a faint city grid (canvas, low-cost)
   Each car picks a route at every junction; sensor pulses ping as it passes.
   ===================================================================== */
function initBgCars(){
  const cv=$('bgCars'),ctx=cv.getContext('2d'),G=150,DIRS=[[1,0],[0,1],[-1,0],[0,-1]];
  const PAL=['34,211,238','59,130,246','16,185,129','245,158,11'];
  const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
  let W,H,cols,rows,cars=[],pulses=[],last=0,raf=0;
  const rnd=(a,b)=>a+Math.random()*(b-a);
  function newCar(){
    const c={i:Math.floor(rnd(0,cols)),j:Math.floor(rnd(0,rows)),d:Math.floor(rnd(0,4)),t:Math.random(),
      v:rnd(35,85),rgb:PAL[Math.floor(rnd(0,PAL.length))],hist:[]};
    return c;
  }
  function resize(){
    const dpr=Math.min(2,devicePixelRatio||1);W=innerWidth;H=innerHeight;
    cv.width=W*dpr;cv.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);
    cols=Math.ceil(W/G)+1;rows=Math.ceil(H/G)+1;
    const n=Math.min(26,Math.max(8,Math.round(W*H/60000)));
    cars=Array.from({length:n},newCar);pulses=[];if(reduce) draw(0);
  }
  const pos=c=>{const [dx,dy]=DIRS[c.d],nx=-dy*5,ny=dx*5;   // drive on one side of the lane
    return {x:(c.i+dx*c.t)*G+nx,y:(c.j+dy*c.t)*G+ny,a:Math.atan2(dy,dx)};};
  function step(c,dt){
    c.t+=c.v*dt/G;
    while(c.t>=1){
      c.t-=1;c.i+=DIRS[c.d][0];c.j+=DIRS[c.d][1];
      pulses.push({x:c.i*G,y:c.j*G,age:0,rgb:c.rgb});
      // junction decision: mostly straight, sometimes turn left/right, never U-turn
      const r=Math.random(),turn=r<.6?0:(r<.8?1:3);c.d=(c.d+turn)%4;
      if(c.i<-1||c.j<-1||c.i>cols||c.j>rows){Object.assign(c,newCar(),{i:Math.floor(rnd(0,cols)),j:Math.floor(rnd(0,rows)),t:0});}
    }
  }
  function draw(dt){
    ctx.clearRect(0,0,W,H);
    // faint road network
    ctx.lineWidth=1;ctx.strokeStyle='rgba(59,130,246,.07)';ctx.beginPath();
    for(let i=0;i<=cols;i++){ctx.moveTo(i*G,0);ctx.lineTo(i*G,H);}
    for(let j=0;j<=rows;j++){ctx.moveTo(0,j*G);ctx.lineTo(W,j*G);}
    ctx.stroke();
    ctx.fillStyle='rgba(34,211,238,.10)';
    for(let i=0;i<=cols;i++)for(let j=0;j<=rows;j++){ctx.fillRect(i*G-1.5,j*G-1.5,3,3);}
    // sensor pulses
    pulses=pulses.filter(p=>(p.age+=dt)<1.1);
    pulses.forEach(p=>{const k=p.age/1.1;ctx.strokeStyle=`rgba(${p.rgb},${.35*(1-k)})`;ctx.beginPath();ctx.arc(p.x,p.y,4+k*30,0,6.283);ctx.stroke();});
    // cars with fading light trails
    cars.forEach(c=>{
      const q=pos(c);c.hist.push(q);if(c.hist.length>16)c.hist.shift();
      for(let k=1;k<c.hist.length;k++){
        const a=k/c.hist.length;ctx.strokeStyle=`rgba(${c.rgb},${.42*a*a})`;ctx.lineWidth=1+2.2*a;ctx.lineCap='round';
        ctx.beginPath();ctx.moveTo(c.hist[k-1].x,c.hist[k-1].y);ctx.lineTo(c.hist[k].x,c.hist[k].y);ctx.stroke();}
      ctx.save();ctx.translate(q.x,q.y);ctx.rotate(q.a);
      ctx.fillStyle=`rgba(${c.rgb},.14)`;ctx.beginPath();ctx.arc(0,0,11,0,6.283);ctx.fill();       // glow
      ctx.fillStyle=`rgba(${c.rgb},.85)`;ctx.beginPath();ctx.roundRect?ctx.roundRect(-6,-3,12,6,2.5):ctx.rect(-6,-3,12,6);ctx.fill();
      ctx.fillStyle='rgba(255,255,255,.9)';ctx.fillRect(4,-2.5,2,1.6);ctx.fillRect(4,.9,2,1.6);       // headlights
      ctx.restore();});
  }
  function loop(ts){
    const dt=Math.min(.05,(ts-last)/1000||0);last=ts;
    cars.forEach(c=>step(c,dt));draw(dt);raf=requestAnimationFrame(loop);}
  addEventListener('resize',resize);resize();
  if(reduce) return;
  document.addEventListener('visibilitychange',()=>{cancelAnimationFrame(raf);if(!document.hidden){last=performance.now();raf=requestAnimationFrame(loop);}});
  raf=requestAnimationFrame(loop);
}
initBgCars();
runSplash();
</script>
</body>
</html>
"""


class RouteXHandler(http.server.BaseHTTPRequestHandler):
    """Serves the single embedded page. No other files exist or are needed."""

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
        else:
            self.send_response(204 if path == "/favicon.ico" else 404)
            self.end_headers()

    def log_message(self, fmt, *args):  # keep the console quiet
        pass


def main():
    # Port 0 asks the OS for a free port so the app never collides with another service.
    port = 0
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("127.0.0.1", port), RouteXHandler) as server:
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        print(f"RouteX is running at {url}\nPress Ctrl+C to stop.")
        if "--no-browser" not in sys.argv:
            threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nRouteX stopped.")


if __name__ == "__main__":
    main()
