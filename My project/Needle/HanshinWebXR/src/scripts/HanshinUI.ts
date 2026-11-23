import { GameState } from "./GameState.js";

/**
 * 모바일 2D HTML 오버레이 UI (AR 세션 중에도 DOM Overlay로 표시됨).
 * 모든 대화/선택지/카드는 Promise 기반 → 씬 스크립트에서 await로 순서대로 진행.
 */
export interface Question { q: string; choices: string[]; answer: number; hint?: string; }
export interface Card { id?: string; name: string; keyword?: string; text: string; }
export interface Action { label: string; primary?: boolean; onClick: () => void; }

const CSS = `
.hx-root{position:absolute;inset:0;pointer-events:none;font-family:"Pretendard","Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;color:#1d1d3a;z-index:10;-webkit-user-select:none;user-select:none}
.hx-root *{box-sizing:border-box}
.hx-top{position:absolute;left:0;right:0;top:0;padding:calc(env(safe-area-inset-top) + 10px) 12px 10px;display:flex;align-items:center;gap:8px;background:linear-gradient(#1b2a6be6,#1b2a6b00);color:#fff;pointer-events:auto}
.hx-floor{font-weight:800;font-size:18px;white-space:nowrap}
.hx-label{font-size:14px;opacity:.85;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hx-clues{display:flex;gap:4px}
.hx-dot{width:28px;height:28px;border-radius:50%;border:2px solid #ffffff88;font-size:13px;font-weight:800;display:flex;align-items:center;justify-content:center;color:#ffffff88}
.hx-dot.on{background:#ffd34d;border-color:#ffd34d;color:#1b2a6b}
.hx-btn-icon{border:0;background:#ffffff26;color:#fff;border-radius:10px;padding:8px 12px;font-size:15px;font-weight:700}
.hx-hint{position:absolute;left:50%;top:calc(env(safe-area-inset-top) + 64px);transform:translateX(-50%);background:#1b2a6bcc;color:#fff;padding:9px 16px;border-radius:20px;font-size:15px;font-weight:700;white-space:nowrap;display:none;animation:hxPulse 1.6s infinite}
.hx-bottom{position:absolute;left:0;right:0;bottom:0;padding:12px 12px calc(env(safe-area-inset-bottom) + 30px);display:flex;flex-direction:column;gap:8px;pointer-events:none}
.hx-dialog{pointer-events:auto;background:#fffffff2;border-radius:18px;padding:14px 16px 12px;box-shadow:0 6px 24px #0004;display:none;animation:hxUp .25s ease-out}
.hx-speaker{display:inline-block;font-size:14px;font-weight:800;color:#fff;padding:3px 10px;border-radius:12px;margin-bottom:6px}
.hx-text{font-size:17px;line-height:1.6;min-height:54px;word-break:keep-all}
.hx-next{text-align:right;font-size:13px;color:#5b4fc4;font-weight:700;margin-top:4px;animation:hxBlink 1s infinite}
.hx-bar{height:3px;border-radius:2px;background:#e3e5f5;margin-top:6px;overflow:hidden}
.hx-bar>div{height:100%;width:0;background:#8f8fd6}
.hx-choices{display:none;flex-direction:column;gap:8px;pointer-events:auto}
.hx-q{background:#1b2a6bf0;color:#fff;border-radius:16px;padding:13px 15px;font-size:17px;font-weight:700;line-height:1.5;word-break:keep-all}
.hx-choice{border:0;background:#fff;border-radius:14px;padding:14px 15px;text-align:left;font-size:16px;font-weight:600;color:#1d1d3a;box-shadow:0 3px 12px #0003;word-break:keep-all}
.hx-choice:active{transform:scale(.98)}
.hx-choice.wrong{background:#ffdfe0;animation:hxShake .35s}
.hx-choice.right{background:#d8f7d8}
.hx-qhint{display:none;background:#fff6d6;border-radius:12px;padding:10px 13px;font-size:15px}
.hx-actions{display:none;gap:8px;pointer-events:auto}
.hx-act{flex:1;border:0;border-radius:14px;padding:15px 10px;font-size:16px;font-weight:800;background:#fff;color:#1b2a6b;box-shadow:0 3px 12px #0003}
.hx-act.primary{background:#2e57c9;color:#fff}
.hx-modal{position:absolute;inset:0;background:#0b1240b3;display:none;align-items:center;justify-content:center;padding:24px;pointer-events:auto;animation:hxFade .25s}
.hx-card{width:min(320px,100%);background:linear-gradient(160deg,#fff,#eef0ff);border-radius:22px;padding:22px 20px 18px;text-align:center;box-shadow:0 10px 40px #0007;animation:hxPop .45s cubic-bezier(.2,1.6,.4,1)}
.hx-card .tag{font-size:11px;font-weight:800;letter-spacing:.1em;color:#5b4fc4}
.hx-card .kw{font-size:42px;font-weight:900;color:#1b2a6b;margin:10px 0 4px}
.hx-card .nm{font-size:16px;font-weight:800;margin-bottom:10px}
.hx-card .tx{white-space:pre-line;font-size:15px;line-height:1.6;color:#444;word-break:keep-all}
.hx-card button{margin-top:16px;width:100%}
.hx-map{width:min(340px,100%);background:#fff;border-radius:22px;padding:18px;box-shadow:0 10px 40px #0007;max-height:90%;overflow:auto}
.hx-map h3{margin:0 0 4px;font-size:17px}
.hx-map p{margin:0 0 12px;font-size:13px;color:#666}
.hx-row{display:flex;align-items:center;gap:10px;padding:12px 10px;border-radius:12px;background:#f3f4fb;margin-bottom:6px;border:0;width:100%;text-align:left;font-size:15px;color:#1d1d3a}
.hx-row b{min-width:38px;color:#1b2a6b}
.hx-row span{flex:1}
.hx-row i{font-style:normal;font-size:12px;font-weight:700;padding:3px 8px;border-radius:10px;background:#e1e3f3;color:#555}
.hx-row i.done{background:#ffd34d;color:#1b2a6b}
.hx-row i.lock{background:#ddd;color:#999}
.hx-row.cur{outline:2px solid #2e57c9}
.hx-row.locked{opacity:.55}
.hx-toast{position:absolute;left:50%;top:38%;transform:translate(-50%,-50%);background:#1b2a6be6;color:#fff;padding:13px 20px;border-radius:14px;font-size:16px;font-weight:700;display:none;text-align:center;width:max-content;max-width:86vw;word-break:keep-all;line-height:1.45}
.hx-loading{position:absolute;inset:0;display:none;align-items:center;justify-content:center;pointer-events:none}
.hx-loading>div{background:#1b2a6be6;color:#fff;border-radius:18px;padding:18px 24px;font-size:16px;font-weight:700;display:flex;flex-direction:column;align-items:center;gap:12px}
.hx-spin{width:34px;height:34px;border-radius:50%;border:4px solid #ffffff44;border-top-color:#ffd34d;animation:hxRot .8s linear infinite}
.hx-arbtn{position:absolute;right:12px;top:calc(env(safe-area-inset-top) + 60px);border:0;border-radius:22px;padding:10px 16px;font-size:15px;font-weight:800;background:#ffd34d;color:#1b2a6b;box-shadow:0 3px 12px #0004;pointer-events:auto;display:none}
.hx-guide{position:absolute;left:50%;top:45%;transform:translate(-50%,-50%);background:#1b2a6bd9;color:#fff;border-radius:18px;padding:16px 20px;font-size:16px;font-weight:700;text-align:center;line-height:1.5;width:max-content;max-width:84vw;word-break:keep-all;display:none;pointer-events:none}
.hx-guide .ico{font-size:34px;display:block;margin-bottom:6px;animation:hxSway 2s ease-in-out infinite}
.hx-arrow{position:absolute;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;background:#ffd34d;color:#1b2a6b;display:none;align-items:center;justify-content:center;font-size:28px;font-weight:900;box-shadow:0 3px 14px #0005;pointer-events:none;animation:hxPulse 1.2s infinite}
.hx-info{width:min(340px,100%);background:#fff;border-radius:22px;padding:22px 20px 18px;box-shadow:0 10px 40px #0007;text-align:center}
.hx-info h3{margin:0 0 8px;font-size:19px;color:#1b2a6b}
.hx-info ol{text-align:left;font-size:15px;line-height:1.6;padding-left:22px;margin:8px 0 6px}
.hx-info p{font-size:13px;color:#666;margin:6px 0 0;word-break:keep-all}
.hx-info .row{display:flex;gap:8px;margin-top:14px}
.hx-pause{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:28px 22px;background:linear-gradient(165deg,#1b2a6b,#3a3f9e 60%,#5b4fc4);color:#fff;pointer-events:auto;text-align:center;animation:hxFade .3s}
.hx-pause .tag{font-size:13px;font-weight:800;letter-spacing:.12em;color:#ffd34d}
.hx-pause .ttl{font-size:15px;opacity:.85}
.hx-pause .main{font-size:24px;font-weight:900;line-height:1.4;word-break:keep-all;background:#ffffff1a;border:2px dashed #ffd34d99;border-radius:18px;padding:18px 16px;max-width:360px}
.hx-pause .sub{font-size:13px;opacity:.75;max-width:340px;word-break:keep-all;line-height:1.5}
.hx-pause .btns{display:flex;flex-direction:column;gap:10px;width:min(340px,100%);margin-top:6px}
.hx-pause .hx-act{width:100%}
.hx-pause .hx-act.ghost{background:transparent;color:#fff;border:2px solid #ffffff88;box-shadow:none}
.hx-photo{width:100%;aspect-ratio:4/3;border-radius:14px;background:#eef0ff center/cover no-repeat;border:2px dashed #9aa4d6;display:flex;align-items:center;justify-content:center;color:#7a83b8;font-size:14px;font-weight:700;margin:8px 0;text-align:center;padding:10px;word-break:keep-all}
.hx-code{font-size:46px;font-weight:900;letter-spacing:.08em;color:#1b2a6b;margin:6px 0}
.hx-code small{display:block;font-size:13px;letter-spacing:0;color:#666;font-weight:600;margin-top:4px}
.hx-fact{background:#fff6d6;border-radius:14px;padding:12px 14px;text-align:left;font-size:14px;line-height:1.6;margin-top:10px;word-break:keep-all}
.hx-fact b{display:block;margin-bottom:4px;color:#8a5a00}
.hx-badge{font-size:54px;line-height:1;margin:4px 0 2px;animation:hxPop .5s cubic-bezier(.2,1.6,.4,1)}
.hx-game{position:absolute;inset:0;display:none;pointer-events:auto;background:#0b124099;animation:hxFade .2s}
.hx-game .bar{position:absolute;left:16px;right:16px;top:calc(env(safe-area-inset-top) + 70px);background:#fff;border-radius:16px;padding:10px 14px;display:flex;justify-content:space-between;font-size:17px;font-weight:900;color:#1b2a6b;box-shadow:0 4px 16px #0004}
.hx-target{position:absolute;width:84px;height:84px;margin:-42px 0 0 -42px;border-radius:50%;border:4px solid #fff;color:#fff;font-size:15px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 20px #0006;transition:left .25s,top .25s;text-align:center;line-height:1.1}
.hx-target:active{transform:scale(.9)}
.hx-memory{width:min(360px,100%);background:#fff;border-radius:22px;padding:16px;box-shadow:0 10px 40px #0007}
.hx-memory h3{margin:0 0 4px;font-size:18px;color:#1b2a6b;text-align:center}
.hx-memory p{margin:0 0 10px;font-size:13px;color:#666;text-align:center}
.hx-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.hx-mc{aspect-ratio:3/4;border-radius:12px;border:0;padding:0;position:relative;perspective:600px;background:transparent}
.hx-mc>div{position:absolute;inset:0;border-radius:12px;backface-visibility:hidden;transition:transform .35s;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:11px;font-weight:800;text-align:center;padding:4px;word-break:keep-all;line-height:1.25;overflow:hidden}
.hx-mc .back{background:linear-gradient(150deg,#1b2a6b,#5b4fc4);color:#ffd34d;font-size:22px}
.hx-mc .front{transform:rotateY(180deg);background:#fff center/cover no-repeat;border:2px solid #d9dcf3;color:#1b2a6b}
.hx-mc .front i{font-style:normal;display:block;font-size:20px;margin-bottom:4px}
.hx-mc.open .back{transform:rotateY(180deg)}
.hx-mc.open .front{transform:rotateY(360deg)}
.hx-mc.done .front{border-color:#ffd34d;box-shadow:0 0 0 2px #ffd34d}
.hx-gal{width:min(360px,100%);background:#fff;border-radius:22px;padding:18px;box-shadow:0 10px 40px #0007;max-height:88%;overflow:auto}
.hx-gal h3{margin:0 0 2px;font-size:18px;color:#1b2a6b}
.hx-gal h4{margin:14px 0 6px;font-size:14px;color:#5b4fc4}
.hx-chips{display:flex;flex-wrap:wrap;gap:6px}
.hx-chip{border-radius:12px;padding:7px 10px;font-size:13px;font-weight:700;background:#f0f1fa;color:#888}
.hx-chip.on{background:#ffd34d;color:#1b2a6b}
@keyframes hxUp{from{transform:translateY(20px);opacity:0}to{transform:none;opacity:1}}
@keyframes hxFade{from{opacity:0}to{opacity:1}}
@keyframes hxPop{from{transform:scale(.6) rotate(-6deg);opacity:0}to{transform:none;opacity:1}}
@keyframes hxShake{0%,100%{transform:none}25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
@keyframes hxBlink{50%{opacity:.3}}
@keyframes hxPulse{50%{opacity:.6}}
@keyframes hxRot{to{transform:rotate(360deg)}}
@keyframes hxSway{0%,100%{transform:rotate(-12deg)}50%{transform:rotate(12deg)}}
`;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, parent?: HTMLElement, html?: string) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    parent?.appendChild(e);
    return e;
}

