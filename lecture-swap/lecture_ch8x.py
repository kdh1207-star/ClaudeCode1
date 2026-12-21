"""제8장 연습문제 8.1–8.4 풀이 영상 (교재 194쪽)."""
from svgkit import Chart, sub

CHAPTER = "제8장 연습문제 풀이"
WORDS = []
SLIDES = []


def slide(title, page, sect, body, steps, cls=""):
    SLIDES.append(dict(title=title, page=page, sect=sect, body=body, steps=steps, cls=cls))


ST, Sτ = "S<sub>T</sub>", "S<sub>τ</sub>"
pE, pA, cA = "p<sub>E</sub>", "p<sub>A</sub>", "c<sub>A</sub>"
K1, K2, K3 = "K<sub>1</sub>", "K<sub>2</sub>", "K<sub>3</sub>"
KE = "Ke<sup>−rT</sup>"
SK1, SK2, SK3 = sub("K", "1"), sub("K", "2"), sub("K", "3")

# ================================================================== 0. cover
slide("", "", "", """
<div class="cover">
  <div class="cover-chap">CHAPTER 08 · 연습문제</div>
  <div class="cover-title">8.1 – 8.4 풀이 <span>Proofs</span></div>
  <div class="cover-sub">증명 4단계 틀 하나로 네 문제 모두</div>
  <ol class="toc">
    <li data-from="2" data-hl="2" class="mk">공통 틀: 4단계</li>
    <li data-from="2" data-hl="2" class="mk">8.1 풋의 하한 (+ 풋-콜 등가식 풀이)</li>
    <li data-from="2" data-hl="2" class="mk">8.2 · 8.3 미국형 (조기행사 처리)</li>
    <li data-from="2" data-hl="2" class="mk">8.4 볼록성 λ = 0.25</li>
  </ol>
</div>""", [
    ["안녕하세요. 이번 영상에서는 제8장 연습문제 8.1부터 8.4까지의 풀이 과정을 차근차근 보겠습니다.",
     "네 문제 모두 부등식을 증명하라는 문제인데, 하나의 틀로 모두 풀 수 있습니다."],
    ["먼저 공통 틀을 정리하고, 8.1은 표와 그래프까지 그려서 풀고, 필기하신 풋-콜 등가식을 이용한 풀이도 함께 보겠습니다. 이어서 조기행사를 다뤄야 하는 미국형 문제 8.2와 8.3, 마지막으로 볼록성 문제 8.4를 풉니다."],
], cls="cover-slide")

# ================================================================== 1. 4단계 틀
slide("공통 틀: 증명 4단계", "170", "공통 틀", """
<div class="note top">목표: <b>A ≥ B</b>를 증명</div>
<div class="calc">
  <div class="row"><span class="lab">[1] 반대 가정</span><span class="eq s bx" data-hl="1"><b>B &gt; A</b>가 시장에서 관찰된다고 가정</span></div>
  <div class="row" data-from="2"><span class="lab">[2] 포지션</span><span class="eq s bx" data-hl="2">비싼 B 쪽 <b>매도(+)</b>, 싼 A 쪽 <b>매입(−)</b> → 오늘 CF = B − A <b>&gt; 0</b></span></div>
  <div class="row" data-from="3"><span class="lab">[3] 만기 수입</span><span class="eq s bx" data-hl="3">S<sub>T</sub> 구간별 수입표 → 어떤 경우에도 <b>≥ 0</b></span></div>
  <div class="row total" data-from="4"><span class="lab">[4] 결론</span><span class="eq s bx" data-hl="4">오늘 +, 만기 ≥ 0 → 차익거래 → 균형에서는 <b>A ≥ B</b></span></div>
</div>
<div class="grid2 tight" data-from="5">
  <div class="card sm bx" data-hl="5"><b>미국형</b>이면 [3]에 추가: 내가 <b>발행한</b> 옵션이 임의의 시점 <b>τ</b>에 행사되면 → 나머지 포지션을 모두 정리 → CF<sub>τ</sub> ≥ 0</div>
  <div class="card sm" data-from="6"><b>포지션 번역표</b>: +S = 주식 공매 · −S = 주식 매입<br>−{0} = 무위험 예금 · +{0} = 무위험 차입</div>
</div>""".format(KE), [
    ["먼저 공통 틀입니다. A가 B보다 크거나 같다는 것을 증명하고 싶다면, 첫 단계로 그 반대, 즉 B가 A보다 크다는 관계가 시장에서 관찰된다고 가정합니다."],
    ["둘째, 비싼 B 쪽은 팔고, 싼 A 쪽은 삽니다. 그러면 오늘의 현금흐름은 B 빼기 A로 플러스가 됩니다."],
    ["셋째, 만기 주가를 구간별로 나눠 수입표를 만들고, 어떤 경우에도 수입이 0 이상임을 보입니다."],
    ["넷째, 오늘 플러스를 얻고 만기에도 손실이 없으니 차익거래가 발생했다고 지적하고, 균형에서는 A가 B 이상이어야 한다고 결론짓습니다."],
    ["미국형 옵션이 들어가면 한 단계가 추가됩니다. 내가 발행한 옵션을 상대방이 임의의 시점 타우에 행사할 수 있으니, 그때 나머지 포지션을 모두 정리해도 현금흐름이 0 이상임을 보여야 합니다."],
    ["그리고 둘째 단계에서 포지션을 정할 때는 이 번역표를 쓰면 편합니다. 플러스 S는 주식 공매, 마이너스 S는 주식 매입, 마이너스 케이 이의 마이너스 알티 승은 무위험 예금, 플러스면 무위험 차입입니다."],
])

