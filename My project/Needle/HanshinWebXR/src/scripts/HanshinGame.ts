import { Behaviour, NeedleXRSession, OrbitControls, registerType, SceneSwitcher, serializable, WebARSessionRoot, WebXR } from "@needle-tools/engine";
import { Object3D, Vector3 } from "three";
import { GameState } from "./GameState.js";
import { HanshinUI } from "./HanshinUI.js";

/**
 * Main 씬 루트 컨트롤러.
 * - QR 주소의 ?qr=N 을 읽어 SceneSwitcher의 N번째 씬(층)을 로드
 *   (SceneSwitcher.scenes 순서 = scenario.json floors[].qr 순서: 0 로비, 1 1F ... 5 5F)
 * - 2D UI(HanshinUI)를 생성하고 층 씬(FloorRoute)들이 공유
 *
 * QR 예시:  https://<배포주소>/?qr=1   → 1층 유품전시실
 * 진행 초기화(테스트용): ?reset=1
 */
@registerType
export class HanshinGame extends Behaviour {

    static instance: HanshinGame | null = null;

    // @type Needle.Engine.Components.SceneSwitcher
    @serializable(SceneSwitcher) switcher: SceneSwitcher | null = null;

    // @nonSerialized
    ui!: HanshinUI;
    private loading = false;

    /** 지금 사용자가 봐야 할 대상 (FloorRoute가 지정). 화면 밖이면 가장자리에 화살표 표시 */
    // @nonSerialized
    focus: Object3D | null = null;
    private tmp = new Vector3();
    private wasInAR = false;
    /** AR 진입 후 바닥 안내를 보여 줄 시각 (5초) */
    private arGuideUntil = 0;
    static readonly ArGuideSeconds = 5;

    awake() {
        HanshinGame.instance = this;
        GameState.handleResetParam();
        this.ui = new HanshinUI(this.context.arOverlayElement ?? this.context.domElement);
    }

    onDestroy() {
        window.removeEventListener("resize", this.onResize);
        this.ui?.dispose();
        if (HanshinGame.instance === this) HanshinGame.instance = null;
    }

    start() {
        if (!this.switcher) this.switcher = this.gameObject.getComponent(SceneSwitcher);
        // QR 주소 ?qr=1..5 (진짜) / 2a·2b… (가짜). 없으면 1단계(입구)
        this.goTo(GameState.readQrParam() ?? "1");
        this.fitCamera();
        window.addEventListener("resize", this.onResize);
        this.setupAR();
    }

    // ---------------- AR ----------------
    private async setupAR() {
        const xr = this.findWebXR();
        let ok = false;
        try { ok = await NeedleXRSession.isARSupported(); } catch { ok = false; }
        if (!ok || !xr) return; // iOS 등 AR 미지원: 3D 화면으로만 진행
        this.ui.setARButton(true, async () => {
            if (!(await this.ui.arIntro())) return;
            xr.enterAR();
        });
    }

    private findWebXR(): WebXR | null {
        let found: WebXR | null = null;
        this.context.scene.traverse(o => { if (!found) found = (o as any).getComponent?.(WebXR) ?? null; });
        return found;
    }

    update() {
        const inAR = this.context.isInAR;
        if (inAR !== this.wasInAR) {
            this.wasInAR = inAR;
            this.ui.setARButton(!inAR && !!this.findWebXR());
            if (inAR) {
                // AR 시작: 바닥 안내를 5초만 보여 주고, 그동안 대사는 멈춤 → 5초 뒤 마스코트가 말하기 시작
                this.arGuideUntil = performance.now() + HanshinGame.ArGuideSeconds * 1000;
                this.ui.holdDialogue(HanshinGame.ArGuideSeconds * 1000);
            }
        }
        // 배치 안내: AR 진입 후 5초 동안만 (배치를 먼저 끝내면 바로 사라짐)
        if (inAR && !WebARSessionRoot.hasPlaced && performance.now() < this.arGuideUntil)
            this.ui.guide(`<span class="ico">📱</span>바닥을 천천히 비춰 주세요<br>링이 보이면 화면을 <b>톡</b>!<br><small>잠시 후 마스코트가 말을 시작해요</small>`);
        else this.ui.guide(null);
        this.updateArrow(inAR && !WebARSessionRoot.hasPlaced);
    }

