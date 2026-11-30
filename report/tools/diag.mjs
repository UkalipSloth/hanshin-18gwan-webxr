// 도식 HTML → PNG (요소별 캡처)
import puppeteer from "puppeteer-core";
import { existsSync as __exists } from "node:fs";
const CHROME = process.env.CHROME_PATH || ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"].find(p => __exists(p));
import path from "node:path";
const [, , html, out] = process.argv;
const browser = await puppeteer.launch({ executablePath: CHROME, headless: "new" });
const page = await browser.newPage();
await page.setViewport({ width: 1100, height: 900, deviceScaleFactor: 2 });
await page.goto("file:///" + html.replace(/\\/g, "/"), { waitUntil: "load" });
for (const id of await page.$$eval(".fig", els => els.map(e => e.id))) {
    const el = await page.$("#" + id);
    await el.screenshot({ path: path.join(out, "diag_" + id + ".png") });
    console.log("saved", id);
}
await browser.close();