# ================================================================== 2. 8.1 포지션
slide("8.1 풀이 ①: 반대 가정과 포지션 구성", "194", "8.1", f"""
<div class="card sm">증명: <b>{pE} ≥ {KE} − S</b> &nbsp;(만기 수입을 그래프와 표로)</div>
<div class="calc">
  <div class="row" data-from="1"><span class="lab">[1] 반대 가정</span><span class="eq s bx" data-hl="1">{pE} &lt; {KE} − S</span></div>
  <div class="row" data-from="2"><span class="lab">[2] 오늘 CF</span><span class="eq s bx" data-hl="2">큰 쪽 − 작은 쪽 = <b>{KE} − S − {pE} &gt; 0</b></span></div>
</div>
<table class="t" data-from="3" style="font-size:30px">
  <tr><th>오늘 CF</th><th>포지션</th></tr>
  <tr class="hr" data-hl="3"><td>+{KE}</td><td>무위험 자산 <b>차입</b></td></tr>
  <tr class="hr" data-hl="4"><td>−S</td><td>주식 <b>매입</b></td></tr>
  <tr class="hr" data-hl="5"><td>−{pE}</td><td>풋 <b>매입</b></td></tr>
</table>""", [
    ["8.1번입니다. 유럽형 풋의 가치가 케이 이의 마이너스 알티 승 빼기 에스 이상임을 증명하고, 만기 수입을 그래프와 표로 나타내라는 문제입니다."],
    ["첫 단계, 반대를 가정합니다. 풋의 가격이 케이 이의 마이너스 알티 승 빼기 에스보다 작게 관찰되었다고 합시다."],
    ["둘째 단계, 큰 쪽에서 작은 쪽을 빼서 오늘의 현금흐름을 적습니다. 케이 이의 마이너스 알티 승 빼기 에스 빼기 피 이, 가정에 의해 플러스죠.",
     "이제 이 세 항을 만드는 포지션을 번역표로 하나씩 찾습니다."],
    ["플러스 케이 이의 마이너스 알티 승은 그만큼을 무위험으로 빌리는 것입니다."],
    ["마이너스 S는 주식을 사는 것입니다."],
    ["마이너스 피 이는 풋을 사는 것입니다. 정리하면 차입, 주식 매입, 풋 매입입니다."],
])

