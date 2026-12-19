"""Lecture content: 제6장 스왑 (교재 pp.113-129).

Each slide has HTML (with step attributes) and a list of steps.
Each step is a list of narration sentences: str, or (caption, speech) when the
spoken form must differ from the on-screen caption.

Step attributes understood by deck.js:
  data-from="k"   visible from step k on
  data-only="k m" visible only on listed steps
  data-hl="k m"   gets the 'hl' (highlight) class on listed steps
"""
from svgkit import svg, node, arrow, text, ring, hlbox, badge

SLIDES = []
CHAPTER = "제6장 스왑"


def slide(title, page, sect, body, steps, cls=""):
    SLIDES.append(dict(title=title, page=page, sect=sect, body=body, steps=steps, cls=cls))


# ---------------------------------------------------------------- 0. title
slide("", "", "", f"""
<div class="cover">
  <div class="cover-chap">CHAPTER 06</div>
  <div class="cover-title">스왑 <span>Swap</span></div>
  <div class="cover-sub">이자율 스왑 · 통화 스왑 · 가치평가</div>
  <ol class="toc">
    <li data-from="2" data-hl="2" class="mk">제1절&nbsp; 이자율 스왑의 메커니즘</li>
    <li data-from="3" data-hl="3" class="mk">제2절&nbsp; 이자율 스왑의 가치 계산</li>
    <li data-from="4" data-hl="4" class="mk">제3절&nbsp; 통화 스왑과 그 가치평가</li>
  </ol>
</div>""", [
    ["안녕하세요. 오늘은 제6장, 스왑에 대해 공부해 보겠습니다.",
     "스왑은 앞에서 배운 선도거래의 개념을 확장한 것이라서, 흐름만 잡으면 생각보다 어렵지 않습니다."],
    ["먼저 제1절에서는 이자율 스왑이 어떻게 작동하는지, 그리고 기업들이 왜 스왑을 쓰는지 살펴봅니다."],
    ["제2절에서는 이미 체결된 이자율 스왑의 가치를 계산하는 두 가지 방법을 배웁니다."],
    ["마지막 제3절에서는 통화 스왑의 구조와 가치평가를 다룹니다. 그럼 시작해 볼까요?"],
], cls="cover-slide")

# ---------------------------------------------------------------- 1. 스왑이란
tl = "".join(
    arrow(240 + i * 230, 250, 240 + i * 230, 120, "fix", data_from="2") +
    arrow(270 + i * 230, 120, 270 + i * 230, 250, "flt", data_from="2") +
    text(255 + i * 230, 320, f"t{i + 1}", 30, "#334155", data_from="2") +
    text(255 + i * 230, 365, f"선도 {i + 1}", 26, "#64748b", data_from="2")
    for i in range(4))
fig_def = svg(1100, 420,
              node(60, 20, 260, 80, "당사자 1") + node(780, 20, 260, 80, "당사자 2", kind="node alt") +
              '<line x1="150" y1="290" x2="1060" y2="290" stroke="#94a3b8" stroke-width="4"/>' + tl +
              hlbox(200, 95, 860, 290, data_only="2"))
slide("스왑(swap)이란?", "113", "개념", f"""
<div class="grid2 g-def">
  <div class="card big">
    <div class="kicker">정의</div>
    거래의 두 당사자가 약속한 바에 따라<br>
    <span class="mk" data-hl="1">일련의 <b>현금흐름(CF)</b>을 교환</span>하는 거래
    <div class="sep"></div>
    <div data-from="2"><span class="mk" data-hl="2">= 여러 시점을 인도일로 하는<br><b>선도거래들의 포트폴리오</b></span></div>
  </div>
  <div class="center">{fig_def}</div>
</div>
<div class="bullets" data-from="3">
  <div>• 1981년 처음 등장 → 거래 건수 급증</div>
  <div>• <span class="ci" data-hl="3">장외상품(OTC)</span> : 일대일 계약 → 당사자 필요에 따라 다양한 형태</div>
  <div data-from="4">• 가장 표준화된 형태 = <span class="mk" data-hl="4"><b>플레인 바닐라 스왑</b> (plain vanilla swap)</span></div>
</div>""", [
    ["스왑이란, 거래의 두 당사자가 약속한 바에 따라 일련의 현금흐름을 교환하는 거래입니다.",
     "핵심 단어는 바로 이 '현금흐름의 교환'입니다."],
    ["교환이 한 번이 아니라 여러 시점에 걸쳐 일어난다는 점에 주목해 보세요.",
     "각 교환을 하나의 선도거래로 본다면, 스왑은 여러 시점을 인도일로 하는 선도거래들의 포트폴리오라고 볼 수 있습니다.",
     "이 관점은 뒤에서 스왑의 가치를 계산할 때 다시 쓰이니 꼭 기억해 두세요."],
    ["스왑은 1981년 처음 등장한 이후 거래 건수가 급속도로 증가해 왔습니다.",
     ("거래자들 사이에 일대일로 이루어지는 장외상품(OTC)이기 때문에, 당사자들의 필요에 따라 다양한 형태가 가능합니다.",
      "거래자들 사이에 일대일로 이루어지는 장외상품이기 때문에, 당사자들의 필요에 따라 다양한 형태가 가능합니다.")],
    ["이 장에서는 그중 가장 표준화된 형태만 다루는데요, 이런 스왑을 평범하다는 뜻에서 플레인 바닐라 스왑이라고 부릅니다."],
])

# ---------------------------------------------------------------- 2. IRS 기본 구조
fig_irs = svg(1300, 470,
              node(80, 60, 260, 110, "A") + node(960, 60, 260, 110, "B", kind="node alt") +
              arrow(345, 85, 955, 85, "flt", "변동금리(SOFR) 이자", dy=-22, data_hl="1") +
              arrow(955, 145, 345, 145, "fix", "고정금리 이자", dy=50, data_hl="1") +
              f'<g data-from="2">'
              f'<rect x="420" y="300" width="460" height="110" rx="16" fill="#f1f5f9" stroke="#64748b" stroke-width="3" stroke-dasharray="10 8"/>'
              + text(650, 350, "명목원금 (notional principal)", 30, "#334155") +
              text(650, 392, "이자 계산용 · 실제 교환 X", 26, "#64748b") +
              '<line x1="890" y1="300" x2="960" y2="410" stroke="#dc2626" stroke-width="9" stroke-linecap="round"/>'
              '<line x1="960" y1="300" x2="890" y2="410" stroke="#dc2626" stroke-width="9" stroke-linecap="round"/></g>')
slide("이자율 스왑(interest rate swap)의 구조", "113", "제1절 이자율 스왑의 메커니즘", f"""
<div class="center">{fig_irs}</div>
<div class="grid2 tight">
  <div class="card" data-from="2"><span class="mk" data-hl="2"><b>명목원금</b> = 이자를 계산하기 위한 명목상의 원금</span><br>→ A와 B가 원금을 <b class="neg">교환할 필요 없음</b></div>
  <div class="card" data-from="3">적용되는 변동금리 =<br><span class="mk" data-hl="3">일반적으로 <b class="flt">SOFR</b></span> (5장의 대표 기준금리)</div>
</div>""", [
    ["가장 일반적인 이자율 스왑의 구조를 그림으로 보겠습니다.",
     "일정 기간 동안 A는 변동금리에 근거한 이자를 B에게 지급하고, 대신 B는 고정금리에 근거한 이자를 A에게 지급합니다.",
     "즉, 변동금리 이자와 고정금리 이자를 맞바꾸는 거래입니다."],
    ["여기서 이자를 계산하는 기준 금액을 명목원금이라고 합니다.",
     "명목원금은 이자 계산을 위한 명목상의 원금일 뿐이어서, 이자율 스왑에서는 A와 B가 원금을 실제로 교환할 필요가 없습니다.",
     "어차피 같은 금액을 주고받으면 서로 상쇄되기 때문이죠."],
    ["그리고 이자율 스왑에 적용되는 변동금리는, 일반적으로 5장에서 배운 대표적인 기준금리인 SOFR입니다."],
])

# ---------------------------------------------------------------- 3. 예제 조건
dates = ["2024.4.5", "2024.10.5", "2025.4.5", "2025.10.5", "2026.4.5"]
tlx = [80, 330, 580, 830, 1080]
tl_svg = svg(1200, 230,
             '<line x1="60" y1="90" x2="1140" y2="90" stroke="#334155" stroke-width="5"/>' +
             "".join(f'<circle cx="{x}" cy="90" r="{14 if i else 11}" fill="{"#94a3b8" if i == 0 else "#2563eb"}"/>'
                     + text(x, 150, d, 28, "#1f2937")
                     + (text(x, 50, ["체결", "①", "②", "③", "④"][i], 34, "#2563eb" if i else "#64748b", 800))
                     for i, (x, d) in enumerate(zip(tlx, dates))) +
             hlbox(270, 15, 900, 160, data_only="3") +
             text(640, 215, "6개월마다 이자 교환 · 총 4회", 30, "#dc2626", 800, data_only="3"),
             )
fig_ex = svg(900, 300,
             node(40, 100, 220, 100, "기업 A") + node(640, 100, 220, 100, "은행", kind="node bank") +
             arrow(635, 125, 265, 125, "fix", "5% (고정)", dy=-20, data_hl="2") +
             arrow(265, 175, 635, 175, "flt", "6개월 SOFR", dy=52, data_hl="2"))