export class HanshinUI {

    root: HTMLDivElement;
    private floorEl: HTMLElement; private labelEl: HTMLElement; private cluesEl: HTMLElement;
    private hintEl: HTMLElement; private dialogEl: HTMLElement; private speakerEl: HTMLElement; private textEl: HTMLElement;
    private choicesEl: HTMLElement; private actionsEl: HTMLElement; private modalEl: HTMLElement; private toastEl: HTMLElement;
    private loadingEl: HTMLElement; private loadingText: HTMLElement; private arBtn: HTMLButtonElement;
    private guideEl: HTMLElement; private arrowEl: HTMLElement; private barEl: HTMLElement;
    private pauseEl: HTMLElement; private gameEl: HTMLElement;
    private dialogResolve: (() => void) | null = null;
    private toastTimer: any = 0;

    /** 대사 자동 넘김 (읽는 시간이 지나면 다음 줄로). 터치하면 바로 넘어감 */
    autoAdvance = true;

    /** 지도에서 층을 고르면 호출 (HanshinGame이 연결) */
    onSelectFloor: ((floorId: string) => void) | null = null;

    constructor(container: HTMLElement) {
        // needle-engine의 오버레이는 Shadow DOM 안에 있으므로 스타일도 그 루트에 넣어야 적용됨
        const rootNode = container.getRootNode();
        const styleHost: ParentNode = rootNode instanceof ShadowRoot ? rootNode : document.head;
        if (!styleHost.querySelector("#hx-style")) {
            const s = document.createElement("style"); s.id = "hx-style"; s.textContent = CSS; styleHost.appendChild(s);
        }
        this.root = el("div", "hx-root") as HTMLDivElement;
        container.appendChild(this.root);

        const top = el("div", "hx-top", this.root);
        this.floorEl = el("div", "hx-floor", top);
        this.labelEl = el("div", "hx-label", top);
        this.cluesEl = el("div", "hx-clues", top);
        const mapBtn = el("button", "hx-btn-icon", top, "지도");
        mapBtn.onclick = (e) => { e.stopPropagation(); this.showMap(); };

        this.hintEl = el("div", "hx-hint", this.root);

        const bottom = el("div", "hx-bottom", this.root);
        this.choicesEl = el("div", "hx-choices", bottom);
        this.dialogEl = el("div", "hx-dialog", bottom);
        this.speakerEl = el("div", "hx-speaker", this.dialogEl);
        this.textEl = el("div", "hx-text", this.dialogEl);
        el("div", "hx-next", this.dialogEl, "터치해서 넘기기 ▶");
        this.barEl = el("div", undefined, el("div", "hx-bar", this.dialogEl));
        this.dialogEl.onclick = (e) => { e.stopPropagation(); const r = this.dialogResolve; this.dialogResolve = null; r?.(); };
        this.actionsEl = el("div", "hx-actions", bottom);

        this.arBtn = el("button", "hx-arbtn", this.root, "📷 AR로 보기") as HTMLButtonElement;
        this.guideEl = el("div", "hx-guide", this.root);
        this.arrowEl = el("div", "hx-arrow", this.root, "➜");
        this.loadingEl = el("div", "hx-loading", this.root);
        const lb = el("div", undefined, this.loadingEl);
        el("div", "hx-spin", lb);
        this.loadingText = el("div", undefined, lb);
        this.pauseEl = el("div", "hx-pause", this.root);
        this.gameEl = el("div", "hx-game", this.root);
        this.modalEl = el("div", "hx-modal", this.root);
        this.toastEl = el("div", "hx-toast", this.root);

        // UI 위 터치가 3D 씬으로 새지 않게
        for (const e of [top, this.dialogEl, this.choicesEl, this.actionsEl, this.modalEl, this.arBtn, this.pauseEl, this.gameEl]) {
            e.addEventListener("pointerdown", ev => ev.stopPropagation());
        }
        this.refreshHeader();
    }