# ================================================================== 3. 8.1 표 + 그래프
g = Chart(820, 400, (0, 100), (-60, 60), ylabel="수입")
g.line([(0, 0), (100, 100)], "fix", 4, dash=True, clip=True).line([(0, -50), (100, -50)], "gray", 4, dash=True).line([(0, 50), (50, 0), (100, 0)], "green", 4, dash=True)
g.line([(0, 0), (50, 0), (100, 50)], "red", 8, data_from="2", data_hl="2")
g.label(50, 0, "K", "ink", 28, dy=34).label(80, 55, "주식", "fix", 24, dx=-30).label(85, -50, "차입 상환 −K", "gray", 24, dy=-12).label(15, 38, "풋", "green", 24)
g.label(85, 35, "합계", "red", 26, dx=20, data_from="2")
slide("8.1 풀이 ②: 만기 수입표와 그래프", "194", "8.1", f"""
<div class="grid2 g-val">
  <table class="t" style="font-size:28px">
    <tr><th>포지션</th><th>{ST} ≤ K</th><th>K &lt; {ST}</th></tr>
    <tr><td>차입금 상환</td><td>−K</td><td>−K</td></tr>
    <tr><td>주식</td><td>{ST}</td><td>{ST}</td></tr>
    <tr><td>풋</td><td>K − {ST}</td><td>0</td></tr>
    <tr class="sum hr" data-hl="1"><td>합계</td><td><b>0</b></td><td><b>{ST} − K &gt; 0</b></td></tr>
  </table>
  <div class="center">{g.svg()}</div>
</div>
<div class="card sm ok bx" data-from="3" data-hl="3">[4] 오늘 CF &gt; 0, 만기 수입 ≥ 0 → 차익거래 → 균형에서는 <b>{pE} ≥ {KE} − S</b> ∎</div>""", [
    ["셋째 단계, 만기 수입표입니다. 차입금은 만기에 원리금 K를 갚아야 하니 어느 경우든 마이너스 K, 주식은 에스 티입니다.",
     "풋은 주가가 K 이하면 케이 빼기 에스 티, K보다 크면 0입니다.",
     "합계는 주가가 K 이하면 마이너스 K 더하기 에스 티 더하기 케이 빼기 에스 티로 정확히 0, K보다 크면 에스 티 빼기 케이로 플러스입니다."],
    ["그래프로 그리면 점선 세 개, 주식의 대각선, 차입 상환의 수평선, 풋의 꺾인 선을 더한 것이 빨간 선입니다. K까지는 0이고 그 이후 올라가죠. 즉 콜옵션의 수입 모양이고, 어디서도 0 아래로 내려가지 않습니다."],
    ["넷째 단계, 오늘 플러스의 현금을 얻고 만기에도 손실이 없으니 차익거래입니다. 따라서 균형에서는 풋의 가치가 케이 이의 마이너스 알티 승 빼기 에스 이상이어야 합니다. 증명 끝입니다."],
])

# ================================================================== 4. 8.1 필기 풀이
slide("8.1 다른 풀이: 필기하신 풋-콜 등가식 아이디어", "194", "8.1", f"""
<div class="grid2 tight">
  <div class="card bx" data-hl="1"><div class="kicker">포폴 A</div>풋 + 주식 = <b>{pE} + S</b><br><span style="font-size:26px">만기: max({ST}, K)</span></div>
  <div class="card bx" data-hl="1"><div class="kicker">포폴 B</div>콜 + 무위험 예금 = <b>c<sub>E</sub> + {KE}</b><br><span style="font-size:26px">만기: max({ST}, K)</span></div>
</div>
<div class="calc" data-from="2">
  <div class="row"><span class="lab">등가식</span><span class="eq s bx" data-hl="2">{pE} + S = c<sub>E</sub> + {KE}</span></div>
  <div class="row" data-from="3"><span class="lab">c<sub>E</sub> ≥ 0</span><span class="eq s bx" data-hl="3">{pE} + S ≥ {KE} &nbsp;→ &nbsp;<b>{pE} ≥ {KE} − S</b></span></div>
</div>
<div class="note" data-from="4" style="font-size:26px">한 줄 풀이로 좋지만, 문제가 <b>"만기 수입을 그래프와 표로"</b> 요구 → 답안에는 앞의 4단계 풀이를 쓰고 이건 검산·직관용으로</div>""", [
    ["교재에 필기하신 아이디어로도 풀 수 있습니다. 포트폴리오 A는 풋과 주식, 포트폴리오 B는 콜과 케이 이의 마이너스 알티 승 만큼의 무위험 예금입니다. 두 포트폴리오 모두 만기에 맥스 에스 티, 케이를 줍니다."],
    ["그래서 풋-콜 등가식, 피 이 더하기 에스는 씨 이 더하기 케이 이의 마이너스 알티 승이 성립합니다."],
    ["그런데 콜의 가치는 0 이상이니, 피 이 더하기 에스는 케이 이의 마이너스 알티 승 이상이고, 이항하면 바로 증명하려던 부등식이 나옵니다."],
    ["한 줄로 끝나는 멋진 풀이지만, 이 문제는 만기의 수입을 그래프와 표로 나타내라고 요구하고 있습니다. 그래서 답안에는 앞의 4단계 풀이를 쓰고, 이 방법은 검산이나 직관용으로 쓰는 것을 추천합니다."],
])