slide("예제: 기업 A의 이자율 스왑", "113–114", "제1절 이자율 스왑의 메커니즘", f"""
<div class="grid2 g-ex">
  <div class="card">
    <div class="kicker">계약 조건</div>
    <table class="kv">
      <tr><td>체결일</td><td>2024년 4월 5일</td></tr>
      <tr><td>만기</td><td>2년</td></tr>
      <tr><td>명목원금</td><td>1억 달러</td></tr>
      <tr><td>A 수취</td><td class="fix">연 5% 고정금리</td></tr>
      <tr><td>A 지급</td><td class="flt">6개월 SOFR</td></tr>
    </table>
  </div>
  <div class="center" data-from="2">{fig_ex}</div>
</div>
<div class="center" data-from="3">{tl_svg}</div>""", [
    ["이제 구체적인 예를 가지고 살펴봅시다.",
     "기업 A는 2024년 4월 5일에 거래 은행과 2년 만기의 이자율 스왑을 체결했습니다.",
     "명목원금은 1억 달러이고, A는 6개월마다 연 5%의 고정금리를 받고 6개월 SOFR를 지급하는 조건입니다."],
    ["그림으로 그려 보면, 은행에서 A로 고정금리 5%가 들어오고, A에서 은행으로 SOFR가 나갑니다.",
     "화살표의 방향이 곧 돈이 흐르는 방향이라는 점을 항상 확인하는 습관을 들이세요."],
    ["6개월마다 교환하고 만기가 2년이니, 앞으로 모두 네 번의 이자 교환이 이루어집니다.",
     "2024년 10월 5일, 2025년 4월 5일, 2025년 10월 5일, 그리고 2026년 4월 5일입니다."],
])

# ---------------------------------------------------------------- 4. 첫 교환
timing = svg(820, 250,
             '<line x1="40" y1="120" x2="780" y2="120" stroke="#334155" stroke-width="4"/>' +
             '<circle cx="120" cy="120" r="10" fill="#334155"/><circle cx="700" cy="120" r="10" fill="#334155"/>' +
             text(120, 175, "4/5", 28) + text(700, 175, "10/5 (지급일)", 28) +
             arrow(700, 60, 700, 105, "flt") + text(700, 45, "SOFR 결정", 28, "#ea580c", 800) +
             arrow(120, 215, 120, 140, "gray") + text(330, 232, "LIBOR는 여기서 미리 결정", 26, "#475569", 700))
slide("첫 번째 교환 (2024년 10월 5일)", "114", "제1절 이자율 스왑의 메커니즘", f"""
<div class="pill-row"><span class="pill flt big">6개월 SOFR = 4.4%</span></div>
<div class="calc">
  <div class="row" data-from="2"><span class="lab">A가 받는 돈 <small class="fix">(고정)</small></span>
     <span class="eq bx" data-hl="2">1억 × (0.05 / 2) = <b class="fix">250만 달러</b></span></div>
  <div class="row" data-from="3"><span class="lab">A가 내는 돈 <small class="flt">(변동)</small></span>
     <span class="eq bx" data-hl="3">1억 × (0.044 / 2) = <b class="flt">220만 달러</b></span></div>
  <div class="row total" data-from="4"><span class="lab">상계 (net)</span>
     <span class="eq bx" data-hl="4">A는 은행으로부터 <b class="pos">30만 달러</b>만 수취</span></div>
</div>
<div class="grid2 tight" data-from="5">
  <div class="card">💡 <span class="mk" data-hl="5"><b>SOFR</b>: 지급일 <b>당일</b>에 결정</span><br>
  <span class="muted">vs. <b>LIBOR</b>: 6개월 <b>전</b>에 미리 결정</span></div>
  <div class="center">{timing}</div>
</div>""", [
    ["첫 번째 교환일인 2024년 10월 5일에 6개월 SOFR가 4.4%였다고 해 봅시다."],
    ["A는 은행으로부터 고정금리 이자를 받습니다. 연 5%를 반년치만 적용하니, 1억 곱하기 0.05 나누기 2, 즉 250만 달러입니다.",
     "2로 나누는 이유는 연 이자율을 6개월분으로 바꾸기 위해서입니다."],
    ["대신 A는 그 시점의 SOFR인 4.4%를 적용한 이자, 1억 곱하기 0.044 나누기 2, 즉 220만 달러를 은행에 지급합니다."],
    ["실제로는 두 금액을 모두 주고받을 필요 없이 상계를 해서, A가 은행으로부터 차액 30만 달러만 받으면 됩니다.",
     "두 번째 교환에서도 A는 똑같이 250만 달러를 받지만, 지급할 금액은 그날의 SOFR에 따라 결정됩니다."],
    ["여기서 중요한 포인트가 하나 있습니다. SOFR 방식에서는 10월 5일 지급에 쓰이는 변동금리가 바로 그날 결정됩니다.",
     "반면 과거 LIBOR를 쓰던 시절에는 6개월 전인 4월 5일에 미리 결정되었죠. 이것이 두 기준금리의 중요한 차이점입니다."],
])

# ---------------------------------------------------------------- 5. 부채의 변환
fig61 = svg(1300, 300,
            node(30, 100, 230, 100, "[부채]", kind="node debt", sub="채권자") +
            node(500, 100, 230, 100, "기업 A") + node(1030, 100, 230, 100, "은행", kind="node bank") +
            arrow(495, 150, 265, 150, "fix", "7%", dy=-20, size=34, data_hl="1 3") +
            arrow(1025, 125, 735, 125, "fix", "5%", dy=-20, size=34, data_from="2", data_hl="2 3") +
            arrow(735, 175, 1025, 175, "flt", "SOFR", dy=52, size=34, data_from="2", data_hl="2 3"))
slide("스왑의 활용 ① 부채의 변환 (그림 6.1)", "114", "제1절 이자율 스왑의 메커니즘", f"""
<div class="center">{fig61}</div>
<div class="calc">
  <div class="row" data-from="3"><span class="lab">A의 순지급</span>
    <span class="eq bx" data-hl="3"><span class="fix">7%</span> − <span class="fix">5%</span> + <span class="flt">SOFR</span> = <b class="flt">SOFR + 2%</b></span></div>
</div>
<div class="banner" data-from="4"><span class="mk" data-hl="4">연 7% <b class="fix">고정금리 채권</b> &nbsp;➜&nbsp; SOFR+2% <b class="flt">변동금리 채권</b></span></div>
<div class="note" data-from="5">↔ 반대 방향 스왑 (고정 지급 · 변동 수취) → <span class="mk" data-hl="5">변동금리 채권을 고정금리 채권으로 변환</span></div>
""", [
    ["이제 스왑을 어디에 쓰는지 봅시다. 첫 번째 용도는 부채의 성격을 바꾸는 것입니다.",
     "앞의 스왑을 체결한 기업 A가, 별도로 연 7%의 이자를 반년마다 지급하는 고정금리 채권을 발행했다고 해 봅시다."],
    ["A는 채권자에게 7%를 지급하고, 스왑에서는 은행으로부터 5%를 받고 SOFR를 지급합니다."],
    ["A의 입장에서 모두 합쳐 보면, 7%를 내고 5%를 받으니 고정금리 부분은 2%를 내는 셈이고, 여기에 SOFR를 추가로 냅니다.",
     "결국 A가 실질적으로 부담하는 이자는 SOFR 더하기 2%가 됩니다."],
    ["즉, 은행과의 이자율 스왑을 통해 A는 연 7% 고정금리 채권을 SOFR 더하기 2%의 변동금리 채권으로 바꾼 것입니다.",
     "명목원금을 실제로 주고받는다고 상상하면, 은행에게 변동금리 채권을 주고 그 대가로 고정금리 채권을 받았다고 생각할 수도 있습니다."],
    ["반대로, 변동금리 채권을 발행한 기업이 고정금리를 지급하고 변동금리를 받는 스왑을 맺으면, 변동금리 부채를 고정금리 부채로 바꿀 수 있습니다."],
])

# ---------------------------------------------------------------- 6. 자산의 변환
fig62 = svg(1300, 300,
            node(30, 100, 230, 100, "[자산]", kind="node asset", sub="보유 채권") +
            node(500, 100, 230, 100, "기업 A") + node(1030, 100, 230, 100, "은행", kind="node bank") +
            arrow(265, 150, 495, 150, "flt", "SOFR − 1%", dy=-20, size=32, data_hl="1 3 4") +
            arrow(1025, 125, 735, 125, "fix", "5%", dy=-20, size=34, data_from="2", data_hl="2 3") +
            arrow(735, 175, 1025, 175, "flt", "SOFR", dy=52, size=34, data_from="2", data_hl="2 3") +
            ring(380, 150, 150, 70, data_only="4"))
