// 배포 사이트를 자동으로 플레이하며 화면을 프레임 단위로 녹화 (CDP screencast)
import puppeteer from "puppeteer-core";
import { existsSync as __exists } from "node:fs";
const CHROME = process.env.CHROME_PATH || ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"].find(p => __exists(p));
import fs from "node:fs";
import path from "node:path";
const OUT = process.argv[2];               // 프레임 폴더
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });
const BASE = "https://ukalipsloth.github.io/hanshin-18gwan-xr/";
const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: "new",
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
});
const page = await browser.newPage();
await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: false });
const cdp = await page.createCDPSession();
const frames = [];
cdp.on("Page.screencastFrame", async (f) => {
    const n = frames.length;
    const file = path.join(OUT, `f${String(n).padStart(5, "0")}.jpg`);
    fs.writeFileSync(file, Buffer.from(f.data, "base64"));
    frames.push({ file, t: f.metadata.timestamp });
    try { await cdp.send("Page.screencastFrameAck", { sessionId: f.sessionId }); } catch {}
});
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const H = `
window.__q = (sel) => { const out=[]; const walk=(r)=>{ r.querySelectorAll(sel).forEach(e=>out.push(e)); r.querySelectorAll('*').forEach(e=>e.shadowRoot&&walk(e.shadowRoot)); }; walk(document); return out; };
window.__vis = (e) => e && e.offsetParent !== null;
window.__click = (txt) => { const b = __q('button').find(b => __vis(b) && b.textContent.includes(txt)); if (b) b.click(); return !!b; };
window.__dlg = () => { const d = __q('.hx-dialog')[0]; if (d && d.style.display !== 'none') { d.click(); return true; } return false; };
window.__comps = (name) => { const out=[]; document.querySelector('needle-engine').context.scene.traverse(o => { for (const c of (o.userData?.components ?? [])) if (c.constructor.name === name || (name==='RelicTap' && c && 'relicId' in c)) out.push(c); }); return out; };
window.__cap = (txt) => { let c=document.getElementById('demo-cap'); if(!c){ c=document.createElement('div'); c.id='demo-cap'; c.style.cssText='position:fixed;left:8px;right:8px;bottom:8px;z-index:2147483647;background:rgba(30,28,82,.92);color:#fff;font:700 15px/1.35 "Malgun Gothic",sans-serif;padding:8px 12px;border-radius:10px;text-align:center;pointer-events:none;word-break:keep-all'; document.body.appendChild(c);} c.textContent=txt; c.style.display=txt?'block':'none'; };
window.__card = (title, sub) => { let c=document.getElementById('demo-card'); if(!c){ c=document.createElement('div'); c.id='demo-card'; c.style.cssText='position:fixed;inset:0;z-index:2147483647;background:#1e1c52;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-family:"Malgun Gothic",sans-serif;padding:24px;word-break:keep-all'; document.body.appendChild(c);} c.innerHTML='<div style="font:800 26px/1.35 inherit;color:#ffe27a;margin-bottom:14px">'+title+'</div><div style="font:500 15px/1.6 inherit">'+sub+'</div>'; c.style.display='flex'; };
window.__uncard = () => { const c=document.getElementById('demo-card'); if(c) c.style.display='none'; };`;
const ev = (js) => page.evaluate(js);
const go = async (qr, reset) => {
    await page.goto(BASE + "?qr=" + qr + (reset ? "&reset=1" : ""), { waitUntil: "networkidle2", timeout: 120000 });
    await ev(H);
    await sleep(8000);
};
const cap = (t) => ev(`__cap(${JSON.stringify(t)})`);
const drainUntil = async (cond, n = 25, gap = 1700) => { for (let i = 0; i < n; i++) { if (await ev(cond)) return true; await ev("__dlg()"); await sleep(gap); } return false; };

await cdp.send("Page.startScreencast", { format: "jpeg", quality: 80, maxWidth: 780, maxHeight: 1688, everyNthFrame: 1 });

// 0. 타이틀
await page.goto("about:blank"); await ev(H);
await ev(`document.body.style.background='#1e1c52'; __card('18관의 비밀을 찾아라', '한신대학교 장준하통일관(18관) QR·WebXR 역사 추리 탐험<br><br>웹 시연 영상 (3D 화면 모드)<br>현장에서는 QR을 찍어 AR로 체험합니다')`);
await sleep(4000);

// 1. 1단계
await go("wg7u4s", true);
await cap("1단계 · 학습 목표 3개를 먼저 보여 줍니다"); await sleep(3500);
await ev("__click('좋아, 시작')"); await sleep(800);
await cap("탐험 전 퀴즈 · 사전 지식 확인 (정답은 끝에 공개)"); await sleep(1500);
for (let i = 0; i < 4; i++) { await ev("(__q('.hx-qz .hx-choice').filter(__vis)[0])?.click()"); await sleep(1300); }
await cap("마스코트 한고미가 규칙을 안내합니다"); await sleep(1500);
await drainUntil("!!(__q('.hx-hint')[0]?.textContent)");
await cap("빛나는 유품을 눌러 관찰합니다 · 두루마기"); await sleep(1500);
await ev("__comps('RelicTap').find(r=>r.relicId==='robe').onPointerClick({})"); await sleep(3500);
await cap("📖 출처 · 모든 사실에 근거 기사를 붙였습니다"); await ev("__click('📖 출처')"); await sleep(3000); await ev("__click('닫기')"); await sleep(500);
await ev("__dlg()"); await sleep(1500); await ev("__dlg()"); await sleep(1000);
await cap("『사상계』를 관찰하고 추리 문제를 풉니다");
await ev("__comps('RelicTap').find(r=>r.relicId==='magazine').onPointerClick({})"); await sleep(1500);
await drainUntil("!!__q('.hx-q').filter(__vis).length");
await sleep(1200);
await cap("오답이면 정답 대신 💡 힌트를 주고 다시 도전합니다");
await ev("(__q('.hx-choice').filter(__vis)[0])?.click()"); await sleep(3000);
await ev("__click('민주 사회')"); await sleep(2200);
await ev("__click('1953')"); await sleep(2500);
await cap("단서 카드 A · 민주주의"); await sleep(2500);
await ev("__click('확인')"); await sleep(1000);
await cap("단계를 마치면 다음 장소의 메인 힌트가 나타납니다");
await drainUntil("__q('.hx-pause')[0].style.display==='flex'");
await sleep(4500);
await cap("찾기 어렵다면 근처 가짜 QR에 서브 힌트가 숨어 있어요");
await ev("__click('서브 힌트 보기')"); await sleep(3500);