    // ---------- header ----------
    setFloor(floor: string, label: string) {
        this.floorEl.textContent = floor;
        this.labelEl.textContent = label;
        this.refreshHeader();
    }

    refreshHeader() {
        this.cluesEl.innerHTML = "";
        const letters = ["A", "B", "C"];
        GameState.requiredClues.forEach((id, i) => {
            el("div", "hx-dot" + (GameState.hasClue(id) ? " on" : ""), this.cluesEl, letters[i] ?? String(i + 1));
        });
        const b = GameState.data.badges.length;
        if (b) el("div", "hx-dot on", this.cluesEl, "🏅" + b).style.width = "auto";
    }

    // ---------- hint ----------
    hint(text: string | null) {
        this.hintEl.style.display = text ? "block" : "none";
        if (text) this.hintEl.textContent = text;
    }

    toast(text: string, ms = 1800) {
        this.toastEl.textContent = text;
        this.toastEl.style.display = "block";
        clearTimeout(this.toastTimer);
        this.toastTimer = setTimeout(() => this.toastEl.style.display = "none", ms);
    }

    /** 층 이동 중 로딩 표시 (null = 숨김) */
    loading(text: string | null) {
        this.loadingEl.style.display = text ? "flex" : "none";
        if (text) this.loadingText.innerHTML = text;
    }