slide("스왑의 활용 ② 자산의 변환 (그림 6.2)", "115", "제1절 이자율 스왑의 메커니즘", f"""
<div class="center">{fig62}</div>
<div class="calc">
  <div class="row" data-from="3"><span class="lab">A의 순수취</span>
    <span class="eq bx" data-hl="3">(<span class="flt">SOFR</span> − 1%) − <span class="flt">SOFR</span> + <span class="fix">5%</span> = <b class="fix">4% (고정)</b></span></div>
</div>
<div class="grid2 tight" data-from="4">
  <div class="card">📌 <b>부채</b>: 내가 <b class="neg">내는</b> 돈 → 화살표가 A에서 <b>나감</b></div>
  <div class="card">📌 <b>자산</b>: 내가 <b class="pos">받는</b> 돈 → 화살표가 A로 <b>들어옴</b></div>
</div>
""", [
    ["스왑으로 부채의 성격을 바꿀 수 있는 것과 마찬가지로, 보유한 자산의 성격도 바꿀 수 있습니다.",
     "이번에는 A가 SOFR 빼기 1%의 이자를 받는 채권을 자산으로 보유하고 있다고 해 봅시다."],
    ["A는 이 자산에서 SOFR 빼기 1%를 받고, 은행과의 스왑에서는 SOFR를 지급하면서 5%의 고정금리를 받습니다."],
    ["합쳐 보면 받는 SOFR와 내는 SOFR가 서로 상쇄되고, 마이너스 1%와 플러스 5%가 남아서 실질적으로 4%의 고정금리를 받게 됩니다.",
     "즉, 변동금리 자산을 고정금리 4%짜리 자산으로 변환한 것이죠."],
    ["앞의 부채 그림과 비슷해 보이지만, 부채는 내가 내는 돈이고 자산은 내가 받는 돈입니다.",
     "그래서 왼쪽 화살표의 방향이 반대라는 점을 꼭 확인하세요."],
])

# ---------------------------------------------------------------- 7. 딜러
def dealer_fig(rate, bank_pays_fixed):
    inner = node(20, 80, 200, 90, "고객") + node(500, 80, 200, 90, "은행", kind="node bank")
    if bank_pays_fixed:   # bid: bank receives SOFR, pays fixed
        inner += arrow(225, 105, 495, 105, "flt", "SOFR", dy=-18)
        inner += arrow(495, 150, 225, 150, "fix", rate, dy=50, size=34)
    else:                 # ask: bank pays SOFR, receives fixed
        inner += arrow(495, 105, 225, 105, "flt", "SOFR", dy=-18)
        inner += arrow(225, 150, 495, 150, "fix", rate, dy=50, size=34)
    return svg(720, 240, inner)


slide("딜러로서의 은행: bid와 ask", "115", "제1절 이자율 스왑의 메커니즘", f"""
<div class="note top">은행 = 표준화된 스왑의 <b>딜러(dealer)</b> → <span class="mk" data-hl="1">두 가지 고정금리를 매 순간 고시</span> <span class="muted">(예: 3년 만기)</span></div>
<div class="grid2">
  <div class="card col bx" data-from="2" data-hl="2">
    <div class="kicker">사자 (bid)</div>
    <div class="huge fix">5.34%</div>
    <div>은행이 <b class="flt">SOFR를 받고</b> 지급하는 고정금리</div>
    {dealer_fig("5.34%", True)}
  </div>
  <div class="card col bx" data-from="3" data-hl="3">
    <div class="kicker">팔자 (ask / offer)</div>
    <div class="huge fix">5.37%</div>
    <div>은행이 <b class="flt">SOFR를 주고</b> 받는 고정금리</div>
    {dealer_fig("5.37%", False)}
  </div>
</div>
<div class="banner" data-from="4"><span class="mk" data-hl="4">줄 때는 낮게, 받을 때는 높게 → 5.37% − 5.34% = <b class="pos">0.03%</b> 은행의 몫</span></div>
""", [
    ["다음으로 은행의 역할을 봅시다. 스왑을 취급하는 은행들은 표준화된 스왑거래에서 일종의 딜러 역할을 합니다.",
     "즉, 두 가지 고정금리를 매 순간 고시하면서, 고객이 언제든 스왑을 체결할 수 있도록 준비하고 있습니다."],
    [("예를 들어 3년 만기 스왑에서, SOFR를 받는 조건으로 은행이 지급하는 고정금리 5.34%를 '사자', 즉 bid 금리라고 합니다.",
      "예를 들어 3년 만기 스왑에서, SOFR를 받는 조건으로 은행이 지급하는 고정금리 5.34%를 사자, 즉 비드 금리라고 합니다.")],
    [("반대로 SOFR를 지급하는 조건으로 은행이 받는 고정금리 5.37%를 '팔자', 즉 ask 또는 offer 금리라고 합니다.",
      "반대로 SOFR를 지급하는 조건으로 은행이 받는 고정금리 5.37%를 팔자, 즉 애스크 또는 오퍼 금리라고 합니다.")],
    ["은행은 고정금리를 줄 때는 낮게, 받을 때는 높게 고시합니다. 그 차이인 0.03%가 은행의 몫이 되는 것이죠.",
     ("이렇게 bid와 ask가 고시되면서 스왑 시장이 형성됩니다.", "이렇게 비드와 애스크가 고시되면서 스왑 시장이 형성됩니다.")],
])

# ---------------------------------------------------------------- 8. 비교우위
slide("자금조달 비용 절감 ① 비교우위 (표 6.1)", "115–116", "제1절 이자율 스왑의 메커니즘", f"""
<div class="grid2 g-tab">
  <div>
    <table class="t">
      <tr><th></th><th>고정금리</th><th>변동금리</th></tr>
      <tr><td>기업 A</td><td class="hc" data-hl="3">7.00%</td><td>6개월 SOFR + 0.50%</td></tr>
      <tr><td>기업 B</td><td>8.40%</td><td class="hc" data-hl="3">6개월 SOFR + 1.40%</td></tr>
      <tr class="diff" data-from="2"><td>차이</td><td class="hc" data-hl="2">1.40%</td><td class="hc" data-hl="2">0.90%</td></tr>
    </table>
    <div class="gap" data-from="2">차이의 격차 = 1.40% − 0.90% = <b class="pos">0.50%</b></div>
  </div>
  <div class="stack">
    <div class="card sm" data-from="3"><b>A</b>: 둘 다 유리하지만 고정금리 차이가 더 큼<br>→ <span class="mk" data-hl="3"><b class="fix">고정금리</b>에 비교우위</span></div>
    <div class="card sm" data-from="3"><b>B</b>: 둘 다 불리하지만 변동금리에서 덜 불리<br>→ <span class="mk" data-hl="3"><b class="flt">변동금리</b>에 비교우위</span></div>
    <div class="card sm warn" data-from="4">그런데… <span class="mk" data-hl="4">A는 <b class="flt">변동금리</b>를, B는 <b class="fix">고정금리</b>를 원한다!</span></div>
    <div class="card sm ok" data-from="5"><span class="mk" data-hl="5">① 유리한 방식으로 채권 발행<br>② 스왑으로 원하는 방식으로 변환</span></div>
  </div>
</div>""", [
    ["이제 이 장의 하이라이트인, 스왑을 통한 자금조달 비용 절감의 예를 보겠습니다.",
     "기업 A와 B가 각각 1억 달러를 차입하려 하는데, 시장에서 표에 있는 이자율을 요구한다고 합시다.",
     "같은 시장인데도 기업마다 조건이 다른 이유는, 각 기업의 신용위험이 다르기 때문입니다."],
    ["두 기업의 금리 차이를 계산해 봅시다. 고정금리는 8.40에서 7.00을 빼서 1.40%포인트, 변동금리는 1.40에서 0.50을 빼서 0.90%포인트 차이가 납니다.",
     "그리고 이 두 차이의 격차는 0.50%입니다. 이 숫자를 기억해 두세요."],
    ["A는 두 금리 모두에서 B보다 유리합니다. 하지만 고정금리에서의 차이가 더 크기 때문에, 상대적으로 고정금리가 더 유리합니다. 이것을 비교우위라고 하죠.",
     "반면 B는 두 금리 모두 불리하지만 변동금리의 차이가 더 작으니, 변동금리에서 덜 불리합니다. 즉 B는 변동금리에 비교우위가 있습니다."],
    ["그런데 A는 변동금리를, B는 고정금리를 선호한다고 가정해 봅시다.",
     "신용이 좋은 기업이 항상 변동금리를 선호하는 건 아닙니다. 주택담보대출을 받을 때 사람마다 고정과 변동 중 선호가 다른 것과 마찬가지입니다."],
    ["이렇게 자신이 유리한 차입 방식과 원하는 차입 방식이 다를 때는, 우선 유리한 방식으로 채권을 발행한 뒤, 스왑을 통해 원하는 방식으로 변환하면 됩니다."],
])


# ---------------------------------------------------------------- 9. 그림 6.3
def chain(ra, rb, hl_a="", hl_b="", hl_bank="", extra="", left="채권자", right="채권자",
          la="7%", lb="SOFR+1.4%", ca="fix", cb="flt", top_c="fix", bot_c="flt",
          bot_a="SOFR", bot_b="SOFR"):
    s = (node(20, 130, 190, 100, left, kind="node debt") +
         node(380, 130, 220, 100, "기업 A") +
         node(800, 130, 220, 100, "은행", kind="node bank") +
         node(1220, 130, 220, 100, "기업 B", kind="node alt") +
         node(1610, 130, 190, 100, right, kind="node debt") +
         arrow(375, 180, 215, 180, ca, la, dy=-20, size=32, data_hl=hl_a) +
         arrow(795, 155, 605, 155, top_c, ra, dy=-20, size=32, data_hl=hl_a + " " + hl_bank) +
         arrow(605, 205, 795, 205, bot_c, bot_a, dy=50, size=30, data_hl=hl_a) +
         arrow(1215, 155, 1025, 155, top_c, rb, dy=-20, size=32, data_hl=hl_b + " " + hl_bank) +
         arrow(1025, 205, 1215, 205, bot_c, bot_b, dy=50, size=30, data_hl=hl_b) +
         arrow(1445, 180, 1605, 180, cb, lb, dy=-24, size=25, data_hl=hl_b) + extra)
    return svg(1820, 330, s)