# ================================================================== 5. 8.2
slide("8.2 풀이: 미국형 풋의 행사가격 차이 상한", "194", "8.2", f"""
<div class="card sm">{K2} &gt; {K1}일 때 <b>{pA}({K2}) − {pA}({K1}) ≤ {K2} − {K1}</b></div>
<div class="calc">
  <div class="row" data-from="1"><span class="lab">[1]</span><span class="eq s bx" data-hl="1">{pA}({K2}) − {pA}({K1}) &gt; {K2} − {K1}</span></div>
  <div class="row" data-from="2"><span class="lab">[2]</span><span class="eq s bx" data-hl="2">{K2} 풋 <b>매도</b>(+) · {K1} 풋 <b>매입</b>(−) · ({K2} − {K1}) <b>무위험 예금</b>(−) → 오늘 &gt; 0</span></div>
  <div class="row" data-from="3"><span class="lab">[3] τ에 행사됨</span><span class="eq s bx" data-hl="3">−({K2} − {Sτ}) + [{K1} 풋 처분 ≥ {K1} − {Sτ}] + [예금 회수 &gt; {K2} − {K1}] <b>&gt; 0</b></span></div>
  <div class="row" data-from="4"><span class="lab">[3] 끝까지 안 됨</span><span class="eq s bx" data-hl="4">의무 소멸 + {K1} 풋 ≥ 0 + 예금 원리금 &gt; 0 → <b>&gt; 0</b></span></div>
  <div class="row total" data-from="5"><span class="lab">[4]</span><span class="eq s bx" data-hl="5">차익거래 → 균형에서는 <b>{pA}({K2}) − {pA}({K1}) ≤ {K2} − {K1}</b> ∎</span></div>
</div>""", [
    ["8.2번입니다. K 2가 K 1보다 클 때, 미국형 풋의 가격 차이가 행사가격 차이를 넘지 않음을 증명합니다.",
     "첫째, 반대를 가정합니다. 피 에이 케이 이 빼기 피 에이 케이 일이 케이 이 빼기 케이 일보다 크다고 합시다."],
    ["둘째, 오늘 현금흐름을 플러스로 만들려면 비싼 K 2 풋을 팔고, K 1 풋을 사고, 행사가격 차이만큼을 무위험 자산에 예금합니다. 오늘의 현금흐름은 가정에 의해 플러스입니다. 미국형이라 할인하지 않은 차이 자체를 예금한다는 점에 주의하세요."],
    ["셋째, 미국형이니 내가 판 K 2 풋이 임의의 시점 타우에 행사되는 경우를 먼저 봅니다. 행사당하면 케이 이 빼기 에스 타우를 내줘야 합니다.",
     "대신 보유한 K 1 풋을 팔거나 행사해서 처분하는데, 적어도 행사할 수 있으니 케이 일 빼기 에스 타우 이상을 받습니다. 그리고 예금을 회수하면 이자가 붙어 케이 이 빼기 케이 일보다 큽니다.",
     "모두 더하면 마이너스 케이 이 빼기 에스 타우, 더하기 케이 일 빼기 에스 타우, 더하기 케이 이 빼기 케이 일보다 크니, 0보다 큽니다."],
    ["끝까지 행사되지 않았다면 발행자의 의무는 사라지고, 보유한 K 1 풋은 0 이상, 예금은 원리금이 플러스입니다. 역시 0보다 큽니다."],
    ["넷째, 어떤 경우에도 손실이 없으니 차익거래가 발생했고, 균형에서는 증명하려던 부등식이 성립해야 합니다."],
])