    /** 화면 가운데 큰 안내 (AR 배치 안내 등). null = 숨김 */
    guide(html: string | null) {
        this.guideEl.style.display = html ? "block" : "none";
        if (html) this.guideEl.innerHTML = html;
    }

    /** 화면 밖 대상 방향 화살표. x,y = 화면 px, angle = 라디안(0 = 오른쪽). null = 숨김 */
    arrow(x: number | null, y = 0, angle = 0) {
        if (x === null) { this.arrowEl.style.display = "none"; return; }
        this.arrowEl.style.display = "flex";
        this.arrowEl.style.left = x + "px"; this.arrowEl.style.top = y + "px";
        this.arrowEl.style.transform = `rotate(${angle}rad)`;
    }

    /** 자체 AR 버튼 (Needle 기본 버튼 대신: 대화창과 겹치지 않고, 누르면 먼저 안내를 보여 줌) */
    setARButton(visible: boolean, onClick?: () => void) {
        this.arBtn.style.display = visible ? "block" : "none";
        if (onClick) this.arBtn.onclick = (e) => { e.stopPropagation(); onClick(); };
    }

    /** AR 시작 전 안내 (카메라 권한 팝업이 놀랍지 않도록). 시작하면 true */
    arIntro(): Promise<boolean> {
        this.modalEl.innerHTML = "";
        this.modalEl.style.display = "flex";
        const c = el("div", "hx-info", this.modalEl);
        el("h3", undefined, c, "📷 AR로 마스코트 만나기");
        el("ol", undefined, c, "<li>곧 <b>카메라·주변 인식 권한</b>을 물어봐요. <b>허용</b>을 눌러 주세요.</li><li>휴대폰으로 <b>바닥을 천천히</b> 비춰요.</li><li>바닥에 <b>동그란 링</b>이 보이면 화면을 <b>톡</b> 눌러요.</li>");
        el("p", undefined, c, "카메라 화면은 저장되거나 전송되지 않아요. 두 손가락으로 크기·방향을 바꿀 수 있어요.");
        const row = el("div", "row", c);
        const no = el("button", "hx-act", row, "취소");
        const yes = el("button", "hx-act primary", row, "시작하기");
        return new Promise(res => {
            no.onclick = (e) => { e.stopPropagation(); this.modalEl.style.display = "none"; res(false); };
            yes.onclick = (e) => { e.stopPropagation(); this.modalEl.style.display = "none"; res(true); };
        });
    }