fig63 = chain("6.73%", "6.77%", hl_a="2", hl_b="3", hl_bank="4",
              extra=hlbox(10, 60, 800, 240, data_only="2") + hlbox(1015, 60, 795, 240, data_only="3")
              + ring(910, 120, 170, 80, data_only="4"))
slide("자금조달 비용 절감 ② 스왑의 구성 (그림 6.3)", "116", "제1절 이자율 스왑의 메커니즘", f"""
<div class="center">{fig63}</div>
<div class="grid3">
  <div class="card sm" data-from="2"><div class="kicker">기업 A</div>
    <div class="eq s">−7% + 6.73% − SOFR</div><div class="eq s">= −(<b class="flt">SOFR + 0.27%</b>)</div>
    <div class="muted">직접 변동 차입: SOFR + 0.50%</div><div class="pos b">→ 0.23% 절감</div></div>
  <div class="card sm" data-from="4"><div class="kicker">은행</div>
    <div class="eq s">6.77% − 6.73%</div><div class="eq s">= <b class="pos">0.04%</b></div>
    <div class="muted">수수료</div></div>
  <div class="card sm" data-from="3"><div class="kicker">기업 B</div>
    <div class="eq s">−(SOFR+1.4%) − 6.77% + SOFR</div><div class="eq s">= −<b class="fix">8.17%</b></div>
    <div class="muted">직접 고정 차입: 8.40%</div><div class="pos b">→ 0.23% 절감</div></div>
</div>""", [
    ["결과적으로 6개월마다 그림과 같은 이자 교환을 만들어 내는 스왑을, A, B, 그리고 은행이 체결했다고 생각해 봅시다.",
     "A는 비교우위가 있는 고정금리 7%로, B는 변동금리 SOFR 더하기 1.4%로 각각 채권을 발행했습니다."],
    ["A는 채권자에게 7%를 지급하면서, 은행과의 스왑에서 6.73%를 받고 SOFR를 지급합니다.",
     "모두 합하면 SOFR 더하기 0.27%가 됩니다.",
     "A가 직접 변동금리 채권을 발행했다면 SOFR 더하기 0.50%를 냈어야 하니, 0.23%를 절약한 셈입니다."],
    ["마찬가지로 B는 채권자에게 SOFR 더하기 1.4%를 지급하고, 스왑에서는 6.77%를 지급하고 SOFR를 받습니다.",
     "SOFR가 상쇄되어 B가 실제로 내는 이자는 8.17%이고, 직접 고정금리 채권을 발행했을 때의 8.40%보다 역시 0.23% 유리합니다."],
    ["은행은 B로부터 6.77%를 받아 A에게 6.73%를 주니, 그 차이인 0.04%를 수수료로 얻습니다."],
])

# ---------------------------------------------------------------- 10. 표 6.2 & 이점의 원천
bar = svg(1000, 200,
          '<rect x="40" y="40" width="414" height="80" fill="#2563eb"/>' +
          '<rect x="454" y="40" width="414" height="80" fill="#ea580c"/>' +
          '<rect x="868" y="40" width="72" height="80" fill="#475569"/>' +
          text(247, 92, "A 0.23%", 32, "#fff", 800) + text(661, 92, "B 0.23%", 32, "#fff", 800) +
          text(904, 92, "0.04", 24, "#fff", 800) +
          '<path d="M40,140 L40,160 L940,160 L940,140" fill="none" stroke="#1f2937" stroke-width="3"/>' +
          text(490, 196, "합계 0.50% = 1.40% − 0.90% (금리 차이의 격차)", 30, "#1f2937", 800))
slide("이점(advantage)의 합계와 그 원천 (표 6.2)", "117", "제1절 이자율 스왑의 메커니즘", f"""
<table class="t wide">
  <tr><th></th><th>채권자에게</th><th>은행에게</th><th>실제 지급 이자율</th><th>이점</th></tr>
  <tr><td>기업 A</td><td>7.00%</td><td>−6.73% + SOFR</td><td>SOFR + 0.27%</td><td class="hc pos" data-hl="2">0.23%</td></tr>
  <tr><td>기업 B</td><td>SOFR + 1.40%</td><td>6.77% − SOFR</td><td>8.17%</td><td class="hc pos" data-hl="2">0.23%</td></tr>
</table>
<div class="center" data-from="2" style="margin-top:22px">{bar}</div>
<div class="grid2 tight" data-from="3">
  <div class="card sm">❓ "두 차이는 같아야 하는데 불균형 → <b>차익</b>을 나눠 가졌다"?<br>
    → <span class="mk" data-hl="3">경제적 논리가 <b class="neg">취약</b></span>: 고정·변동은 금리 조정 주기가 달라 채권자가 지는 위험이 다름</div>
  <div class="card sm ok" data-from="4">✅ 그럼에도 현실에서 스왑으로<br><span class="mk" data-hl="4"><b>조달금리를 낮추는 것이 가능</b>하고 실행되고 있음</span><br>→ 스왑거래의 중요한 이점</div>
</div>""", [
    ["지금까지의 결과를 표로 정리하면 이렇습니다. A와 B 모두 0.23%씩 이점을 얻었습니다."],
    ["흥미로운 점은, A와 B의 이익과 은행의 수수료를 모두 더하면 0.23 더하기 0.23 더하기 0.04, 즉 0.50%가 된다는 것입니다.",
     "이것은 고정금리의 차이 1.40%와 변동금리의 차이 0.90%의 격차와 정확히 일치합니다. 이 0.50%를 세 주체가 나누어 가진 것이죠."],
    ["그렇다면 이 이점은 어디서 오는 걸까요? 흔히 두 금리 차이가 같아야 하는데 시장이 불균형이라서, 그 차익을 나눠 가졌다고 설명하기도 합니다.",
     "하지만 교재는 이 설명의 경제적 논리가 취약하다고 지적합니다.",
     "고정금리와 변동금리는 금리 조정 주기가 달라 채권자가 지는 위험이 다르므로, 두 차이가 같아야 할 이유를 찾기 어렵기 때문입니다."],
    ["그럼에도 현실에서는 스왑거래를 통해 조달금리를 낮추는 것이 가능하고, 실제로 실행되고 있습니다.",
     "이점의 이론적 원천이 무엇이든, 바로 여기에 스왑거래의 중요한 이점이 있다고 할 수 있습니다."],
])

# ---------------------------------------------------------------- 11. 그림 6.4 다른 분배
fig64 = chain("6.75%", "6.78%", hl_a="2", hl_b="3", hl_bank="3",
              extra=ring(700, 115, 90, 50, data_only="2") + ring(1120, 115, 90, 50, data_only="3"))
slide("이익을 다르게 나누기: 25bp / 22bp / 3bp (그림 6.4)", "117–118", "제1절 이자율 스왑의 메커니즘", f"""
<div class="pill-row">
  <span class="pill fixbg">A 이익 25bp</span><span class="pill fltbg">B 이익 22bp</span><span class="pill graybg">은행 3bp</span>
  <span class="muted" style="margin-left:24px">1bp = 0.01%</span>
</div>
<div class="center" data-from="2">{fig64}</div>
<div class="grid2 tight">
  <div class="card sm" data-from="2"><div class="kicker">기업 A</div>목표 SOFR + 0.25% →<br>
    <span class="eq s">−7% + <b class="mk" data-hl="2">6.75%</b> − SOFR = −(SOFR + 0.25%)</span></div>
  <div class="card sm" data-from="3"><div class="kicker">은행 → 기업 B</div>은행 3bp → B에게 <b class="mk" data-hl="3">6.78%</b> 요구<br>
    <span class="eq s">(SOFR + 1.40%) + (6.78% − SOFR) = 8.18% → <b class="pos">22bp</b></span></div>
</div>""", [
    ["세 주체의 이익을 다른 비율로 나눌 수도 있습니다.",
     "예를 들어 A가 25bp, B가 22bp, 은행이 3bp를 갖도록 하려면 스왑을 어떻게 구성해야 할까요?",
     ("참고로 1bp, 즉 1 베이시스 포인트는 0.01%입니다.", "참고로 일 비피, 즉 일 베이시스 포인트는 영 점 영일 퍼센트입니다.")],
    ["A에게 25bp의 이익이 가려면, 실제 지급이자가 SOFR 더하기 0.25%가 되어야 합니다.",
     "채권자에게 7%를 내야 하므로, 은행으로부터 6.75%를 받고 SOFR를 지급하도록 구성하면 됩니다."],
    ["은행이 3bp의 수수료를 얻으려면, B에게는 6.78%를 요구해야 합니다.",
     "그러면 B의 실제 지급이자는 SOFR 더하기 1.40%에 6.78% 빼기 SOFR를 더한 8.18%가 되어, 8.40%보다 22bp 이익을 얻게 됩니다."],
])

