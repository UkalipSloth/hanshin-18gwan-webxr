// 배포 사이트에서 '이 탐험의 설계' 화면 다시 캡처
import puppeteer from "puppeteer-core";
import { existsSync as __exists } from "node:fs";
const CHROME = process.env.CHROME_PATH || ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"].find(p => __exists(p));
const OUT = process.argv[2];
const BASE = "https://ukalipsloth.github.io/hanshin-18gwan-xr/";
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
window.__click = (txt) => { const b = __q('button').find(b => __vis(b) && b.textContent.includes(txt)); if (b) b.click(); return !!b; };`;
await page.goto(BASE + "?qr=wg7u4s&reset=1&v=" + Date.now(), { waitUntil: "networkidle2", timeout: 120000 });
await sleep(9000); await page.evaluate(H);
await page.evaluate("__click('좋아, 시작')"); await sleep(700);
for (let i = 0; i < 4; i++) { await page.evaluate("(__q('.hx-qz .hx-choice').filter(__vis)[0])?.click()"); await sleep(800); }
await sleep(2000);
await page.screenshot({ path: "dbg1.png" }); console.log("btns", await page.evaluate("__q('button').filter(__vis).map(b=>b.textContent.trim()).join('|')"));
console.log("map", await page.evaluate("__click('지도')")); await sleep(600);
console.log("design", await page.evaluate("__click('설계 보기')")); await sleep(800);
console.log("has frame", await page.evaluate("document.documentElement.outerHTML.includes('설계 틀') || __q('*').some(e=>e.textContent&&e.textContent.includes('설계 틀'))"));
await page.screenshot({ path: OUT });
await browser.close();
