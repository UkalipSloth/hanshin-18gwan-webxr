// 보고서용 앱 화면 캡처 (휴대폰 375x812, 2배 해상도)
import puppeteer from "puppeteer-core";
import { existsSync as __exists } from "node:fs";
const CHROME = process.env.CHROME_PATH || ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"].find(p => __exists(p));
import fs from "node:fs";
const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });
const BASE = "http://localhost:3000/";
const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: "new",
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
});
const page = await browser.newPage();
await page.setViewport({ width: 375, height: 812, deviceScaleFactor: 2, isMobile: true, hasTouch: false });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const H = `
window.__q = (sel) => { const out=[]; const walk=(r)=>{ r.querySelectorAll(sel).forEach(e=>out.push(e)); r.querySelectorAll('*').forEach(e=>e.shadowRoot&&walk(e.shadowRoot)); }; walk(document); return out; };
window.__vis = (e) => e && e.offsetParent !== null;
window.__click = (txt) => { const b = __q('button').find(b => __vis(b) && b.textContent.includes(txt)); if (b) b.click(); return !!b; };
window.__dlg = () => { const d = __q('.hx-dialog')[0]; if (d && d.style.display !== 'none') { d.click(); return true; } return false; };
window.__comps = (name) => { const out=[]; document.querySelector('needle-engine').context.scene.traverse(o => { for (const c of (o.userData?.components ?? [])) if (c.constructor.name === name) out.push(c); }); return out; };`;
const ev = (js) => page.evaluate(js);
const shot = async (name) => { await page.screenshot({ path: `${OUT}/${name}.png` }); console.log("saved", name); };
const go = async (qr, reset) => { await page.goto(BASE + "?qr=" + qr + (reset ? "&reset=1" : ""), { waitUntil: "networkidle2", timeout: 120000 }); await sleep(9000); await ev(H); };
const drainUntil = async (cond, n = 20) => { for (let i = 0; i < n; i++) { if (await ev(cond)) return true; await ev("__dlg()"); await sleep(700); } return false; };

// 1단계: 목표 → 사전 퀴즈 → 소개 → 유품 → 출처 → 추리 → 메인 힌트 일시정지
await go("wg7u4s", true);
await shot("01_objectives");
await ev("__click('좋아, 시작')"); await sleep(700);
await shot("02_prequiz");
for (let i = 0; i < 4; i++) { await ev("(__q('.hx-qz .hx-choice').filter(__vis)[0])?.click()"); await sleep(800); }
await sleep(2500);
await shot("03_stage1_intro");
await drainUntil("!!(__q('.hx-hint')[0]?.textContent)");
await sleep(800);
await shot("04_stage1_relics");
await ev("__comps('RelicTap').find(r=>r.relicId==='robe').onPointerClick({})"); await sleep(2600);
await shot("05_relic_dialog_source");
await ev("__click('📖 출처')"); await sleep(600); await shot("06_source_card"); await ev("__click('닫기')"); await sleep(300);
await ev("__dlg()"); await sleep(600); await ev("__dlg()"); await sleep(800);
await ev("__comps('RelicTap').find(r=>r.relicId==='magazine').onPointerClick({})"); await sleep(1500);
await drainUntil("!!__q('.hx-q').filter(__vis).length");
await sleep(600);
await ev("(__q('.hx-choice').filter(__vis)[0])?.click()"); await sleep(700);
await shot("07_quiz_wrong_hint");
await ev("__click('민주 사회')"); await sleep(1800);
await ev("__click('1953')"); await sleep(2600);
await shot("08_clue_card");
await ev("__click('확인')"); await sleep(1000);
await drainUntil("__q('.hx-pause')[0].style.display==='flex'");
await sleep(600);
await shot("09_main_hint_pause");
await ev("__click('서브 힌트 보기')"); await sleep(600); await shot("10_subhint_guide");

// 가짜 QR 2a: 놀리기 → 배지 → 미니게임 → 서브 힌트
await go("gm4zmk", false);
await sleep(1500); await shot("11_fake_tease");
await drainUntil("!!__q('.hx-card').filter(__vis).length");
await sleep(500); await shot("12_trap_badge");
await ev("__click('미니게임 도전')"); await sleep(900); await shot("13_minigame");
for (let i = 0; i < 5; i++) { await ev("__q('.hx-target')[0].dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))"); await sleep(150); }
await sleep(1200); await shot("14_subhint_code");

// 2단계 장면 (간판)
await go("dqzyjv", false);
await drainUntil("!!(__q('.hx-hint')[0]?.textContent)");
await sleep(1200); await shot("15_stage2_signs");
// 3단계 장면
await go("nhr4jq", false);
await drainUntil("!!(__q('.hx-hint')[0]?.textContent)");
await sleep(1200); await shot("16_stage3_lounge_gpu");
// 4단계 카드 맞추기
await go("j7mebv", false);
await drainUntil("!!__q('.hx-mc').length");
await sleep(600);
await ev(`(()=>{const c=__q('.hx-mc'); const by={}; c.forEach(x=>{const k=x.querySelector('.front').textContent;(by[k]??=[]).push(x)}); const ks=Object.keys(by); by[ks[0]][0].click(); by[ks[0]][1].click(); setTimeout(()=>{by[ks[1]][0].click();},900);})()`);
await sleep(1300); await shot("17_card_matching");
// 5단계 엔딩
await go("b4hw3y", false);
await sleep(3500); await shot("18_finale_mascots");
await drainUntil("!!__q('.hx-gal').filter(__vis).length");
await sleep(500); await shot("19_finale_gallery");
await ev("__click('최종 추리')"); await sleep(1000); await shot("20_final_question");
await ev("__click('좋은 길을 찾아')"); await sleep(2800);
await drainUntil("!!__q('.hx-ta').filter(__vis).length");
await ev("(()=>{const t=__q('.hx-ta')[0]; t.value='내 생각을 용기 있게 말하는 길';})()"); await sleep(300);
await shot("21_reflection");
await ev("__click('카드에 새기기')"); await sleep(800);
for (let i = 0; i < 4; i++) { await sleep(500); await ev("(()=>{const ch=__q('.hx-qz .hx-choice').filter(__vis); const ok=ch.find(b=>/사상계|60주년|좋은 길 —|스스로 생각/.test(b.textContent)); (ok||ch[0])?.click();})()"); await sleep(1100); }
await sleep(800); await shot("22_result");
await ev("__click('계속')"); await sleep(1000); await shot("23_explorer_card");
await ev("__click('확인')"); await sleep(600);
await ev("__click('탐험 기록')"); await sleep(500); await shot("24_map");
await ev("__click('설계 보기')"); await sleep(600); await shot("25_design_screen");
await browser.close();