# ---------------------------------------------------------------- 12. 신용위험
cr_extra = (
    '<line x1="910" y1="40" x2="910" y2="310" stroke="#94a3b8" stroke-width="3" stroke-dasharray="8 8"/>' +
    text(700, 50, "스왑 ① (은행–A)", 26, "#475569", 700) + text(1120, 50, "스왑 ② (은행–B)", 26, "#475569", 700) +
    badge(700, 300, "은행에 − 가치", "red", data_from="2", w=230) +
    badge(1120, 300, "은행에 + 가치", "green", data_from="2", w=230) +
    f'<g data-only="3"><line x1="1225" y1="135" x2="1435" y2="225" stroke="#dc2626" stroke-width="10" stroke-linecap="round"/>'
    f'<line x1="1435" y1="135" x2="1225" y2="225" stroke="#dc2626" stroke-width="10" stroke-linecap="round"/></g>' +
    f'<g data-only="4"><line x1="385" y1="135" x2="595" y2="225" stroke="#dc2626" stroke-width="10" stroke-linecap="round"/>'
    f'<line x1="595" y1="135" x2="385" y2="225" stroke="#dc2626" stroke-width="10" stroke-linecap="round"/></g>')
figcr = chain("6.75%", "6.78%", extra=cr_extra).replace('width="1820" height="330"', 'width="1500" height="272"')
slide("은행 입장에서 본 신용위험", "118–119", "제1절 이자율 스왑의 메커니즘", f"""
<div class="note top"><b>신용위험(credit risk)</b> = 거래 상대방이 <span class="mk" data-hl="1">약속한 대로 계약을 이행하지 못할 위험</span></div>
<div class="center" style="height:300px">{figcr}</div>
<div class="swap-cases">
  <div class="card sm" data-only="2">📉 <b>SOFR가 크게 하락</b>하면 → 스왑①: 낮은 SOFR 받고 6.75% 지급 → <b class="neg">−</b> &nbsp;/&nbsp; 스왑②: 6.78% 받고 낮은 SOFR 지급 → <b class="pos">+</b></div>
  <div class="card sm" data-only="3">💥 <b>B 파산</b> → 은행은 <b class="pos">+ 스왑</b>을 잃고, <b class="neg">− 스왑</b>(A)은 계속 유지 → <span class="mk hl">가치 하락(손실)</span></div>
  <div class="card sm" data-only="4">💥 <b>A 파산</b> → A에게 그 스왑은 <b class="pos">+ 자산</b> → 누군가 소유권을 주장 → <span class="mk hl">은행의 − 부채는 없어지지 않음</span></div>
  <div class="card sm warn" data-only="5">⚖️ <span class="mk hl"><b>비대칭적 위험</b>: + 가치 스왑은 상실될 수 있지만, − 가치 스왑은 사라지지 않는다</span></div>
  <div class="card sm ok" data-only="6">🏦 은행이 스왑을 하는 이유: ① 수수료 수입 &nbsp;② 채권 발행 시 <span class="mk hl">서로 맞는 기업을 매칭</span>해 유리한 차입 조건 제공 (A·B는 서로 알 필요 없음)</div>
</div>""", [
    ["이번에는 은행 입장에서 스왑거래의 위험을 생각해 봅시다. 바로 앞의 그림 6.4를 예로 듭니다.",
     "은행은 A로부터 SOFR를 받아 B에게 전달하고, B로부터 6.78%를 받아 A에게 6.75%를 지급하면서 3bp의 수익을 얻습니다.",
     "이때 은행은 신용위험, 즉 거래 상대방이 약속한 대로 계약을 이행하지 못할 위험에 노출됩니다."],
    ["중요한 것은, 은행이 중개한 두 스왑이 서로 분리된 별개의 계약이라는 점입니다. 그래서 하나는 플러스 가치의 자산, 다른 하나는 마이너스 가치의 부채가 됩니다.",
     "예를 들어 SOFR가 계약 당시보다 많이 낮아지면, A와 맺은 스왑은 은행에게 마이너스 가치가 됩니다. 낮은 SOFR를 받으면서 고정된 6.75%를 내야 하니까요.",
     "반대로 B와 맺은 스왑은 높은 6.78%를 받으면서 낮은 SOFR를 내니 플러스 가치가 됩니다."],
    ["두 스왑이 정상적으로 진행되는 한, 둘은 서로 상쇄되어 은행에 불이익이 없습니다.",
     "그러나 만일 B가 파산해서 스왑을 지속할 수 없게 되면, 은행은 플러스 가치의 스왑을 잃고, 마이너스 가치인 A와의 스왑은 계속 유지해야 합니다. 결국 손실을 보게 되죠."],
    ["반대로 A가 파산하는 경우는 어떨까요? 이때 은행의 마이너스 가치 부채는 없어지지 않습니다.",
     "A의 입장에서 그 스왑은 플러스 가치의 자산이므로, A가 파산하더라도 그 자산에 대해 누군가가 소유권을 주장하고 스왑 계약은 지속되기 때문입니다."],
    ["종합하면, 은행 입장에서 플러스 가치의 스왑은 상실될 수 있지만 마이너스 가치의 스왑은 사라지지 않는, 비대칭적 위험에 놓이게 됩니다.",
     "계약 불이행이 흔한 일은 아니지만, 이런 위험의 존재는 꼭 알아 두어야 합니다."],
    ["그렇다면 은행은 왜 스왑에 관심을 가질까요? 수수료 수입도 있지만, 기업의 채권 발행 업무를 맡으면서 더 유리한 차입 조건을 만들어 주는 도구로 스왑을 쓸 수 있기 때문입니다.",
     "은행은 서로 연결했을 때 모두에게 유리한 기업들을 찾아 매치시키는 역할을 하는 셈이고, 거래는 각각 별개이므로 A와 B는 서로에 대해 알 필요가 없습니다."],
])

# ---------------------------------------------------------------- 13. 제2절 개요 + 예제
slide("이자율 스왑의 가치 계산: 왜, 그리고 예제", "119–122", "제2절 이자율 스왑의 가치 계산", f"""
<div class="grid2 g-val">
  <div class="stack">
    <div class="card sm">⏳ 시간 경과 + <span class="mk" data-hl="1"><b>이자율 기간구조 변화</b></span><br>→ 향후 현금흐름의 현재가치가 계속 변함</div>
    <div class="card sm" data-from="2">스왑 포지션 = 가치에 따라 <b class="pos">자산</b> 또는 <b class="neg">부채</b><br>
      <span class="mk" data-hl="2"><b>부외(off-balance sheet)</b> 처리 시 기업가치 왜곡</span></div>
    <div class="card sm ok" data-from="4"><b>두 가지 평가 방법</b><br>
      <span class="mk" data-hl="4">① 선도금리계약(FRA)의 포트폴리오</span><br><span class="mk" data-hl="4">② 두 채권의 교환</span></div>
  </div>
  <div class="card" data-from="3">
    <div class="kicker">예제</div>
    <table class="kv sm">
      <tr><td>명목원금</td><td>100</td></tr>
      <tr><td>수취</td><td class="fix">연 7% 고정 (반년마다 3.5)</td></tr>
      <tr><td>지급</td><td class="flt">6개월 SOFR</td></tr>
      <tr><td>남은 만기</td><td>20개월 → 교환: 2·8·14·20개월</td></tr>
    </table>
    <table class="t sm">
      <tr><th>만기</th><th>2개월</th><th>8개월</th><th>14개월</th><th>20개월</th></tr>
      <tr><td>연속복리</td><td>7.0%</td><td>7.2%</td><td>7.4%</td><td>7.5%</td></tr>
    </table>
    <div class="muted">지난 4개월 무위험이자율: 6.6754%</div>
  </div>
</div>""", [
    ["이제 제2절, 이자율 스왑의 가치 계산으로 넘어가겠습니다.",
     "이자율 스왑의 가치는 시간이 지남에 따라 계속 변합니다. 남은 기간이 바뀌고, 특히 이자율의 기간구조가 변하기 때문에 앞으로의 현금흐름의 현재가치가 계속 달라지죠."],
    ["스왑 포지션은 그 가치에 따라 자산이 될 수도, 부채가 될 수도 있어서 기업가치에 상당한 영향을 줍니다.",
     "그런데 스왑은 종종 대차대조표에 나타나지 않는 부외거래로 처리되기 때문에, 스왑의 현재가치를 빼고 보면 실제 기업가치가 왜곡될 수 있습니다."],
    ["예제를 정리해 보겠습니다. 명목원금 100에 대해 연 7%의 고정금리를 받고, 6개월 SOFR를 지급하는 스왑입니다.",
     "만기까지 20개월이 남아 있어서 2개월, 8개월, 14개월, 20개월 시점에 이자 교환이 있고, 고정금리 이자는 매번 3.5입니다.",
     "연속복리 기준 기간구조는 각각 7.0%, 7.2%, 7.4%, 7.5%이고, 지난 4개월 동안의 무위험이자율은 6.6754%입니다."],
    [("이 스왑의 가치를 두 가지 방법으로 구해 보겠습니다. 첫째는 선도금리계약, 즉 FRA들의 포트폴리오로 보는 방법이고, 둘째는 두 채권의 교환으로 보는 방법입니다.",
      "이 스왑의 가치를 두 가지 방법으로 구해 보겠습니다. 첫째는 선도금리계약들의 포트폴리오로 보는 방법이고, 둘째는 두 채권의 교환으로 보는 방법입니다."),
     "그리고 두 방법의 답이 같다는 것도 확인해 보겠습니다."],
])