# ================================================================== 6. 8.3
slide("8.3 풀이: 미국형 풋-콜 부등식 p<sub>A</sub> ≤ c<sub>A</sub> + K − S", "194", "8.3", f"""
<div class="calc">
  <div class="row" data-from="1"><span class="lab">[1]</span><span class="eq s bx" data-hl="1">{pA} &gt; {cA} + K − S &nbsp;→ 오늘 CF = {pA} − {cA} − K + S &gt; 0</span></div>
  <div class="row" data-from="2"><span class="lab">[2]</span><span class="eq s bx" data-hl="2">풋 <b>매도</b>(+{pA}) · 콜 <b>매입</b>(−{cA}) · <b>K 예금</b>(−K) · 주식 <b>공매</b>(+S)</span></div>
  <div class="row" data-from="3"><span class="lab">[3] τ에 풋 행사</span><span class="eq s bx" data-hl="3">K를 내고 주식을 받아 <b>공매 상환</b> · 예금 원리금 ≥ K로 지불 · 콜 처분 ≥ 0 → <b>≥ 0</b></span></div>
  <div class="row" data-from="4"><span class="lab">[3] 행사 안 됨</span><span class="eq s bx" data-hl="4">만기 {ST} ≥ K → <b>콜 행사</b>(K에 주식) → 공매 상환 · 예금 Ke<sup>rT</sup> − K <b>&gt; 0</b></span></div>
  <div class="row total" data-from="5"><span class="lab">[4]</span><span class="eq s bx" data-hl="5">차익거래 → 균형에서는 <b>{pA} ≤ {cA} + K − S</b> ∎ (배당 없음 전제)</span></div>
</div>""", [
    ["8.3번은 미국형 풋-콜 부등식의 뒷부분, 피 에이는 씨 에이 더하기 케이 빼기 에스 이하임을 증명하는 문제입니다. 배당은 없다고 전제합니다.",
     "첫째, 반대로 피 에이가 더 크다고 가정하면, 오늘 현금흐름 피 에이 빼기 씨 에이 빼기 케이 더하기 에스가 플러스입니다."],
    ["둘째, 번역하면 풋 매도, 콜 매입, K를 예금, 주식 공매입니다. 앞부분 부등식을 증명할 때와 반대 방향이고, 할인된 값이 아니라 K 자체를 예금한다는 점이 다릅니다."],
    ["셋째, 내가 판 풋이 타우에 행사되는 경우입니다. 상대방에게 K를 주고 주식을 받는데, 그 주식으로 공매를 갚으면 됩니다.",
     "K는 예금에서 꺼내면 되는데, 이자가 붙어 원리금이 K 이상이니 충분합니다. 남은 콜은 처분하면 0 이상이니, 전체 현금흐름은 0 이상입니다."],
    ["끝까지 풋이 행사되지 않았다면 만기 주가가 K 이상이라는 뜻입니다. 그러면 보유한 콜을 행사해서 K에 주식을 사서 공매를 갚습니다.",
     "예금은 K 이의 알티 승으로 불어나 있으니 K를 내고도 플러스가 남습니다."],
    ["넷째, 어떤 경우에도 손실이 없으니 차익거래가 발생했고, 균형에서는 피 에이가 씨 에이 더하기 케이 빼기 에스 이하여야 합니다."],
])