    // ---------- dialogue ----------
    /** 여러 줄 대사를 한 줄씩 보여주고, 모두 읽으면 resolve */
    async say(speaker: string, lines: string[], color = "#2e57c9", onLine?: (i: number) => void) {
        this.clearBottom();
        this.dialogEl.style.display = "block";
        this.speakerEl.textContent = speaker;
        this.speakerEl.style.background = color;
        this.speakerEl.style.display = speaker ? "inline-block" : "none";
        for (let i = 0; i < lines.length; i++) {
            // "한고미: 대사" 형식이면 화자 자동 분리
            const m = /^(\S{2,4}):\s*(.*)$/.exec(lines[i]);
            if (m) { this.speakerEl.textContent = m[1]; this.speakerEl.style.display = "inline-block"; }
            onLine?.(i);
            const text = m ? m[2] : lines[i];
            await this.typewrite(text);
            await this.waitLine(text.length);
        }
        this.dialogEl.style.display = "none";
    }

    /** 터치하거나, 자동 넘김이면 읽을 시간(글자 수 기준)이 지나면 다음 줄 */
    private waitLine(chars: number) {
        return new Promise<void>(res => {
            let timer: any = 0, raf = 0;
            const done = () => { clearTimeout(timer); cancelAnimationFrame(raf); this.barEl.style.width = "0"; this.dialogResolve = null; res(); };
            this.dialogResolve = done;
            if (!this.autoAdvance) return;
            const ms = 2200 + chars * 75;
            const t0 = performance.now();
            const tick = () => { this.barEl.style.width = Math.min(100, (performance.now() - t0) / ms * 100) + "%"; raf = requestAnimationFrame(tick); };
            tick();
            timer = setTimeout(done, ms);
        });
    }