# ---------------------------------------------------------------- 14. 첫 교환 가치
tl14 = svg(1200, 230,
           '<line x1="60" y1="120" x2="1140" y2="120" stroke="#334155" stroke-width="5"/>' +
           "".join(f'<circle cx="{x}" cy="120" r="12" fill="#334155"/>' + text(x, 175, l, 30)
                   for x, l in [(150, "−4개월"), (750, "0 (현재)"), (1050, "2개월")]) +
           '<rect x="150" y="70" width="600" height="30" rx="8" fill="#94a3b8"/>' +
           '<rect x="750" y="70" width="300" height="30" rx="8" fill="#ea580c"/>' +
           text(450, 55, "지난 4개월: 6.6754% (이미 발생)", 28, "#475569", 700) +
           text(900, 55, "향후 2개월: 7.0%", 28, "#ea580c", 800) +
           text(600, 222, "2개월 시점에 적용될 6개월 SOFR = 두 구간이 섞인 금리", 28, "#1f2937", 700))
slide("방법 ① FRA 포트폴리오: 첫 번째 교환", "123", "제2절 이자율 스왑의 가치 계산", f"""
<div class="center">{tl14}</div>
<div class="calc">
  <div class="row" data-from="2"><span class="lab">가중평균 (연속)</span>
    <span class="eq bx" data-hl="2"><b>⅔</b> × 6.6754% + <b>⅓</b> × 7.0% = <b class="flt">6.7836%</b></span></div>
  <div class="row" data-from="3"><span class="lab">연 2회 복리로</span>
    <span class="eq bx" data-hl="3">2 × (e<sup>0.067836/2</sup> − 1) = <b class="flt">6.9%</b></span></div>
  <div class="row total" data-from="4"><span class="lab">현재가치</span>
    <span class="eq bx" data-hl="4">[100 × (0.07 − 0.069) ÷ 2] × e<sup>−0.07×(2/12)</sup> = <b class="pos">0.0494</b></span></div>
</div>
<div class="footnote" data-from="2">※ 교재 본문의 가중치 0.6 / 0.4는 2/3 / 1/3의 오기 (6.7836%가 나오려면 2/3, 1/3)</div>""", [
    ["먼저 2개월 시점의 첫 번째 교환을 봅시다. 여기에 적용될 6개월 SOFR는 4개월 전부터 2개월 후까지의 기간에 대한 금리입니다.",
     "SOFR는 그 기간의 실제 금리가 반영되어 지급일에 결정되므로, 이미 지나간 4개월과 앞으로 남은 2개월이 섞여 있는 셈이죠."],
    ["그래서 지난 4개월의 이자율 6.6754%와 향후 2개월의 이자율 7.0%를, 적용 기간의 비율로 가중평균합니다.",
     "가중치는 6개월 중 4개월과 2개월이니 3분의 2와 3분의 1이고, 계산하면 6.7836%가 됩니다.",
     "교재에는 가중치가 0.6과 0.4로 인쇄되어 있는데, 6.7836%가 나오려면 3분의 2와 3분의 1이어야 하니 참고하세요."],
    ["이 금리는 연속복리이므로, 이자 지급 방식에 맞게 연 2회 복리, 즉 이산복리로 전환합니다. 그러면 6.9%가 됩니다.",
     "다시 말해, 교환되는 고정금리가 6.9%였다면 이 교환의 현재가치는 0이 됩니다."],
    ["그런데 실제로는 7%의 고정금리를 받으므로, 차이 0.1%의 반년치에 원금 100을 곱한 값을, 2개월 동안 7%로 할인합니다.",
     "그 결과 첫 교환의 현재가치는 0.0494입니다."],
])

# ---------------------------------------------------------------- 15. 나머지 교환
slide("방법 ① FRA 포트폴리오: 나머지 교환과 합계", "121–123", "제2절 이자율 스왑의 가치 계산", f"""
<div class="note top">선도이자율 &nbsp;<span class="eq s">F = (R<sub>2</sub>T<sub>2</sub> − R<sub>1</sub>T<sub>1</sub>) / (T<sub>2</sub> − T<sub>1</sub>)</span>
  &nbsp;→ 반기복리로 환산 → <span class="mk" data-hl="1">(7% − 변동금리) ÷ 2 × 100 을 할인</span></div>
<table class="t wide">
  <tr><th>교환 시점</th><th>변동금리 (연속)</th><th>반기복리 환산</th><th>현재가치</th></tr>
  <tr><td>2개월</td><td>6.7836%</td><td>6.9000%</td><td class="pos">+0.0494</td></tr>
  <tr data-from="2" class="hr" data-hl="2"><td>8개월</td><td>7.2667%</td><td>7.4003%</td><td class="neg">−0.1908</td></tr>
  <tr data-from="3" class="hr" data-hl="3"><td>14개월</td><td>7.6667%</td><td>7.8155%</td><td class="neg">−0.3740</td></tr>
  <tr data-from="3" class="hr" data-hl="3"><td>20개월</td><td>7.7333%</td><td>7.8848%</td><td class="neg">−0.3904</td></tr>
  <tr data-from="4" class="sum hr" data-hl="4"><td colspan="3">스왑의 이론적 현재가치 (합계)</td><td class="neg"><b>−0.9058</b></td></tr>
</table>
<div class="footnote" data-from="2">예: 2→8개월 선도이자율 = (7.2% × 8/12 − 7.0% × 2/12) ÷ (6/12) = 7.2667%</div>""", [
    ["나머지 세 번의 교환은 금리가 아직 전혀 정해지지 않았습니다. 그래서 기간구조로부터 선도이자율을 구해서 변동금리로 간주합니다.",
     "선도이자율은 긴 기간의 이자율에 기간을 곱한 값에서 짧은 기간의 값을 뺀 뒤, 두 기간의 차이로 나누어 구합니다."],
    ["예를 들어 2개월에서 8개월 사이의 선도이자율은 7.2667%이고, 반기복리로 바꾸면 약 7.40%입니다.",
     "받는 7%보다 내는 변동금리가 더 높으니, 이 교환의 현재가치는 마이너스 0.1908입니다."],
    ["같은 방법으로 계산하면 14개월 시점은 마이너스 0.3740, 20개월 시점은 마이너스 0.3904가 됩니다."],
    ["네 번의 이자 교환의 현재가치를 모두 더하면 마이너스 0.9058이 됩니다. 이것이 이 스왑의 이론적 현재가치입니다.",
     "고정금리 7%를 받는데 앞으로의 변동금리가 그보다 높을 것으로 예상되니, 고정금리를 받는 쪽에게는 마이너스 가치가 되는 것이죠."],
])

# ---------------------------------------------------------------- 16. 채권 교환 관점
fig65 = svg(1300, 250,
            '<line x1="40" y1="70" x2="1260" y2="70" stroke="#334155" stroke-width="5"/>' +
            "".join(f'<circle cx="{x}" cy="70" r="10" fill="#334155"/>' + text(x, 45, l, 28)
                    for x, l in [(90, "−4m"), (290, "0"), (390, "2m"), (690, "8m"), (990, "14m"), (1210, "20m")]) +
            "".join(text(x, 140, s, 28, "#475569", 700) for x, s in [(690, "100 + I₂"), (990, "100 + I₃"), (1210, "100 + I₄")]) +
            text(390, 140, "100 + 3.45", 30, "#ea580c", 800) +
            ring(390, 132, 105, 34, data_only="3 4") +
            arrow(330, 200, 300, 110, "red", data_only="4") +
            text(560, 225, "현재로 할인 → V_vb", 28, "#dc2626", 800, data_only="4") +
            text(990, 225, "이자 지급 직후 가치 = 액면 100", 28, "#2563eb", 800, data_only="3"))
slide("방법 ② 채권 교환의 관점 (그림 6.5)", "123–124", "제2절 이자율 스왑의 가치 계산", f"""
<div class="banner sm"><span class="mk" data-hl="1">고정 수취·변동 지급 스왑 = <b class="fix">고정금리 채권 보유</b> + <b class="flt">변동금리 채권 발행</b></span>
  &nbsp;→&nbsp; <b>V<sub>swap</sub> = V<sub>fb</sub> − V<sub>vb</sub></b></div>
<div class="calc">
  <div class="row" data-from="2"><span class="lab fix">V<sub>fb</sub></span>
    <span class="eq s bx" data-hl="2">3.5e<sup>−0.07×2/12</sup> + 3.5e<sup>−0.072×8/12</sup> + 3.5e<sup>−0.074×14/12</sup> + 103.5e<sup>−0.075×20/12</sup> = <b class="fix">101.3443</b></span></div>
</div>
<div class="center" data-from="3">{fig65}</div>
<div class="calc">
  <div class="row" data-from="4"><span class="lab flt">V<sub>vb</sub></span>
    <span class="eq s bx" data-hl="4">(100 + 3.45) × e<sup>−0.07×2/12</sup> = <b class="flt">102.2501</b></span></div>
  <div class="row total" data-from="5"><span class="lab">V<sub>swap</sub></span>
    <span class="eq s bx" data-hl="5">101.3443 − 102.2501 = <b class="neg">−0.9058</b> &nbsp;✔ 방법 ①과 일치</span></div>
</div>""", [
    ["두 번째 방법은 채권 교환의 관점입니다. 명목원금을 만기에 서로 교환한다고 가정하면, 이 스왑은 변동금리 채권을 발행해서 고정금리 채권과 바꾼 것으로 볼 수 있습니다.",
     "즉, 고정금리 채권을 보유하고 변동금리 채권을 발행한 포지션이므로, 스왑의 가치는 고정금리 채권 가치에서 변동금리 채권 가치를 뺀 것입니다."],
    ["고정금리 채권은 네 번의 교환 시점에 3.5, 3.5, 3.5, 그리고 원금을 포함한 103.5의 현금흐름을 만듭니다.",
     "이것을 기간구조에 맞추어 할인하면, 고정금리 채권의 현재가치는 101.3443입니다."],
    ["변동금리 채권에는 아이디어가 하나 필요합니다. 이자를 지급한 직후 변동금리 채권의 가치는 항상 액면과 같아진다는 사실입니다.",
     "이자율이 시장금리로 계속 재조정되니, 지급 직후에는 남은 현금흐름을 시장금리로 할인한 값이 정확히 액면 100이 되기 때문이죠.",
     "따라서 2개월 시점에서 변동금리 채권의 가치는 액면 100에 첫 이표 3.45를 더한 103.45가 됩니다. 3.45는 앞에서 구한 6.9%의 반년치입니다."],
    ["이것을 현재 시점으로 할인하면, 변동금리 채권의 현재가치는 102.2501입니다."],
    ["결국 스왑의 가치는 101.3443 빼기 102.2501, 즉 마이너스 0.9058입니다.",
     "앞에서 선도거래의 포트폴리오로 계산한 결과와 정확히 일치하죠. 두 방법은 같은 스왑을 다른 각도에서 본 것일 뿐입니다."],
])