# ================================================================== 7. 8.4 설정
slide("8.4 풀이 ①: λ = 0.25 볼록성 — 설정", "194", "8.4", f"""
<div class="card sm">{K2} = 0.25{K1} + 0.75{K3} 일 때 <b>{pE}({K2}) ≤ 0.25{pE}({K1}) + 0.75{pE}({K3})</b> &nbsp;(유럽형, 표와 그래프)</div>
<div class="calc">
  <div class="row" data-from="1"><span class="lab">[1]</span><span class="eq s bx" data-hl="1">{pE}({K2}) &gt; 0.25{pE}({K1}) + 0.75{pE}({K3})</span></div>
  <div class="row" data-from="2"><span class="lab">[2]</span><span class="eq s bx" data-hl="2">{K2} 풋 <b>1개 매도</b> · {K1} 풋 <b>0.25개</b> · {K3} 풋 <b>0.75개 매입</b> → 오늘 &gt; 0</span></div>
</div>
<div class="note" data-from="3">감 잡기용 숫자: {K1} = 40, {K3} = 60 → {K2} = 0.25 × 40 + 0.75 × 60 = <b>55</b> (K<sub>2</sub>가 <b>K<sub>3</sub>에 가까움</b>)</div>""", [
    ["마지막 8.4번입니다. K 2가 0.25 케이 일 더하기 0.75 케이 삼일 때, 유럽형 풋의 볼록성 부등식을 증명하고 만기 수입을 표와 그래프로 나타내는 문제입니다."],
    ["첫째, 반대를 가정합니다. K 2 풋이 0.25 피 케이 일 더하기 0.75 피 케이 삼보다 비싸다고 합시다."],
    ["둘째, 비싼 K 2 풋을 1개 팔고, K 1 풋을 0.25개, K 3 풋을 0.75개 삽니다. 오늘 현금흐름은 플러스입니다."],
    ["감을 잡기 위해 숫자를 넣어 보겠습니다. K 1이 40, K 3가 60이면 K 2는 0.25 곱하기 40 더하기 0.75 곱하기 60, 55입니다. 람다가 작으니 K 2가 K 3 쪽에 가까이 있죠. 이 숫자로 그래프를 그려 보겠습니다."],
])

# ================================================================== 8. 8.4 표 + 그래프
h = Chart(820, 400, (20, 80), (-6, 10), ylabel="수입")
h.line([(20, 0), (40, 0), (55, 3.75), (60, 0), (80, 0)], "red", 8, data_hl="2")
h.label(40, 0, SK1, "ink", 26, dy=32).label(55, 0, SK2, "ink", 26, dy=32).label(60, 0, SK3, "ink", 26, dx=14, dy=32)
h.dot(55, 3.75).label(55, 3.75, "0.25(K₂ − K₁) = 3.75", "red", 22, dy=-16)
slide("8.4 풀이 ②: 만기 수입표와 그래프", "194", "8.4", f"""
<div class="grid2 g-val">
  <table class="t sm" style="font-size:24px">
    <tr><th>구간</th><th>{K1} 풋 ×0.25</th><th>{K2} 풋 ×(−1)</th><th>{K3} 풋 ×0.75</th><th>합계</th></tr>
    <tr class="hr" data-hl="1"><td>{ST} ≤ {K1}</td><td>0.25({K1} − {ST})</td><td>−({K2} − {ST})</td><td>0.75({K3} − {ST})</td><td><b>0</b></td></tr>
    <tr class="hr" data-hl="2"><td>{K1}~{K2}</td><td>0</td><td>−({K2} − {ST})</td><td>0.75({K3} − {ST})</td><td><b>0.25({ST} − {K1})</b></td></tr>
    <tr class="hr" data-hl="3"><td>{K2}~{K3}</td><td>0</td><td>0</td><td>0.75({K3} − {ST})</td><td><b>≥ 0</b></td></tr>
    <tr class="hr" data-hl="3"><td>{K3} &lt; {ST}</td><td>0</td><td>0</td><td>0</td><td><b>0</b></td></tr>
  </table>
  <div class="center">{h.svg()}</div>
</div>
<div class="card sm ok bx" data-from="4" data-hl="4">[4] 모든 구간 ≥ 0, 오늘 &gt; 0 → 차익거래 → <b>{pE}({K2}) ≤ 0.25{pE}({K1}) + 0.75{pE}({K3})</b> ∎ &nbsp;<span style="font-size:24px">(일반 λ면 = 풋은 K에 대해 볼록)</span></div>""", [
    ["셋째, 만기 수입표입니다. 핵심은 주가가 K 1 이하인 첫 구간입니다. 세 풋이 모두 행사되어 0.25 곱하기 케이 일 빼기 에스 티, 빼기 케이 이 빼기 에스 티, 더하기 0.75 곱하기 케이 삼 빼기 에스 티.",
     "에스 티 항은 0.25 빼기 1 더하기 0.75로 정확히 사라지고, 남는 건 0.25 케이 일 빼기 케이 이 더하기 0.75 케이 삼인데, K 2의 정의에 의해 이것도 0입니다."],
    ["K 1과 K 2 사이에서는 K 1 풋이 행사되지 않아, 합계가 0.25 곱하기 에스 티 빼기 케이 일로 플러스입니다. 그래프에서 올라가는 부분이죠."],
    ["K 2와 K 3 사이에서는 K 3 풋만 남아 0.75 곱하기 케이 삼 빼기 에스 티로 0 이상, K 3보다 크면 모두 0입니다.",
     "그래프는 K 2에서 꼭짓점이 있는 비대칭 피라미드입니다. 람다가 0.25라 꼭짓점이 오른쪽으로 치우쳐 있죠. 숫자 예시에서 꼭짓점 높이는 0.25 곱하기 15, 3.75입니다."],
    ["넷째, 모든 구간에서 0 이상이고 오늘은 플러스니 차익거래가 발생했고, 증명하려던 부등식이 성립해야 합니다.",
     "일반적인 람다로 증명하면, 바로 풋 프리미엄이 행사가격에 대해 볼록 함수라는 주장의 증명이 됩니다."],
])