    private typewrite(text: string) {
        return new Promise<void>(res => {
            let i = 0;
            this.textEl.textContent = "";
            const skip = () => { i = text.length; };
            this.dialogResolve = skip; // 타이핑 중 터치 → 즉시 전체 표시
            const tick = () => {
                i = Math.min(text.length, i + 2);
                this.textEl.textContent = text.slice(0, i);
                if (i < text.length) setTimeout(tick, 22);
                else { this.dialogResolve = null; res(); }
            };
            tick();
        });
    }

    // ---------- choices (추리 선택지) ----------
    /** 정답을 고를 때까지 반복. 오답 횟수를 반환 */
    ask(question: Question): Promise<number> {
        this.clearBottom();
        this.choicesEl.style.display = "flex";
        this.choicesEl.innerHTML = "";
        el("div", "hx-q", this.choicesEl).textContent = question.q;
        const hint = el("div", "hx-qhint", this.choicesEl);
        let wrong = 0;
        // 대화창을 연타하다 선택지가 눌리는 것 방지 (등장 직후 0.5초 입력 무시)
        const readyAt = performance.now() + 500;
        return new Promise(res => {
            question.choices.forEach((c, idx) => {
                const b = el("button", "hx-choice", this.choicesEl);
                b.textContent = `${idx + 1}. ${c}`;
                b.onclick = (e) => {
                    e.stopPropagation();
                    if (performance.now() < readyAt) return;
                    if (idx === question.answer) {
                        b.classList.add("right");
                        setTimeout(() => { this.choicesEl.style.display = "none"; res(wrong); }, 550);
                    }
                    else {
                        wrong++;
                        b.classList.remove("wrong"); void b.offsetWidth; b.classList.add("wrong");
                        if (question.hint) { hint.style.display = "block"; hint.textContent = "💡 " + question.hint; }
                    }
                };
            });
        });
    }

    // ---------- actions ----------
    actions(list: Action[]) {
        this.clearBottom();
        this.actionsEl.style.display = list.length ? "flex" : "none";
        this.actionsEl.innerHTML = "";
        for (const a of list) {
            const b = el("button", "hx-act" + (a.primary ? " primary" : ""), this.actionsEl);
            b.textContent = a.label;
            b.onclick = (e) => { e.stopPropagation(); a.onClick(); };
        }
    }

    clearBottom() {
        this.dialogEl.style.display = "none";
        this.choicesEl.style.display = "none";
        this.actionsEl.style.display = "none";
        this.dialogResolve = null;
    }

    // ---------- card ----------
    showCard(card: Card, tag = "단서 카드 획득!"): Promise<void> {
        this.modalEl.innerHTML = "";
        this.modalEl.style.display = "flex";
        const c = el("div", "hx-card", this.modalEl);
        el("div", "tag", c, tag);
        if (card.keyword) el("div", "kw", c).textContent = card.keyword;
        el("div", "nm", c).textContent = card.name;
        el("div", "tx", c).textContent = card.text;
        const b = el("button", "hx-act primary", c, "확인");
        this.refreshHeader();
        return new Promise(res => b.onclick = (e) => { e.stopPropagation(); this.modalEl.style.display = "none"; res(); });
    }

    // ---------- 메인 힌트 후 일시정지 화면 (XR이 아닌 2D 화면) ----------
    /** 반환: "sub" = 서브 힌트 보기, "exit" = XR 종료 */
    pauseHint(stage: string, main: string): Promise<"sub" | "exit"> {
        this.clearBottom();
        this.pauseEl.innerHTML = "";
        this.pauseEl.style.display = "flex";
        el("div", "tag", this.pauseEl, "NEXT MISSION");
        el("div", "ttl", this.pauseEl).textContent = `${stage} QR은 여기에 숨어 있어요`;
        el("div", "main", this.pauseEl).textContent = main;
        el("div", "sub", this.pauseEl, "이 수업을 듣거나 검색해 본 사람이라면 금방 찾을 거예요.<br>모르겠다면 <b>서브 힌트</b>를 확인해 보세요!");
        const btns = el("div", "btns", this.pauseEl);
        const sub = el("button", "hx-act primary", btns, "🔍 서브 힌트 보기");
        const exit = el("button", "hx-act ghost", btns, "XR 종료");
        return new Promise(res => {
            sub.onclick = (e) => { e.stopPropagation(); res("sub"); };
            exit.onclick = (e) => { e.stopPropagation(); res("exit"); };
        });
    }