# ---------------------------------------------------------------- 17. 통화 스왑 메커니즘
slide("통화 스왑(currency swap)의 메커니즘 (표 6.3)", "125", "제3절 통화 스왑과 그 가치평가", f"""
<div class="banner sm"><span class="mk" data-hl="1"><b class="fix">한 통화</b>의 고정금리 지급 ⇄ <b class="gbp">다른 통화</b>의 고정금리 지급</span></div>
<div class="grid2 g-tab">
  <div data-from="2">
    <table class="t">
      <tr><th></th><th>달러화 ($)</th><th>파운드화 (£)</th></tr>
      <tr><td>기업 A</td><td class="hc" data-hl="3">6.0%</td><td>7.0%</td></tr>
      <tr><td>기업 B</td><td>7.5%</td><td class="hc" data-hl="3">8.0%</td></tr>
      <tr class="diff"><td>차이</td><td class="hc" data-hl="2">1.5%</td><td class="hc" data-hl="2">1.0%</td></tr>
    </table>
  </div>
  <div class="stack">
    <div class="card sm" data-from="3"><b>A</b> → <span class="mk" data-hl="3"><b class="fix">달러화</b> 차입에 비교우위</span> &nbsp;/&nbsp; <b>B</b> → <span class="mk" data-hl="3"><b class="gbp">파운드화</b>에 비교우위</span></div>
    <div class="card sm warn" data-from="4">A: 영업이익이 파운드 → <b class="gbp">파운드 차입 희망</b><br>B: <b class="fix">달러 차입 희망</b></div>
    <div class="card sm ok" data-from="4"><span class="mk" data-hl="4">유리한 통화로 차입 → 이자 현금흐름을 교환</span></div>
    <div class="card sm" data-from="5">📰 국가 간(중앙은행) 통화 스왑: 맞교환·재교환은 같지만 <span class="mk" data-hl="5">외환 부족 대비가 목적</span> → 성격이 다름</div>
  </div>
</div>""", [
    ["이제 제3절, 통화 스왑입니다. 가장 단순한 형태의 통화 스왑은 어떤 통화에 대한 고정금리 지급과, 다른 통화에 대한 고정금리 지급을 서로 맞바꾸는 거래입니다.",
     "이자율 스왑처럼 자산이나 부채를 다른 통화의 자산이나 부채로 전환할 수 있고, 잘 설계하면 이자 부담도 줄일 수 있습니다."],
    ["A와 B 두 기업이 달러화와 파운드화에 대해 표와 같은 차입 조건을 제시받았다고 합시다.",
     "달러화에서 두 기업의 차이는 1.5%, 파운드화에서는 1.0%입니다."],
    ["A는 두 통화 모두 유리하지만, 차이가 더 큰 달러화 차입에 비교우위가 있습니다. B는 차이가 더 작은 파운드화에서 덜 불리하니 파운드화에 비교우위가 있죠."],
    ["그런데 A는 영업이익의 많은 부분이 파운드화로 발생해서 파운드화 차입을 원하고, B는 반대로 달러화 차입을 원한다고 해 봅시다.",
     "이럴 때 A는 유리한 달러화로, B는 덜 불리한 파운드화로 차입한 뒤 이자 지급의 현금흐름을 교환하면 됩니다."],
    ["참고로, 뉴스에 나오는 국가 간 통화 스왑은 중앙은행끼리 통화를 맞교환하고 나중에 재교환한다는 점은 같지만, 외환 부족 같은 위기에 대비하는 것이 목적이라 성격이 다릅니다."],
])

# ---------------------------------------------------------------- 18. 그림 6.6
fig66 = chain("$ 6%", "$ 7.3%", hl_a="2", hl_b="3", hl_bank="4", la="$ 6%", lb="£ 8%", ca="fix", cb="gbp",
              top_c="fix", bot_c="gbp", bot_a="£ 6.8%", bot_b="£ 8%",
              extra=hlbox(10, 60, 800, 240, data_only="2") + hlbox(1015, 60, 795, 240, data_only="3")
              + ring(910, 175, 200, 110, data_only="4"))
slide("통화 스왑의 구성 (그림 6.6, 표 6.4)", "126–127", "제3절 통화 스왑과 그 가치평가", f"""
<div class="center">{fig66}</div>
<div class="grid3">
  <div class="card sm" data-from="2"><div class="kicker">기업 A</div>
    <div class="eq s">−$6% + $6% − £6.8%</div><div class="eq s">= <b class="gbp">£ 6.8%</b> 지급</div>
    <div class="muted">직접 파운드 차입 7.0%</div><div class="pos b">→ £ 0.20% 절감</div></div>
  <div class="card sm" data-from="4"><div class="kicker">은행</div>
    <div class="eq s">$: 7.3 − 6 = <b class="pos">+1.3%</b></div><div class="eq s">£: 6.8 − 8 = <b class="neg">−1.2%</b></div>
    <div class="mk hl">→ 환위험! 파운드 선도매입으로 헤지</div></div>
  <div class="card sm" data-from="3"><div class="kicker">기업 B</div>
    <div class="eq s">−£8% + £8% − $7.3%</div><div class="eq s">= <b class="fix">$ 7.3%</b> 지급</div>
    <div class="muted">직접 달러 차입 7.5%</div><div class="pos b">→ $ 0.20% 절감</div></div>
</div>
<div class="note" data-from="5">🔁 통화 스왑은 <span class="mk" data-hl="5">시작 시 그 시점 환율로 원금을 실제 교환하고, 종결 시 다시 교환</span> (이자율 스왑과 차이)</div>""", [
    ["중간에 은행이 개입하여 그림과 같은 통화 스왑을 체결했다고 합시다. 1년마다 이자 교환이 이루어집니다."],
    ["A는 달러화 채권에 대해 연 6%의 달러 이자를 채권자에게 지급하면서, 은행으로부터 그 달러 이자를 그대로 받고, 대신 은행에 6.8%의 파운드화 이자를 지급합니다.",
     "결과적으로 A는 파운드로 6.8%를 내게 되어, 직접 파운드화 채권을 발행했을 때의 7%보다 0.20%를 절감합니다."],
    ["한편 B는 파운드화 채권자에게 8%를 지급하고, 은행과의 스왑에서 8%의 파운드화 이자를 받는 대신 7.3%의 달러 이자를 지급합니다.",
     "실질적으로 7.3%의 달러 이자를 내는 셈이니, 직접 달러화로 발행했을 때의 7.5%보다 0.20% 절감됩니다."],
    ["그런데 은행의 현금흐름을 보면, 달러화로는 1.3%를 얻지만 파운드화로는 마이너스 1.2%가 발생합니다.",
     "통화가 서로 다르기 때문에 단순히 빼서 0.1%를 번다고 할 수 없습니다. 파운드화가 강세가 되면 전체적으로 손실을 볼 수 있죠.",
     "그래서 은행은 파운드화 선도매입 같은 방법으로 환위험을 헤지할 필요가 있습니다."],
    ["또 하나, 이자율 스왑과 달리 통화 스왑에서는 보통 시작할 때 그 시점의 환율로 원금을 실제로 교환하고, 종결할 때 다시 교환합니다.",
     "그 사이 환율이 변하므로, 종결 시 원금의 상대적 가치는 시작 시점과 다르게 됩니다."],
])