# ================================================================== 9. 정리
slide("정리: 네 문제의 포지션 한눈에", "194", "정리", f"""
<table class="t" style="font-size:27px">
  <tr><th>문제</th><th>[2] 포지션</th><th>[3] 핵심</th></tr>
  <tr class="hr" data-hl="1"><td>8.1</td><td>{KE} 차입 · 주식 매입 · 풋 매입</td><td>합계 = 0 또는 {ST} − K (콜 모양)</td></tr>
  <tr class="hr" data-hl="2"><td>8.2</td><td>{K2} 풋 매도 · {K1} 풋 매입 · ({K2} − {K1}) 예금</td><td>τ 행사 시 −({K2} − {Sτ}) + ({K1} − {Sτ}) + ({K2} − {K1}) = 0 이상</td></tr>
  <tr class="hr" data-hl="3"><td>8.3</td><td>풋 매도 · 콜 매입 · K 예금 · 주식 공매</td><td>τ 행사 → K 내고 주식 받아 공매 상환 / 아니면 콜 행사</td></tr>
  <tr class="hr" data-hl="4"><td>8.4</td><td>{K2} 풋 1개 매도 · {K1} 0.25개 · {K3} 0.75개 매입</td><td>첫 구간 합계 0 (K₂ 정의), 피라미드</td></tr>
</table>
<div class="note" data-from="5">유럽형(8.1, 8.4)은 <b>할인된</b> 금액 · 미국형(8.2, 8.3)은 <b>할인 없는</b> 금액을 예금하고 τ 행사를 확인</div>""", [
    ["네 문제를 정리하겠습니다. 8.1은 차입, 주식 매입, 풋 매입으로, 만기 합계가 콜 모양입니다."],
    ["8.2는 K 2 풋 매도, K 1 풋 매입, 행사가격 차이만큼 예금이고, 타우에 행사되어도 합계가 0 이상입니다."],
    ["8.3은 풋 매도, 콜 매입, K 예금, 주식 공매이고, 풋이 행사되면 받은 주식으로 공매를 갚고, 아니면 콜을 행사합니다."],
    ["8.4는 K 2 풋 1개 매도, K 1 0.25개, K 3 0.75개 매입이고, 첫 구간 합계가 K 2의 정의에 의해 0이 되는 것이 핵심입니다."],
    ["마지막 팁으로, 유럽형 문제는 할인된 금액을, 미국형 문제는 할인하지 않은 금액을 예금하고, 미국형은 반드시 타우 시점의 조기행사를 확인한다는 것을 기억하세요. 수고 많으셨습니다!"],
])