    /** 일시정지 화면을 '탐험 대기' 상태로 (XR 종료 후) */
    pauseIdle(main: string, onReplay: () => void) {
        this.pauseEl.innerHTML = "";
        this.pauseEl.style.display = "flex";
        el("div", "tag", this.pauseEl, "탐험 일시정지");
        el("div", "ttl", this.pauseEl, "다음 QR을 찾아 떠나 볼까요?");
        el("div", "main", this.pauseEl).textContent = main;
        el("div", "sub", this.pauseEl, "QR을 찍으면 바로 이어서 탐험할 수 있어요. (진행 상황은 이 휴대폰에 저장돼요)");
        const btns = el("div", "btns", this.pauseEl);
        const map = el("button", "hx-act ghost", btns, "내 탐험 기록 보기");
        const again = el("button", "hx-act ghost", btns, "이 스테이지 다시 보기");
        map.onclick = (e) => { e.stopPropagation(); this.showMap(); };
        again.onclick = (e) => { e.stopPropagation(); this.hidePause(); onReplay(); };
    }

    hidePause() { this.pauseEl.style.display = "none"; }

    /** 정보 카드 모달 (서브 힌트 안내, 사진, 배지 등) */
    infoCard(build: (c: HTMLElement) => void, buttons: { label: string; primary?: boolean }[] = [{ label: "확인", primary: true }]): Promise<number> {
        this.modalEl.innerHTML = "";
        this.modalEl.style.display = "flex";
        const c = el("div", "hx-card", this.modalEl);
        build(c);
        const row = el("div", undefined, c);
        row.style.display = "flex"; row.style.gap = "8px"; row.style.marginTop = "14px";
        return new Promise(res => buttons.forEach((b, i) => {
            const btn = el("button", "hx-act" + (b.primary ? " primary" : ""), row, b.label);
            btn.style.marginTop = "0";
            btn.onclick = (e) => { e.stopPropagation(); this.modalEl.style.display = "none"; res(i); };
        }));
    }

    /** 사진 슬롯: 파일이 없으면 '촬영 예정' 빈칸 */
    photo(parent: HTMLElement, src: string | undefined, caption: string) {
        const box = el("div", "hx-photo", parent);
        box.textContent = caption;
        if (!src) return box;
        const img = new Image();
        img.onload = () => { box.textContent = ""; box.style.backgroundImage = `url("${src}")`; box.style.borderStyle = "solid"; };
        img.src = src;
        return box;
    }

    // ---------- 10초 미니게임: 도망다니는 마스코트를 n번 터치 ----------
    minigame(name: string, color: string, seconds = 10, taps = 5): Promise<boolean> {
        this.clearBottom();
        this.gameEl.innerHTML = "";
        this.gameEl.style.display = "block";
        const bar = el("div", "bar", this.gameEl);
        const left = el("span", undefined, bar); const cnt = el("span", undefined, bar);
        const t = el("div", "hx-target", this.gameEl) as HTMLElement;
        t.style.background = color; t.textContent = name;
        let hit = 0; const end = performance.now() + seconds * 1000;
        const move = () => {
            const w = this.root.clientWidth, h = this.root.clientHeight;
            t.style.left = (60 + Math.random() * Math.max(10, w - 120)) + "px";
            t.style.top = (170 + Math.random() * Math.max(10, h - 340)) + "px";
        };
        move();
        return new Promise(res => {
            const hop = setInterval(move, 900);
            const tick = setInterval(() => {
                const ms = Math.max(0, end - performance.now());
                left.textContent = `⏱ ${(ms / 1000).toFixed(1)}초`;
                cnt.textContent = `잡은 횟수 ${hit} / ${taps}`;
                if (ms <= 0) finish(false);
            }, 50);
            const finish = (ok: boolean) => { clearInterval(hop); clearInterval(tick); this.gameEl.style.display = "none"; res(ok); };
            t.onpointerdown = (e) => {
                e.stopPropagation(); e.preventDefault();
                hit++; cnt.textContent = `잡은 횟수 ${hit} / ${taps}`; move();
                if (hit >= taps) finish(true);
            };
        });
    }