# ---------------------------------------------------------------- 19. 통화 스왑 가치평가 ①
slide("통화 스왑 가치평가 ① 두 채권의 가치 차이", "127–128", "제3절 통화 스왑과 그 가치평가", f"""
<div class="grid2 g-cs">
  <div class="card sm">
    <div class="kicker">예제 (한국 기업)</div>
    <table class="kv sm">
      <tr><td>지급</td><td>원금 180억 원 × 연 5.5% → 반년 <b>495</b>(백만 원)</td></tr>
      <tr><td>수취</td><td>원금 1,400만 달러 × 연 6% → 반년 <b>0.42</b>(백만 $)</td></tr>
      <tr><td>남은 만기</td><td>22개월 · 교환 4·10·16·22개월</td></tr>
      <tr><td>환율</td><td>1,310원 / $</td></tr>
    </table>
    <table class="t sm">
      <tr><th></th><th>4m</th><th>10m</th><th>16m</th><th>22m</th></tr>
      <tr><td>한국</td><td>5%</td><td>5.25%</td><td>5.5%</td><td>5.6%</td></tr>
      <tr><td>미국</td><td>5.5%</td><td>5.75%</td><td>6%</td><td>6.1%</td></tr>
    </table>
  </div>
  <div class="stack">
    <div class="card sm" data-from="2"><span class="mk" data-hl="2">= <b class="fix">달러 채권 매입</b> + <b class="neg">원화 채권 발행</b></span><br>→ 가치 = V<sub>d</sub> × S − V<sub>w</sub></div>
    <div class="card sm bx" data-from="3" data-hl="3"><b class="fix">V<sub>d</sub></b> : (0.42, 0.42, 0.42, 14.42)를 미국 기간구조로 할인<br>= <b class="fix">14.0947</b> 백만 달러</div>
    <div class="card sm bx" data-from="4" data-hl="4"><b class="neg">V<sub>w</sub></b> : (495, 495, 495, 18,495)를 한국 기간구조로 할인<br>= <b class="neg">18,111.029</b> 백만 원</div>
    <div class="card sm ok bx" data-from="5" data-hl="5">14.0947 × 1,310 − 18,111.029 = <b class="pos">353.022</b> 백만 원<br>≈ 3억 5,302만 원</div>
  </div>
</div>""", [
    ["이제 통화 스왑의 가치를 평가해 봅시다. 예를 하나 들겠습니다.",
     "어떤 한국 기업이 6개월마다 명목원금 180억 원에 대해 연 5.5%의 이자를 지급하면서, 1,400만 달러에 대해 연 6%의 이자를 받는 통화 스왑을 수년 전에 체결했습니다.",
     "이제 만기까지 22개월이 남아, 4, 10, 16개월 시점에 이자 교환이, 22개월 시점에 이자와 원금의 교환이 이루어집니다.",
     "현재 환율은 달러당 1,310원이고, 각 시점의 기간구조는 화면과 같습니다."],
    ["이 기업은 달러로 이자와 원금을 받고 원화로 지급하므로, 달러화 채권을 매입하고 원화 채권을 발행한 것과 같은 포지션입니다.",
     "두 채권 모두 고정금리라 현금흐름이 확정되어 있으니, 각각의 현재가치를 구하고 환율을 적용해 차이를 계산하면 됩니다."],
    ["백만 단위로 보면, 달러 채권의 현금흐름은 0.42, 0.42, 0.42, 그리고 원금을 포함한 14.42입니다.",
     "이것을 미국의 기간구조로 할인하면 달러 표시 현재가치는 14.0947백만 달러입니다."],
    ["원화 채권의 현금흐름은 495, 495, 495, 그리고 18,495백만 원이고, 한국의 기간구조로 할인하면 18,111.029백만 원입니다."],
    ["달러 표시 현재가치에 오늘의 환율 1,310원을 곱해 원화로 바꾸고, 둘의 차이를 구하면 353.022백만 원입니다.",
     ("즉 이 통화 스왑의 가치는 약 3억 5천3백만 원입니다.", "즉 이 통화 스왑의 가치는 약 삼억 오천삼백만 원입니다.")],
])

# ---------------------------------------------------------------- 20. 통화 스왑 가치평가 ②
slide("통화 스왑 가치평가 ② 통화 선도거래의 포트폴리오", "128–129", "제3절 통화 스왑과 그 가치평가", f"""
<div class="note top">각 교환 = <b>달러 선도매입</b> &nbsp;|&nbsp; 4개월: 0.42백만 $를 495백만 원에 → 적용 환율 <span class="mk" data-hl="1">495 ÷ 0.42 = 1,178.57원</span></div>
<div class="calc" data-from="2">
  <div class="row"><span class="lab">F(4개월)</span><span class="eq s bx" data-hl="2">1,310 e<sup>(0.05 − 0.055)×4/12</sup> = <b>1,307.82</b></span></div>
  <div class="row"><span class="lab">현재가치</span><span class="eq s bx" data-hl="2">(1,307.82 × 0.42 − 495) e<sup>−0.05×4/12</sup> = <b class="pos">53.387</b></span></div>
  <div class="muted center-t">간편식: <span class="mk" data-hl="2">적정 선도환율 × 수취 달러 − 지급 원화</span> 를 할인</div>
</div>
<table class="t wide" data-from="3">
  <tr><th>시점</th><th>적정 선도환율</th><th>현금흐름</th><th>원화 현재가치</th></tr>
  <tr><td>4개월</td><td>1,307.82</td><td>0.42 $ ↔ 495</td><td>53.387</td></tr>
  <tr class="hr" data-hl="3"><td>10개월</td><td>1,304.55</td><td>0.42 $ ↔ 495</td><td>50.647</td></tr>
  <tr class="hr" data-hl="3"><td>16개월</td><td>1,301.30</td><td>0.42 $ ↔ 495</td><td>47.900</td></tr>
  <tr class="hr" data-hl="3"><td>22개월</td><td>1,298.05</td><td>14.42 $ ↔ 18,495</td><td>201.089</td></tr>
  <tr class="sum hr" data-from="4" data-hl="4"><td colspan="3">합계 (백만 원) ✔ 방법 ①과 일치</td><td class="pos"><b>353.022</b></td></tr>
</table>""", [
    ["마지막으로, 같은 통화 스왑을 일련의 통화 선도거래의 포트폴리오로 보는 방법입니다.",
     "이 기업은 4, 10, 16, 22개월을 인도일로 하는 달러 선도매입 계약을 맺은 것으로 볼 수 있습니다.",
     "예를 들어 4개월 시점에는 0.42백만 달러를 495백만 원에 사는 것이니, 적용 환율은 495 나누기 0.42, 즉 1,178.57원입니다."],
    ["현물환율 1,310원에 두 나라의 금리 차이를 반영하면, 4개월 후의 균형 선도환율은 1,307.82원입니다.",
     "적정 선도가격보다 낮은 1,178.57원에 달러를 사는 포지션이니, 그 차이에 0.42를 곱하고 할인한 53.387이 이 선도거래의 원화 현재가치입니다.",
     "간단히, 적정 선도환율 곱하기 수취 달러에서 지급 원화를 뺀 뒤 할인해도 같은 값이 나옵니다."],
    ["같은 방식으로 10개월 시점은 적정 선도환율 1,304.55원으로 현재가치 50.647, 16개월 시점은 1,301.30원으로 47.900입니다.",
     "마지막 22개월 시점에는 원금까지 교환되므로, 14.42백만 달러와 18,495백만 원으로 계산해서 201.089가 됩니다."],
    ["이 네 현재가치를 모두 더하면 353.022백만 원으로, 앞의 채권 방식과 같은 결과가 나옵니다.",
     "이자율 스왑에서와 마찬가지로, 두 관점이 같은 답을 준다는 것을 확인할 수 있습니다."],
])

# ---------------------------------------------------------------- 21. 정리
slide("핵심 정리", "113–129", "정리", f"""
<div class="summary">
  <div data-from="1" class="sbox" data-hl="1"><b>스왑</b> = 일련의 현금흐름 교환 = <b>선도거래들의 포트폴리오</b></div>
  <div data-from="2" class="sbox" data-hl="2"><b>이자율 스왑</b>: <span class="fix">고정</span> ⇄ <span class="flt">변동(SOFR)</span>, 명목원금 교환 X → 부채·자산의 성격 변환</div>
  <div data-from="3" class="sbox" data-hl="3"><b>비교우위 + 스왑</b> → 조달비용 절감 (이점 합계 = 금리 차이의 격차) · 은행: 딜러, <b>비대칭적 신용위험</b></div>
  <div data-from="4" class="sbox" data-hl="4"><b>가치평가</b>: FRA 포트폴리오 = 채권 교환 (V<sub>swap</sub> = V<sub>fb</sub> − V<sub>vb</sub>) · 변동금리 채권은 지급 직후 액면</div>
  <div data-from="5" class="sbox" data-hl="5"><b>통화 스왑</b>: 서로 다른 통화의 고정금리 교환, 원금 교환 O · 가치 = V<sub>d</sub>·S − V<sub>w</sub> = 통화 선도 포트폴리오</div>
</div>""", [
    ["오늘 배운 내용을 정리해 보겠습니다. 스왑은 일련의 현금흐름을 교환하는 거래이고, 선도거래들의 포트폴리오로 볼 수 있습니다."],
    ["이자율 스왑은 고정금리와 변동금리를 교환하며, 명목원금은 교환하지 않습니다. 이를 이용해 부채나 자산의 성격을 바꿀 수 있습니다."],
    ["비교우위가 있는 방식으로 차입한 뒤 스왑을 하면 조달비용을 줄일 수 있고, 그 이점의 합계는 금리 차이의 격차와 같습니다.",
     "은행은 딜러로서 수수료를 얻지만, 비대칭적 신용위험에 노출된다는 점도 기억하세요."],
    ["스왑의 가치는 선도금리계약의 포트폴리오로 보든, 두 채권의 교환으로 보든 같은 값이 나옵니다. 변동금리 채권은 이자 지급 직후 액면과 같다는 점이 핵심이었죠."],
    ["통화 스왑은 서로 다른 통화의 고정금리를 교환하고 원금도 교환합니다. 가치는 두 채권의 차이로도, 통화 선도거래의 포트폴리오로도 구할 수 있습니다.",
     "오늘 강의는 여기까지입니다. 수고 많으셨습니다!"],
])