// 2. 가짜 QR
await cap("");
await go("gm4zmk", false);
await cap("가짜 QR · 마스코트가 놀리고 함정 배지를 줍니다");
await drainUntil("!!__q('.hx-card').filter(__vis).length", 25, 1500);
await sleep(2500);
await cap("10초 미니게임에 성공하면 서브 힌트가 공개됩니다");
await ev("__click('미니게임 도전')"); await sleep(1500);
for (let i = 0; i < 5; i++) { await ev("__q('.hx-target')[0]?.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))"); await sleep(700); }
await sleep(1500);
await cap("서브 힌트 A · 강의실 번호 18207과 읽는 법"); await sleep(4000);

// 3. 2단계
await cap("");
await go("dqzyjv", false);
await cap("2단계 18207 · 한꾸와 함께 옛 간판·새 간판으로 건물 이름의 변화를 추리");
await drainUntil("!!(__q('.hx-hint')[0]?.textContent)", 25, 1500);
await sleep(3500);

// 4. 4단계
await cap("");
await go("j7mebv", false);
await cap("4단계 조커 · 교수님 카드 짝 맞추기 (사진 대신 이름 카드)");
await drainUntil("!!__q('.hx-mc').length", 25, 1500);
await sleep(1500);
await ev(`(async()=>{const c=__q('.hx-mc'); const by={}; c.forEach(x=>{const k=x.querySelector('.front').textContent;(by[k]??=[]).push(x)}); for (const k of Object.keys(by)) { by[k][0].click(); await new Promise(r=>setTimeout(r,700)); by[k][1].click(); await new Promise(r=>setTimeout(r,1300)); }})()`);
await sleep(7000);

// 5. 5단계
await cap("");
await go("b4hw3y", false);
await cap("5단계 18308 · 마스코트 3종이 모두 모입니다"); await sleep(4000);
await drainUntil("!!__q('.hx-gal').filter(__vis).length", 25, 1700);
await cap("모은 단서 카드·포토카드·유품을 다시 확인합니다"); await sleep(3500);
await ev("__click('최종 추리')"); await sleep(1500);
await cap("최종 추리 · 단서를 연결해 18관의 의미를 찾습니다"); await sleep(3000);
await ev("__click('좋은 길을 찾아')"); await sleep(3000);
await drainUntil("!!__q('.hx-ta').filter(__vis).length", 25, 1700);
await cap("성찰 · 오늘 나에게 '좋은 길'은?");
await ev("(()=>{const t=__q('.hx-ta')[0]; t.value='내 생각을 용기 있게 말하는 길'; t.dispatchEvent(new Event('input',{bubbles:true}));})()"); await sleep(2500);
await ev("__click('카드에 새기기')"); await sleep(1000);
await cap("탐험 후 퀴즈 · 사전 퀴즈와 같은 문항 (선지 순서는 섞음)");
for (let i = 0; i < 4; i++) { await sleep(800); await ev("(()=>{const ch=__q('.hx-qz .hx-choice').filter(__vis); const ok=ch.find(b=>/사상계|60주년|좋은 길 —|스스로 생각/.test(b.textContent)); (ok||ch[0])?.click();})()"); await sleep(1400); }
await sleep(1000);
await cap("사전·사후 점수를 비교해 보여 줍니다"); await sleep(3500);
await ev("__click('계속')"); await sleep(1200);
await cap("18관 탐험가 카드 · 성찰 문장이 새겨집니다"); await sleep(3500);
await ev("__click('확인')"); await sleep(800);
await ev("__click('탐험 기록')"); await sleep(1200);
await cap("이 탐험의 설계 · GBL → 상황학습·스캐폴딩 → Gagné·ARCS");
await ev("__click('설계 보기')"); await sleep(5000);

// 6. 엔딩
await cap("");
await ev(`__card('직접 체험해 보세요', 'ukalipsloth.github.io/hanshin-18gwan-xr<br><br>18관 현장의 QR을 휴대폰 기본 카메라로 찍으면<br>Android Chrome에서는 AR로 마스코트가 나타납니다<br><br>2026-2 PD학기제 · 정지원 · 박주호')`);
await sleep(4500);

await cdp.send("Page.stopScreencast");
await sleep(500);
fs.writeFileSync(path.join(OUT, "frames.json"), JSON.stringify(frames));
console.log("frames", frames.length, "duration", (frames.at(-1).t - frames[0].t).toFixed(1));
await browser.close();
