# -*- coding: utf-8 -*-
"""소논문 초안 (소논문 작성법: 개발 연구 체제)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from docbuild import Doc
from docx.enum.text import WD_ALIGN_PARAGRAPH

import os as _os
F = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "figures")
APP, AS, DG, VD = F + r"\app\\", F + r"\assets\\", F + r"\diag\\", F + r"\video\\"
OUT = sys.argv[1]
D = Doc(simple_caption=True)
H1, H2, H3, P, B, T, FIG, FILL, NOTE = D.H1, D.H2, D.H3, D.P, D.B, D.table, D.figure, D.FILL, D.NOTE

TITLE1 = "상황학습과 스캐폴딩 기반 WebXR 교육용 게임 개발"
TITLE2 = "— 생성형 AI를 활용한 대학 건물 역사 탐험 콘텐츠 —"

# ---------------- 표지 ----------------
D.blank(4)
P(TITLE1, align="center", indent=False, size=18, bold=True)
P(TITLE2, align="center", indent=False, size=14)
D.blank(7)
P("2026학년도 2학기 PD학기제(장기)", align="center", indent=False, size=13)
P("지도교수  임익수", align="center", indent=False, size=13)
D.blank(1)
P("한신대학교", align="center", indent=False, size=13)
P("XR콘텐츠  정지원", align="center", indent=False, size=13)
P("소프트웨어융합학부  박주호", align="center", indent=False, size=13)
D.blank(2)
P("2026. 12.", align="center", indent=False, size=13)

# ---------------- 목차·표차례·그림차례 ----------------
D.new_section(restart_at=1, fmt="lowerRoman")
D.toc("목    차", r'TOC \o "1-3" \h \z \u')
D.page_break()
D.toc("표 차 례", r'TOC \h \z \t "표제목,1"')
D.page_break()
D.toc("그 림 차 례", r'TOC \h \z \t "그림제목,1"')
D.page_break()

# ---------------- 논문 요약 ----------------
p = D.d.add_paragraph("논 문 요 약", style="Heading 1"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
P(TITLE1, align="center", indent=False, bold=True)
P("본 연구의 목적은 상황학습과 스캐폴딩 원리를 적용하여, 학습자가 대학 건물의 역사를 그 현장에서 추리하며 학습하는 WebXR 교육용 게임을 설계·개발하는 것이다. 게임 기반 학습(Game-Based Learning, GBL)을 상위 틀로 두고, 한신대학교 18관(장준하통일관)을 학습 공간으로 삼아 신입생의 캠퍼스 진입장벽을 낮추는 콘텐츠를 개발하였다.")
P("개발은 분석–설계–개발–실행–평가(ADDIE)의 절차로 진행하였다. 설계 단계에서는 학습 목표 3개를 정하고, 다음 장소를 교수님과 수업명으로 암시하는 메인 힌트와, 강의실 번호(서브 힌트 A)·위치 사진(서브 힌트 B)으로 점점 강해지는 서브 힌트를 결합한 '메인·서브 힌트 트리'를 레벨 구조로 설계하였다. 서브 힌트는 가짜 QR 속에 두어 실패를 도전의 계기로 바꾸었다. 개발 단계에서는 생성형 AI(Tripo AI)로 학교 마스코트 3종과 역사 유품 2종을 2D에서 3D로 변환하고, 자동 리깅과 직접 제작한 리타겟팅 도구로 21개의 동작을 세 캐릭터에 공통 적용하였다. 구현은 Unity 6와 Needle Engine으로 하였으며, 앱 설치 없이 QR과 웹 브라우저만으로 동작하고 데이터베이스 없이 브라우저 저장소로 진행 상태를 유지하였다.")
P("실기기 형성평가에서는 휴대폰 체험 녹화를 사용자 관점에서 분석하여 사용자가 막히는 문제 4건과 개선이 필요한 문제 10건을 도출·개선하였고, Gagné의 수업사태를 점검 도구로 사용하여 학습 목표 제시, 사전 지식 확인, 수행 평가, 전이 단계를 보강하였다. 본 연구는 '약한 힌트에서 강한 힌트로'의 선택형 비계가 탐색 동기와 학습 지원을 동시에 충족하는 설계 원리로 기능할 수 있음을 제안하며, 생성형 AI와 WebXR을 교수설계 원리로 묶으면 소규모 팀도 현장 기반 교육용 게임을 구현할 수 있음을 보였다.")
P("주요어: WebXR, 게임 기반 학습, 상황학습, 스캐폴딩, 생성형 AI, 역사교육", indent=False, bold=True)

# ---------------- 본문 ----------------
D.new_section(restart_at=1, fmt="decimal")
H1("Ⅰ. 서론", new_page=False)
H2("1. 연구의 필요성")
P("대학 공간의 역사와 의미를 전하는 방식은 대부분 안내문, 현판, 홈페이지처럼 텍스트와 이미지 중심의 일방향 전달에 머문다. 이러한 방식은 정보를 정확히 담을 수는 있지만 학습자가 그 공간을 직접 찾아가 관찰할 동기를 주지 못한다. 특히 입학 직후의 신입생은 건물의 구조, 강의실 번호 체계, 건물에 담긴 이야기를 한꺼번에 익혀야 하므로, 정보의 양보다 '탐색할 이유'가 먼저 필요하다.")
P("WebXR은 별도 앱 설치 없이 웹 브라우저에서 AR·3D 콘텐츠를 실행할 수 있어, 현장 QR과 결합하면 학습 공간 그 자체를 학습 환경으로 만들 수 있다. 그러나 기술을 적용하는 것만으로는 참여가 지속되지 않는다. 본 연구의 기획 초기에 박물관·미술관용 역사 WebXR 체험을 구상했을 때, '사람들이 이것을 재미있게 즐길까'라는 지도교수의 질문은 기술보다 학습 동기의 설계가 먼저라는 점을 확인시켜 주었다. 이에 학습 활동 자체가 게임의 핵심 행동이 되도록 설계하는 GBL의 관점과, 현장에서 단계적으로 도움을 주는 교수설계 원리가 필요하였다.")
P("또한 3D 콘텐츠 제작은 소규모 팀에게 큰 부담이다. 최근의 생성형 AI는 2D 이미지로부터 3D 모델을 생성할 수 있어 이 부담을 줄일 가능성이 있지만, 생성 결과의 품질과 교육용 콘텐츠로서의 적합성은 사람이 검증해야 한다. 따라서 생성형 AI를 활용한 에셋 제작 과정과 그 한계를 함께 기록하는 개발 연구가 필요하다.")
H2("2. 연구의 목적")
P("본 연구의 목적은 상황학습과 스캐폴딩 원리를 적용하여, 학습자가 대학 건물의 역사를 현장에서 추리하며 학습하는 WebXR 교육용 게임을 설계·개발하고, 그 과정에서 도출된 설계 원리를 제시하는 것이다.")
H2("3. 연구 내용")
P("본 연구는 개발 연구로서 연구 문제 대신 다음의 연구 내용을 다룬다.")
B("첫째, 학습 목표와 교수설계 원리에 근거한 레벨 구조(메인·서브 힌트 트리)를 설계한다.")
B("둘째, 생성형 AI를 활용한 2D→3D 에셋 제작, 리깅, 동작 리타겟팅 절차를 개발한다.")
B("셋째, QR 진입부터 엔딩까지의 WebXR 체험 흐름을 구현한다.")
B("넷째, 실기기 형성평가를 통해 문제를 도출·개선하고, 학습 효과 측정 방안을 설계한다.")
H2("4. 용어의 정의")
P("본 연구에서 사용하는 주요 용어는 <표 1>과 같다.")
T([["용어", "본 연구에서의 의미"],
   ["WebXR", "웹 브라우저에서 AR·VR 콘텐츠를 실행하는 표준 기술. 본 연구에서는 앱 설치 없이 QR로 접속하는 AR·3D 체험을 말한다."],
   ["게임 기반 학습(GBL)", "게임의 규칙·목표·피드백 자체가 학습 활동이 되도록 설계한 학습"],
   ["스캐폴딩", "학습자가 혼자 해결하기 어려운 과제를 단계적인 도움으로 해결하게 하는 교수전략"],
   ["메인 힌트", "다음 장소를 교수님과 수업명으로만 암시하는 약한 힌트"],
   ["서브 힌트", "가짜 QR에서 얻는 강한 힌트. A는 강의실 번호, B는 진짜 QR의 위치 사진"],
   ["리깅", "3D 모델에 뼈대를 심고 각 뼈가 움직일 부위를 정하는 작업"],
   ["리타겟팅", "한 캐릭터용 동작을 뼈 구조가 다른 캐릭터에 옮겨 적용하는 작업"]],
  [3.6, 12.4], title="용어의 정의", first_col_shade=True)
H2("5. 연구의 제한점")
P("본 연구는 한 대학의 한 건물(18관)을 대상으로 한 개발 연구이므로, 결과를 다른 공간에 일반화하는 데에는 신중해야 한다. 또한 데이터베이스 없이 기기별 브라우저 저장소에 학습 기록을 남기므로 학습자 단위의 장기 추적에는 제한이 있으며, 학습 효과는 소규모 파일럿을 통해 개선 방향을 찾는 수준에서 확인한다.")

H1("Ⅱ. 이론적 배경")
H2("1. 게임 기반 학습과 교육용 게임 설계")
P("GBL은 게임을 학습에 덧붙이는 것이 아니라, 게임의 규칙과 목표, 피드백이 곧 학습 활동이 되도록 설계하는 접근이다(Prensky, 2001). Plass, Homer와 Kinzer(2015)는 교육용 게임이 인지·동기·정서·사회문화적 측면을 함께 고려해 설계되어야 한다고 보았다. 본 연구에서는 숨은 QR 찾기, 단서 추리, 카드 수집이라는 게임의 핵심 행동이 18관을 관찰하고 이해하는 학습 행동과 일치하도록 설계하였다.")
H2("2. 상황학습과 스캐폴딩")
P("Brown, Collins와 Duguid(1989)는 지식이 그것이 쓰이는 활동과 맥락 속에서 의미를 얻는다는 상황인지 관점을 제시하였다. 건물의 역사는 그 건물 안에서 배울 때 장소와 이야기가 함께 기억된다. 본 연구에서 QR은 학습의 입장 수단일 뿐이며, 학습은 학습자가 실제 강의실과 유품 앞에서 관찰하고 해석하는 과정에서 일어나도록 하였다.")
P("Wood, Bruner와 Ross(1976)의 스캐폴딩은 학습자가 혼자 해결하기 어려운 과제를 점진적인 도움으로 해결하게 하고, 학습자가 성장하면 도움을 거두는 전략이다. 본 연구에서는 이 원리를 '약한 힌트 → 강한 힌트'의 선택형 힌트 구조로 레벨 설계에 직접 반영하였다.")
H2("3. 멀티미디어 학습과 동기 설계")
P("휴대폰 한 화면에 AR 장면, 대사, 선택지가 겹치는 환경에서는 인지 부하 관리가 중요하다. Mayer(2009)의 멀티미디어 학습 원리에 따라 한 화면에는 한 가지 행동만 요구하고, 설명을 대상 가까이에 두며, 대사를 짧게 나누었다. 동기는 Keller(1987)의 ARCS(주의·관련성·자신감·만족감)와 자기결정성이론(Ryan & Deci, 2000)의 자율성·유능감·관계성을 기준으로 설계하였다. 체험 이후의 성찰은 경험학습 순환(Kolb, 1984)을 따랐다.")
H2("4. 선행 연구 고찰")
P("선행 연구는 현장 기반 AR 학습, 캠퍼스 AR 안내, 교육용 게임의 비계 설계의 세 갈래로 검토하였다.")
P("첫째, 현장 기반 AR 학습이다. Chang 외(2014)는 미술관에서 135명의 대학생을 AR 안내, 오디오 안내, 안내 없음 집단으로 나누어 비교한 결과, AR 안내가 학습 효과와 몰입(flow)을 높이고 작품을 관찰하는 시간을 늘렸다고 보고하였다. 다만 작품 인식 오류와 관람객 사이의 상호작용 감소가 한계로 나타났다. Dunleavy, Dede와 Mitchell(2009)은 중·고등학교의 참여형 AR 시뮬레이션 사례를 분석하여 학습자의 높은 몰입을 확인하는 한편, 기술·운영·인지 측면의 고유한 어려움이 함께 나타난다고 지적하였다. 이 두 연구는 실제 장소 위에 정보를 겹치는 AR이 관찰과 몰입을 돕지만, 기술적 문제와 인지 부하를 설계 단계에서 다루어야 함을 보여 준다.")
P("둘째, 캠퍼스 AR 안내이다. Chou와 ChanLin(2012)은 신입생이 캠퍼스 환경에 익숙해지도록 돕는 스마트폰 AR 캠퍼스 투어 시스템을 개발하고 신입생 포커스 그룹으로 검토하여, 실제 환경에 숨은 정보를 제공하는 AR이 길을 잃은 신입생에게 즉각적인 도움이 되는 개인 학습 도구가 될 수 있다고 보았다. 이는 본 연구와 대상(신입생)과 목적(캠퍼스 진입장벽 완화)이 가장 가까운 사례이다.")
P("셋째, 교육용 게임과 비계 설계이다. Hwang 외(2016)는 실제 관찰 활동과 결합한 AR 교육용 게임이 학습자의 성취와 태도에 미치는 효과를 검증하여, 현장 관찰을 게임 활동으로 구조화하는 접근의 가능성을 보였다. Kao, Chiang과 Sun(2017)은 물리 학습 게임에서 시범형 비계와 핵심 특징 표시형 비계를 비교하여, 비계의 종류에 따라 개념 학습과 창의성에 미치는 효과가 달랐으며 비계의 내용과 제시 시점을 게임의 특성과 학습 목표에 맞추어야 한다고 제안하였다.")
P("이상의 연구와 비교할 때 본 연구는 다음 점에서 차이가 있다. 첫째, 전용 앱 대신 앱 설치 없이 QR과 웹 브라우저로 동작하는 WebXR을 사용하였다. 둘째, 박물관의 전시물이 아니라 학습자가 매일 이용하는 대학 건물 자체의 역사를 학습 내용으로 삼았다. 셋째, 학교 마스코트와 유품을 생성형 AI로 3D화하여 소규모 팀의 제작 부담을 줄였다. 넷째, Kao 외(2017)가 강조한 비계의 강도와 시점을 학습자가 직접 선택하도록, 가짜 QR에 숨긴 메인·서브 힌트 트리로 레벨 구조에 구현하였다.")

H1("Ⅲ. 연구 방법")
H2("1. 연구 절차")
P("본 연구는 교수설계의 표준 절차인 ADDIE 모형(Branch, 2009)에 따라 분석, 설계, 개발, 실행, 평가의 순서로 진행하였으며, 평가 결과를 다시 설계와 개발에 반영하는 순환 구조를 따랐다(<그림 1>). 기획 단계에서는 지도교수 피드백을 여섯 차례 반영하여 범위를 '박물관 → 학교 → 18관'으로 좁히고, 재미 요소를 '마스코트 찾기·카드 수집 → QR 힌트 트리'로 구체화하였다.")
FIG(DG + "diag_procedure.png", 16, "연구 절차(ADDIE)")
H2("2. 개발 도구")
P("개발에 사용한 도구는 <표 2>와 같다. 생성형 AI의 결과물은 모두 사람이 원문 자료, 실물 사진, 실기기 실행으로 검증하였다.")
T([["구분", "도구", "용도"],
   ["3D 생성", "Tripo AI(Tripo3D)", "2D 일러스트·사진 → 3D 메시·텍스처"],
   ["리깅·동작", "Blender, Mixamo", "AI 보조 리깅 스크립트, 동작 라이브러리"],
   ["엔진", "Unity 6, Needle Engine", "장면 구성, 웹(WebXR) 내보내기"],
   ["로직", "TypeScript", "게임 흐름, 힌트 트리, 퀴즈·수집, UI"],
   ["배포", "GitHub Pages", "https 정적 호스팅"],
   ["보조", "Claude(생성형 AI)", "시나리오 초안, 코드, 자료 조사, 영상 분석(사람이 검증)"]],
  [2.6, 4.6, 8.8], title="개발 도구", first_col_shade=True)
H2("3. 평가 도구")
P("형성평가는 실기기 체험 녹화를 1~2초 간격으로 나누어 처음 쓰는 사용자의 관점에서 분석하는 방식으로 실시하였다. 총괄평가는 앱에 내장한 사전·사후 문항(4문항: 기억 1, 이해 2, 분석 1; Anderson & Krathwohl, 2001), IMMS 축약 8문항(Keller, 2010), SUS 10문항(Brooke, 1996), 서술형 문항으로 구성하였다. 사전·사후 점수는 대응표본 t검정 또는 Wilcoxon 부호순위검정으로, 설문은 기술통계로 분석한다.")
P("설문 첫 화면에는 참여 안내와 동의 문항을 둔다. 수집하는 내용(앱 결과 요약, 설문 응답)과 목적, 이름·학번 등 개인을 알아볼 수 있는 정보를 받지 않는다는 점, 통계로만 사용하고 평가가 끝난 뒤 삭제한다는 점, 참여와 중단이 자유롭다는 점을 알리고, 동의한 경우에만 설문이 진행되도록 하였다.")

H1("Ⅳ. 연구 내용")
H2("1. 설계: 학습 목표와 메인·서브 힌트 트리")
H3("1.1 학습 목표")
P("학습 목표는 ① 유품(『사상계』·두루마기)을 보고 장준하 선생이 추구한 가치를 설명할 수 있다, ② 60주년기념관이 장준하통일관을 거쳐 지금의 18관으로 바뀌어 온 과정을 말할 수 있다, ③ 모은 단서를 연결해 장준하 정신이 오늘의 나와 어떻게 이어지는지 자신의 말로 표현할 수 있다의 세 가지이다. 각 목표는 단계별 추리 문제, 사전·사후 문항, 성찰 질문과 1:1로 대응된다.")
H3("1.2 메인·서브 힌트 트리")
P("레벨은 다섯 단계의 메인 경로와 서브 힌트 가지로 구성된다(<그림 2>). 각 단계를 마치면 마스코트가 다음 장소의 메인 힌트(교수님과 수업명)를 주고, 학습자는 이를 단서로 다음 진짜 QR을 찾는다. 메인 힌트만으로 찾기 어려우면 근처의 가짜 QR에서 서브 힌트 A(강의실 번호와 읽는 법) 또는 B(진짜 QR 위치 사진)를 얻는다. 도움의 강도는 메인 → A → B로 커지며, 학습자가 필요한 만큼만 선택한다.")
FIG(DG + "diag_hinttree.png", 16, "메인·서브 힌트 트리")
P("가짜 QR은 단순한 '꽝'이 아니다. 학습자를 놀리는 마스코트, 함정 배지, 10초 미니게임, 18관 TMI 카드를 거쳐 서브 힌트를 공개하도록 하여, 실패가 도전과 수집의 계기가 되도록 설계하였다. 또한 순서 잠금 없이 '숨은 QR'의 물리적 배치만으로 진행 순서를 유도하고, QR마다 짐작할 수 없는 코드값을 부여하여 주소 조작으로 단계를 건너뛰지 못하게 하였다. 단계별 설계는 <표 3>과 같다.")
T([["단계", "장소", "관찰 대상", "단서", "힌트 구조"],
   ["1", "18관 입구", "『사상계』, 두루마기", "민주주의", "메인 힌트만(규칙 익히기)"],
   ["2", "18207", "옛 간판, 새 간판", "기억", "메인 + 서브 A·B"],
   ["3", "18314", "멀티 라운지, GPU 서버", "좋은 길", "메인 + 서브 A·B"],
   ["4", "18414", "교수님 포토카드", "사람", "메인 힌트만(조커)"],
   ["5", "18308", "모은 카드·유품 전체", "18관의 의미", "메인 + 서브 A·B, 최종 추리"]],
  [1.2, 2.4, 4.4, 2.4, 5.6], title="단계별 설계", center_cols=(0, 1, 3))
H3("1.3 교수설계 원리의 대응")
P("각 교수설계 원리가 구체적으로 어떤 설계 요소로 구현되었는지는 <표 4>와 같다.")
T([["원리", "설계 요소"],
   ["GBL", "숨은 QR 탐험·추리·수집 = 18관 관찰·이해"],
   ["상황학습", "실제 강의실·유품 앞에서 학습, QR은 입장 수단"],
   ["스캐폴딩", "메인 → 서브 A → 서브 B, 오답 시 관찰 범위를 좁히는 힌트"],
   ["멀티미디어 학습", "한 화면 한 행동, 설명의 인접 배치, 짧은 대사·자동 넘김"],
   ["자기결정성", "힌트 선택(자율성), 재도전(유능감), 마스코트 안내자(관계성)"],
   ["경험학습", "체험 → 성찰 질문 → 단서를 연결한 최종 추리"]],
  [3.6, 12.4], title="교수설계 원리와 설계 요소의 대응", first_col_shade=True)

H2("2. 개발: 2D→3D 변환, 리깅, 동작 시스템")
H3("2.1 생성형 AI를 활용한 2D→3D 변환")
P("마스코트 일러스트와 실물 사진을 정면·측면·후면의 다각도 이미지와 T자 자세 이미지로 정리한 뒤 Tripo AI로 3D화하였다(<그림 3>). 생성 결과는 형태·비율·텍스처·파일 용량·휴대폰 화면에서의 가독성을 기준으로 선별하였으며, 시안과 맞지 않아 채택하지 않은 결과도 30건 남았다. 최종적으로 마스코트 3종(한고미·한꾸·쿠오)과 유품 2종(두루마기·『사상계』)을 제작하였다.")
FIG([AS + "tripo_p1_1.png", AS + "tripo_p2_1.png", AS + "kuo_rest.png"], 4.9, "2D→3D 변환 과정(쿠오)", sub=["2D 일러스트", "다각도 이미지", "3D 결과"])
H3("2.2 리깅과 리타겟팅")
P("뼈대가 없는 생성 모델은 생성형 AI의 도움을 받은 Blender 스크립트로 리깅하였다(한고미 23개, 한꾸 24개, 쿠오 25개 뼈, 한고미 v2는 20개). 조각난 메시 때문에 관절이 찢어지는 문제는 정점 용접과 가중치 재계산으로, 한꾸의 무늬가 시안의 의미(앞면 HS 물결, 뒷면 호랑이 물결)와 다른 문제는 시안 투영과 다섯 번의 반복(v0~v4)으로 해결하였다. Mixamo는 커스텀 뼈대를 올리면 매핑 오류가 나서, 뼈 없는 버전과 쿠오 모델로 동작을 받았다. 세 캐릭터는 뼈 이름과 기본 자세(T자·A자)가 서로 달라 한 캐릭터용 동작을 그대로 옮기면 팔이 꺾였으므로, 뼈 이름을 정규화하고 뼈의 방향을 맞추는 리타겟팅 도구를 제작하여 Mixamo 동작 21개(춤 3, 재미 10, 이동 3, 이벤트 2, 기본 3)를 세 캐릭터에 공통 적용하였다.")
H3("2.3 이벤트 기반 동작 전환")
P("마스코트는 평소 무대를 돌아다니며 무작위 재미 동작을 하다가, 학습 이벤트에 따라 동작을 전환한다. 학습자가 유품을 누르면 그쪽을 가리키며 설명하고, 문제가 출제되면 고민하는 동작을, 정답이면 환호를 한다. 마스코트끼리 또는 소품을 뚫고 지나가는 문제는 충돌체와 회피 규칙으로 해결하였다. 이는 마스코트를 장식이 아닌 '주의를 학습 대상으로 이끄는 안내자'로 기능하게 하기 위한 설계이다.")

H2("3. 구현: WebXR 체험 흐름")
P("체험은 Unity 6에서 구성한 7개 장면(Main, 스테이지 5개, 가짜 QR 공용)을 Needle Engine으로 웹에 내보내고, TypeScript로 게임 흐름을 구현하였다. 학습자가 첫 QR을 찍으면 학습 목표와 사전 퀴즈가 제시되고, 이후 각 단계에서 관찰 → 추리 → 단서 획득 → 다음 메인 힌트의 순환을 거쳐, 5단계에서 최종 추리, 사후 퀴즈, 성찰, 탐험가 카드로 마무리된다(<그림 4>, <그림 5>). Android Chrome에서는 AR로, AR을 지원하지 않는 기기에서는 3D 화면으로 같은 학습 흐름을 제공하며, 진행 상태는 데이터베이스 없이 브라우저 저장소에 저장된다.")
FIG([APP + "01_objectives.png", APP + "05_relic_dialog_source.png", APP + "09_main_hint_pause.png", ], 4.6,
    "체험 화면(1): 목표 제시, 관찰, 메인 힌트", sub=["학습 목표", "유품 관찰·출처", "메인 힌트"])
FIG([APP + "12_trap_badge.png", APP + "20_final_question.png", APP + "22_result.png"], 4.6,
    "체험 화면(2): 가짜 QR, 최종 추리, 사전·사후 비교", sub=["함정 배지", "최종 추리", "사전·사후 결과"])

H1("Ⅴ. 결과 및 논의")
H2("1. 구현 결과")
P("개발 결과는 <표 5>와 같다. 중간 계획(대표 미션 1~2개, 카드 2~3종)에 비해 레벨 구조와 수집 요소가 확장되었고, 계획에 없던 리깅·동작 시스템이 추가되었다. 엔딩 장면의 용량은 압축 빌드로 약 24.0MB에서 4.6MB로 줄여 휴대폰 데이터 환경에서의 접속성을 높였다.")
T([["항목", "결과"],
   ["레벨", "스테이지 5개, QR 11장(진짜 5·가짜 6), 장면 7개"],
   ["캐릭터·에셋", "마스코트 3종, 유품 2종(생성형 AI), 미채택 결과 30건 선별, 한꾸 반복 v0~v4"],
   ["동작", "Mixamo 동작 21개, 리타겟팅 도구, 이벤트 기반 전환, 충돌 회피"],
   ["학습 요소", "학습 목표 3개, 사전·사후 4문항, 단계별 추리, 성찰, 출처 확인"],
   ["수집 요소", "단서 카드 4, 교수님 포토카드 4, 함정 배지 6, 탐험가 카드"],
   ["배포", "GitHub Pages(https), 엔딩 장면 약 24.0MB → 4.6MB"]],
  [3.6, 12.4], title="구현 결과", first_col_shade=True)
H2("2. 실기기 형성평가와 개선")
P("첫 프로토타입을 휴대폰으로 체험한 2분 14초 녹화를 분석한 결과, 기능 오류로 멈춘 곳은 없었으나 문제는 'AR에서 무엇을 해야 하는지, 어디를 봐야 하는지 모르는 순간'에 집중되어 있었다. 사용자가 막히는 문제 4건(AR 크기와 화면 밖 배치, AR 시작 안내 부재, 다음 행동 불분명, 장면 전환 중 빈 화면)과 개선 권장 문제 10건(글자 크기, 과도한 터치 넘기기, 바닥 판 가림 등)을 도출하여 모두 개선하였다(<표 6>).")
T([["문제 유형", "건수", "대표 개선"],
   ["AR 공간 인지", "3", "실물 절반 크기, 화면 밖 대상 화살표, 바닥 판 반투명"],
   ["안내·흐름", "4", "권한 요청 전 안내, 배치 안내 5초, 다음 목표 안내, 로딩 표시"],
   ["가독성·조작", "5", "글자 확대, 자동 넘김과 진행 막대, UI 겹침 해소"],
   ["콘텐츠 표현", "2", "소품 형태·이름표 개선, 대기 동작 적용"],
   ["합계", "14", "필수 4 · 권장 10"]],
  [3.6, 1.6, 10.8], title="실기기 형성평가 결과의 유형별 정리", center_cols=(1,), first_col_shade=True)
P("Gagné 외(2005)의 9가지 수업사태를 점검 도구로 적용한 결과, 초기 프로토타입은 주의 획득·자료 제시·피드백은 충분했으나 학습 목표 제시, 선수 학습 회상, 수행 평가, 파지·전이 단계가 비어 있었다. 이에 학습 목표 화면, 사전·사후 퀴즈(사후에는 선지 순서를 섞음), 결과 비교, 성찰 질문을 추가하였다.")
FILL("파일럿 테스트 결과(참여 인원, 사전·사후 평균과 검정 결과, IMMS 요소별 평균, SUS 점수, 서술형 의견) — 진행 후 <표>로 제시")
H2("3. 논의")
P("첫째, '약한 힌트에서 강한 힌트로'의 선택형 비계는 탐색 동기와 학습 지원을 동시에 충족하는 설계 원리로 기능할 수 있다. 메인 힌트는 이미 아는 학습자에게는 빠른 진행을, 모르는 학습자에게는 검색과 질문이라는 추가 탐색을 유도한다. 서브 힌트는 도움이 필요한 학습자만 선택하므로 스스로 해결하려는 학습자의 자율성을 해치지 않는다. 이는 스캐폴딩의 '필요한 만큼의 도움'을 게임의 레벨 구조로 옮긴 사례이다.")
P("둘째, 실패를 학습 경험으로 전환하는 장치가 동기 유지에 기여할 수 있다. 가짜 QR을 '꽝'으로만 두었다면 학습자는 시간 손실과 실패감을 느꼈을 것이다. 놀림, 배지, 미니게임, TMI 카드를 결합하자 가짜 QR은 서브 힌트를 얻는 통로이자 수집 대상이 되었다. 이 설계의 실제 효과는 파일럿 결과로 확인할 필요가 있다.")
P("셋째, 생성형 AI는 소규모 팀의 3D 제작 장벽을 낮추지만, 품질은 입력 자료와 사람의 검증에 달려 있었다. 한꾸의 다섯 번 반복은 생성 결과가 디자인의 의도(HS 물결)를 모르면 시안과 어긋난다는 점을 보여 주었고, 리깅과 리타겟팅처럼 생성 이후의 작업이 교육용 캐릭터의 완성도를 결정하였다. 콘텐츠 역시 생성형 AI의 초안을 원문 자료로 검증하고 출처를 학습자에게 공개하는 원칙이 필요하였다.")

H1("Ⅵ. 결론 및 제언")
H2("1. 결론")
P("본 연구는 GBL을 상위 틀로, 상황학습과 스캐폴딩을 핵심 원리로 하여 대학 건물의 역사를 현장에서 추리하는 WebXR 교육용 게임을 개발하였다. 메인·서브 힌트 트리는 학습자가 다음 장소로 이동할 이유와 필요한 만큼의 도움을 동시에 제공하였고, 생성형 AI와 리타겟팅을 결합한 에셋 파이프라인은 2인 팀이 세 캐릭터와 21개의 동작을 갖춘 콘텐츠를 구현할 수 있게 하였다. 실기기 형성평가는 'PC에서 되는 것'과 '현장에서 쓰이는 것'의 차이를 드러냈으며, 그 개선 과정이 결과물의 완성도를 높였다.")
H2("2. 제언")
B("사용자 정보 기반의 데이터베이스를 연동하여, 힌트 사용과 오답 위치를 분석하는 학습 분석으로 확장할 필요가 있다.")
B("단계별 난이도 곡선과 학습자 수준에 따른 분기형 레벨 설계로 고도화할 필요가 있다.")
B("파일럿 이후 더 큰 표본으로 학습 효과와 몰입감을 검증하고, 다른 건물과 기관(박물관·기념관)으로 확장 가능한 템플릿을 마련할 필요가 있다.")

# ---------------- 참고문헌 ----------------
H1("참고문헌", number=False)
for r in [
    "Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). A taxonomy for learning, teaching, and assessing: A revision of Bloom's taxonomy of educational objectives. New York: Longman.",
    "Branch, R. M. (2009). Instructional design: The ADDIE approach. New York: Springer.",
    "Brooke, J. (1996). SUS: A \"quick and dirty\" usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), Usability evaluation in industry (pp. 189–194). London: Taylor & Francis.",
    "Brown, J. S., Collins, A., & Duguid, P. (1989). Situated cognition and the culture of learning. Educational Researcher, 18(1), 32–42.",
    "Chang, K.-E., Chang, C.-T., Hou, H.-T., Sung, Y.-T., Chao, H.-L., & Lee, C.-M. (2014). Development and behavioral pattern analysis of a mobile guide system with augmented reality for painting appreciation instruction in an art museum. Computers & Education, 71, 185–197.",
    "Chou, T.-L., & ChanLin, L.-J. (2012). Augmented reality smartphone environment orientation application: A case study of the Fu-Jen University mobile campus touring system. Procedia - Social and Behavioral Sciences, 46, 410–416.",
    "Dunleavy, M., Dede, C., & Mitchell, R. (2009). Affordances and limitations of immersive participatory augmented reality simulations for teaching and learning. Journal of Science Education and Technology, 18(1), 7–22.",
    "Gagné, R. M., Wager, W. W., Golas, K. C., & Keller, J. M. (2005). Principles of instructional design (5th ed.). Belmont, CA: Wadsworth.",
    "Hwang, G.-J., Wu, P.-H., Chen, C.-C., & Tu, N.-T. (2016). Effects of an augmented reality-based educational game on students' learning achievements and attitudes in real-world observations. Interactive Learning Environments, 24(8), 1895–1906.",
    "Kao, G. Y.-M., Chiang, C.-H., & Sun, C.-T. (2017). Customizing scaffolds for game-based learning in physics: Impacts on knowledge acquisition and game design creativity. Computers & Education, 113, 294–312.",
    "Keller, J. M. (1987). Development and use of the ARCS model of instructional design. Journal of Instructional Development, 10(3), 2–10.",
    "Keller, J. M. (2010). Motivational design for learning and performance: The ARCS model approach. New York: Springer.",
    "Kolb, D. A. (1984). Experiential learning: Experience as the source of learning and development. Englewood Cliffs, NJ: Prentice-Hall.",
    "Mayer, R. E. (2009). Multimedia learning (2nd ed.). New York: Cambridge University Press.",
    "Plass, J. L., Homer, B. D., & Kinzer, C. K. (2015). Foundations of game-based learning. Educational Psychologist, 50(4), 258–283.",
    "Prensky, M. (2001). Digital game-based learning. New York: McGraw-Hill.",
    "Ryan, R. M., & Deci, E. L. (2000). Self-determination theory and the facilitation of intrinsic motivation, social development, and well-being. American Psychologist, 55(1), 68–78.",
    "Wood, D., Bruner, J. S., & Ross, G. (1976). The role of tutoring in problem solving. Journal of Child Psychology and Psychiatry, 17(2), 89–100.",
]:
    B(r, mark="-")

# ---------------- Abstract ----------------
H1("Abstract", number=False)
P("Development of a WebXR Educational Game Based on Situated Learning and Scaffolding: A Campus Building History Exploration Using Generative AI", align="center", indent=False, bold=True)
P("The purpose of this study was to design and develop a WebXR educational game in which learners explore a university building and infer its history on site, based on situated learning and scaffolding, with game-based learning (GBL) as the overarching framework. Building 18 (Jang Jun-ha Unification Hall) of Hanshin University was used as the learning space, with the goal of lowering the barrier that freshmen face in an unfamiliar campus.")
P("Following the ADDIE procedure, three learning objectives were defined and a level structure called the main–sub hint tree was designed: a weak main hint suggests the next location by a professor and course name, and optional sub hints become stronger, from a room number (sub hint A) to a photo of the QR location (sub hint B). Sub hints were hidden in decoy QR codes so that failure turns into a challenge. Using generative AI (Tripo AI), three school mascots and two historical artifacts were converted from 2D to 3D, and 21 motions were applied to all three characters through auto-rigging and a custom retargeting tool. The game was implemented with Unity 6 and Needle Engine, runs in a web browser via QR codes without app installation, and stores progress in browser storage without a database.")
P("A formative evaluation based on a smartphone play recording identified 4 critical and 10 recommended issues, all of which were resolved, and Gagné's events of instruction were used to add objective presentation, prior-knowledge checks, assessment, and transfer. This study suggests that optional scaffolding from weak to strong hints can serve as a design principle that supports both exploration motivation and learning, and shows that a small team can build a site-based educational game by combining generative AI and WebXR through instructional design principles.")
P("Keywords: WebXR, game-based learning, situated learning, scaffolding, generative AI, history education", indent=False, bold=True)

# ---------------- 부록 ----------------
H1("부록", number=False)
H2("부록 1. 사전·사후 문항")
T([["#", "수준", "문항", "정답"],
   ["1", "기억", "장준하 선생이 1953년 피란 수도 부산에서 펴낸 잡지는?", "『사상계』"],
   ["2", "이해", "장준하통일관(18관)의 원래 이름은?", "60주년기념관"],
   ["3", "이해", "18관 1층 라운지에 새겨질 'Buen Camino'의 뜻은?", "좋은 길"],
   ["4", "분석", "『사상계』와 오늘날 18관의 'Buen Camino'를 잇는 공통된 가치는?", "스스로 생각하고 더 나은 길을 찾도록 돕는 것"]],
  [0.8, 1.4, 8.8, 5.0], title="사전·사후 문항", center_cols=(0, 1))
H2("부록 2. 설문 문항(초안)")
T([["영역", "문항(5점 척도)"],
   ["주의(A)", "QR을 찾아다니는 과정이 흥미로웠다. / 마스코트와 AR이 주의를 끌었다."],
   ["관련성(R)", "18관 이야기가 나와 관련 있다고 느꼈다. / 장준하 선생에 대해 더 알고 싶어졌다."],
   ["자신감(C)", "힌트 덕분에 끝까지 해낼 수 있다고 느꼈다. / 문제 난이도가 적절했다."],
   ["만족감(S)", "탐험을 마쳐서 뿌듯했다. / 친구에게 추천하고 싶다."],
   ["사용성", "SUS 10문항(Brooke, 1996)"],
   ["서술형", "가장 기억에 남는 것 / 어려웠던 점 / 개선점"]],
  [3.0, 13.0], title="설문 문항(IMMS 축약·SUS·서술형)", first_col_shade=True)
H2("부록 3. 결과물")
B("WebXR 콘텐츠: https://ukalipsloth.github.io/hanshin-18gwan-xr/")
B("소스 코드(에셋 제외): https://github.com/UkalipSloth/hanshin-18gwan-webxr-code")
B("웹 시연 영상(3분 53초, v6.2): 18관의비밀_웹시연_v6.2_1201.mp4 (별첨), 현장 AR 시연 영상: [기입]")

D.save(OUT)
print("figs", len(D.figs), "tabs", len(D.tabs))