    // ---------- 4단계: 교수님 포토카드 짝 맞추기 ----------
    memoryGame(profs: { id: string; name: string; course: string; room: string; photo?: string; color?: string }[], onMatch?: (id: string) => void): Promise<number> {
        this.clearBottom();
        this.modalEl.innerHTML = "";
        this.modalEl.style.display = "flex";
        const box = el("div", "hx-memory", this.modalEl);
        el("h3", undefined, box, "🃏 교수님 포토카드를 찾아라!");
        const info = el("p", undefined, box);
        const grid = el("div", "hx-grid", box);
        const deck = [...profs, ...profs].map(p => ({ p, r: Math.random() })).sort((a, b) => a.r - b.r).map(x => x.p);
        let first: { b: HTMLElement; id: string } | null = null, lock = false, pairs = 0, tries = 0;
        const upd = () => info.textContent = `${pairs} / ${profs.length} 쌍 · 뒤집은 횟수 ${tries}`;
        upd();
        return new Promise(res => {
            for (const p of deck) {
                const b = el("button", "hx-mc", grid);
                el("div", "back", b, "18");
                const f = el("div", "front", b);
                f.innerHTML = `<i>🎓</i>${p.name}<br><span style="font-weight:600;color:#666">${p.course}</span>`;
                if (p.photo) { const img = new Image(); img.onload = () => { f.innerHTML = ""; f.style.backgroundImage = `url("${p.photo}")`; }; img.src = p.photo; }
                b.onclick = (e) => {
                    e.stopPropagation();
                    if (lock || b.classList.contains("open")) return;
                    b.classList.add("open");
                    if (!first) { first = { b, id: p.id }; return; }
                    tries++;
                    const a = first; first = null;
                    if (a.id === p.id) {
                        a.b.classList.add("done"); b.classList.add("done"); pairs++; upd();
                        onMatch?.(p.id);
                        if (pairs >= profs.length) setTimeout(() => { this.modalEl.style.display = "none"; res(tries); }, 700);
                    } else {
                        lock = true; upd();
                        setTimeout(() => { a.b.classList.remove("open"); b.classList.remove("open"); lock = false; }, 800);
                    }
                };
            }
        });
    }

    // ---------- 5단계: 모은 것 한눈에 ----------
    gallery(title: string, sections: { name: string; items: { label: string; on: boolean }[] }[], button = "계속"): Promise<void> {
        this.modalEl.innerHTML = "";
        this.modalEl.style.display = "flex";
        const g = el("div", "hx-gal", this.modalEl);
        el("h3", undefined, g).textContent = title;
        for (const sec of sections) {
            el("h4", undefined, g).textContent = `${sec.name} (${sec.items.filter(i => i.on).length}/${sec.items.length})`;
            const chips = el("div", "hx-chips", g);
            for (const it of sec.items) el("span", "hx-chip" + (it.on ? " on" : ""), chips).textContent = it.on ? it.label : "？ " + it.label.replace(/./g, "·").slice(0, 6);
        }
        const b = el("button", "hx-act primary", g, button);
        b.style.width = "100%"; b.style.marginTop = "16px";
        return new Promise(res => b.onclick = (e) => { e.stopPropagation(); this.modalEl.style.display = "none"; res(); });
    }

    // ---------- floor map ----------
    /** 탐험 기록 (진행 현황만 보여 줌, 층 이동은 QR로만) */
    showMap(currentId?: string) {
        this.modalEl.innerHTML = "";
        this.modalEl.style.display = "flex";
        const m = el("div", "hx-map", this.modalEl);
        el("h3", undefined, m, "18관 탐험 기록");
        const d = GameState.data;
        el("p", undefined, m, `단서 ${GameState.requiredClues.filter(c => GameState.hasClue(c)).length}/${GameState.requiredClues.length} · 함정 배지 ${d.badges.length}/${GameState.fakes.length} · 포토카드 ${d.profCards.length}/${GameState.professors.length}<br>다음 QR은 메인 힌트를 따라 직접 찾아야 해요!`);
        for (const f of GameState.floors) {
            const row = el("div", "hx-row" + (f.id === currentId ? " cur" : ""), m);
            el("b", undefined, row).textContent = f.floor.replace("STAGE ", "S");
            el("span", undefined, row).textContent = f.label;
            let status = "미발견", cls = "";
            if (GameState.floorCleared(f.id)) { status = "완료"; cls = "done"; }
            else if (d.visited.includes(f.id)) status = "진행 중";
            el("i", cls, row).textContent = status;
        }
        const close = el("button", "hx-act", m, "닫기");
        close.style.width = "100%"; close.style.marginTop = "8px";
        close.onclick = (e) => { e.stopPropagation(); this.modalEl.style.display = "none"; };
    }

    dispose() { this.root.remove(); }
}