    /** 대상이 화면 밖에 있으면 화면 가장자리에 방향 화살표 */
    private updateArrow(hide: boolean) {
        const cam = this.context.mainCamera;
        const f = this.focus;
        if (hide || !cam || !f || this.loading) { this.ui.arrow(null); return; }
        const p = f.getWorldPosition(this.tmp);
        p.y += 0.15;
        p.project(cam);
        // 카메라 뒤쪽이면 좌표가 뒤집힘
        let x = p.x, y = p.y;
        const behind = p.z > 1;
        if (behind) { x = -x; y = -y; }
        const margin = 0.82;
        if (!behind && Math.abs(x) < margin && Math.abs(y) < margin) { this.ui.arrow(null); return; }
        const k = margin / Math.max(Math.abs(x), Math.abs(y), 1e-4);
        if (behind && Math.max(Math.abs(x), Math.abs(y)) < 1e-3) { x = 1; y = 0; }
        const ex = Math.max(-margin, Math.min(margin, x * (behind ? k : Math.min(1, k))));
        const ey = Math.max(-margin, Math.min(margin, y * (behind ? k : Math.min(1, k))));
        const w = this.context.domWidth, h = this.context.domHeight;
        const sx = (ex + 1) / 2 * w, sy = (1 - ey) / 2 * h;
        this.ui.arrow(sx, Math.max(110, Math.min(h * 0.62, sy)), Math.atan2(-y, x));
    }

    private onResize = () => this.fitCamera();

    /** 세로 화면(휴대폰)에서도 무대 전체가 보이도록 카메라 거리를 화면 비율에 맞춤 (AR 중엔 무시) */
    private fitCamera() {
        if (this.context.isInXR) return;
        const cam = this.context.mainCamera;
        const orbit = cam?.getComponent(OrbitControls);
        if (!cam || !orbit?.controls) return;
        const aspect = this.context.domWidth / Math.max(1, this.context.domHeight);
        const dist = 2.7 * Math.min(1.6, Math.max(1, 0.8 / aspect));
        const target = orbit.controls.target;
        const dir = new Vector3().subVectors(cam.worldPosition, target).normalize();
        orbit.maxZoom = Math.max(orbit.maxZoom, dist + 2);
        orbit.controls.maxDistance = orbit.maxZoom;
        orbit.setCameraTargetPosition(dir.multiplyScalar(dist).add(target), true);
    }

    /** 가짜 QR 씬 번호 (SceneSwitcher.scenes 마지막) */
    static readonly FakeSceneIndex = 5;

    /** 지금 열린 QR (FloorRoute가 읽음) */
    // @nonSerialized
    currentQr = "1";

    async goTo(qr: string) {
        const { floor, fake } = GameState.resolveQr(qr);
        if ((!floor && !fake) || !this.switcher || this.loading) {
            if (!floor && !fake) this.ui.toast("알 수 없는 QR이에요. 다시 찍어 주세요!", 2500);
            return;
        }
        this.loading = true;
        this.focus = null;
        this.currentQr = floor ? floor.qr : fake!.id;
        this.ui.clearBottom();
        this.ui.hint(null);
        this.ui.hidePause();
        const title = floor ? floor.floor : "??? QR";
        const label = floor ? floor.label : "무언가 숨어 있다…";
        this.ui.setFloor(title, "불러오는 중…");
        this.ui.loading(`${title} · ${label}<br>불러오는 중…`);
        try {
            const index = floor ? floor.sceneIndex : HanshinGame.FakeSceneIndex;
            const ok = await this.switcher.select(index);
            if (!ok) console.warn("[HanshinGame] scene load failed", qr);
            GameState.writeQrParam(this.currentQr);
        }
        finally { this.loading = false; this.ui.loading(null); this.fitCamera(); }
    }

    /** AR 중이면 세션 종료 (메인 힌트 후 '일시정지' 화면용) */
    exitXR() {
        try { NeedleXRSession.active?.end(); } catch (e) { console.warn(e); }
    }
}
