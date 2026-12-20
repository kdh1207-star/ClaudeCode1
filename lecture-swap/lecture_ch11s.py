"""제11장 요약판: 교수님 기준(전체 흐름 + 영단어) + 연습문제 11.1/11.6/11.4 최소 범위."""
from lecture_ch11 import TERMS, pdf
from extras import vocab_slides

CHAPTER = "제11장 블랙-숄즈 (요약판)"
WORDS = [("Black-Scholes", "블랙숄즈"), ("MC", "엠씨"), ("BS", "비에스")]
SLIDES = []


def slide(title, page, sect, body, steps, cls=""):
    SLIDES.append(dict(title=title, page=page, sect=sect, body=body, steps=steps, cls=cls))


ST = "S<sub>T</sub>"

# ================================================================== 0. cover
slide("", "", "", """
<div class="cover">
  <div class="cover-chap">CHAPTER 11 · 요약판</div>
  <div class="cover-title">블랙-숄즈 <span>핵심만</span></div>
  <div class="cover-sub">전체 흐름 · 계산 도구 3개 · 영단어</div>
  <ol class="toc">
    <li data-from="2" data-hl="2" class="mk">흐름 5단계</li>
    <li data-from="2" data-hl="2" class="mk">도구 3개 + 연습문제 11.1 · 11.6 · 11.4</li>
    <li data-from="2" data-hl="2" class="mk">영단어 (그리스 문자 중심)</li>
  </ol>
</div>""", [
    ["안녕하세요. 이번 영상은 제11장 블랙-숄즈 모형의 요약판입니다.",
     "교수님께서 블랙-숄즈 쪽은 완전히 이해하길 기대하지 않고, 전체적인 흐름과 영단어만 알아두라고 하셨다고 해서, 그 기준에 맞춰 꼭 필요한 것만 담았습니다."],
    ["순서는 세 가지입니다. 먼저 이 장의 흐름을 다섯 단계로 정리하고, 계산 문제에 필요한 도구 세 개로 연습문제를 풀고, 마지막으로 영단어를 외웁니다. 자세한 설명이 필요하면 앞서 만든 전체 강의를 참고하세요."],
], cls="cover-slide")

# ================================================================== 1. 공부 범위
slide("이 장의 공부 범위", "241–272", "공부 범위", """
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:20px">
  <div class="card sm ok bx" data-hl="1"><div class="kicker">외울 것</div>• 영단어 (특히 그리스 문자 5개)<br>• 계산 도구 3개</div>
  <div class="card sm bx" data-from="2" data-hl="2"><div class="kicker">흐름만 알 것</div>• 로그정규 → 위험중립 → BS<br>• 이항 · MC = 수치적 방법<br>• 그리스 문자 = 민감도</div>
  <div class="card sm warn" data-from="3"><div class="kicker">안 봐도 될 것</div>• 헐 공식 · d₁, d₂ 유도<br>• 그리스 문자 공식의 미분<br>• MC 세부 계산</div>
</div>
<div class="banner sm" data-from="4"><span class="mk" data-hl="4">계산 문제는 <b>11.1 · 11.6 · 11.4</b> — BS 공식 없이도 풀린다!</span></div>""", [
    ["먼저 공부 범위부터 정리하겠습니다. 외울 것은 두 가지입니다. 영단어, 특히 그리스 문자 다섯 개, 그리고 잠시 후 볼 계산 도구 세 개입니다."],
    ["흐름만 알면 되는 것은, 로그정규분포에서 위험중립을 거쳐 블랙-숄즈 공식이 나온다는 것, 이항 모형과 몬테칼로는 같은 값을 구하는 수치적 방법이라는 것, 그리고 그리스 문자는 각 변수에 대한 민감도라는 것입니다."],
    ["반대로 헐의 공식, d1과 d2의 유도, 그리스 문자 공식의 미분 과정, 몬테칼로의 세부 계산은 안 보셔도 됩니다."],
    ["좋은 소식은, 연습문제 11.1, 11.6, 11.4는 블랙-숄즈 공식을 몰라도 풀린다는 것입니다. 도구 세 개면 충분해요."],
])

# ================================================================== 2. 전체 흐름
steps_html = "".join(
    f'<div class="card sm bx" data-from="{i + 1}" data-hl="{i + 1}" style="text-align:center"><div class="kicker">STEP {i + 1}</div>{t}</div>'
    for i, t in enumerate([
        "<b>로그정규분포</b><br>주가에 로그를 취하면 정규분포",
        "<b>위험중립</b><br>μ를 <b>r</b>로 바꾼 분포",
        "<b>BS 공식</b><br>만기 수입의 기대값을 할인",
        "<b>수치적 방법</b><br>이항 · MC · 유한차분법",
        "<b>그리스 문자</b><br>Δ Γ Θ V P = 민감도",
    ]))
slide("전체 흐름 5단계", "241–269", "전체 흐름", f"""
<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:14px">{steps_html}</div>
<div class="note" data-from="5" style="margin-top:14px">한 문장 요약: <b>"주가는 로그정규분포를 따르고, 위험중립 세계(μ → r)에서 만기 수입의 기대값을 할인한 것이 BS 공식이며, 그 민감도가 그리스 문자다"</b></div>""", [
    ["이 장의 흐름은 다섯 단계입니다. 첫째, 주가에 로그를 취하면 정규분포를 따른다고 가정합니다. 이것을 로그정규분포라고 합니다."],
    ["둘째, 옵션의 가치를 구할 때는 제10장에서 배운 위험중립 세계를 가정합니다. 그러면 분포 식에서 기대수익률 뮤가 무위험 이자율 r로 바뀝니다."],
    ["셋째, 그 분포에서 만기 수입의 기대값을 구하고 무위험 이자율로 할인한 결과가 바로 블랙-숄즈 공식입니다."],
    ["넷째, 이항 모형이나 몬테칼로 시뮬레이션 같은 수치적 방법으로도 같은 값을 구할 수 있습니다. 공식이 없는 복잡한 옵션에 쓰죠."],
    ["다섯째, 블랙-숄즈 공식을 각 변수로 미분한 민감도들이 그리스 문자입니다.",
     "한 문장으로 요약하면, 주가는 로그정규분포를 따르고, 위험중립 세계에서 만기 수입의 기대값을 할인한 것이 블랙-숄즈 공식이며, 그 민감도가 그리스 문자다. 이 문장만 기억해도 흐름은 충분합니다."],
])

# ================================================================== 3. STEP 1 로그정규 (도구 1)
slide("STEP 1 · 로그정규분포 = 도구 ①", "241–246", "전체 흐름", f"""
<div class="grid2 g-val">
  <div class="stack">
    <div class="card bx" data-hl="1"><div class="kicker">도구 ① 주가 분포 한 줄</div>
      ln{ST}의 <b>평균</b> = lnS + (μ − 0.5σ²)T<br>ln{ST}의 <b>표준편차</b> = σ√T</div>
    <div class="card sm" data-from="2">95% 구간 = exp(평균 ± <b>1.96</b> × 표준편차)<br>예: S = 100, μ = 0.15, σ = 0.3, T = 0.5 → <b>[69.54, 159.72]</b></div>
    <div class="note" data-from="3" style="font-size:26px">로그정규분포: 0보다 큰 값만, 왼쪽으로 치우친 비대칭</div>
  </div>
  <div class="center" data-from="2">{pdf.svg()}</div>
</div>""", [
    ["이제 각 단계를 짧게 보면서 도구를 챙기겠습니다. 첫 번째 도구는 주가 분포 한 줄입니다.",
     "로그 에스 티의 평균은 로그 에스 더하기 뮤 빼기 0.5 시그마 제곱, 곱하기 T이고, 표준편차는 시그마 루트 T입니다. 이 두 줄만 외우세요."],
    ["이 도구로 95% 확률 구간을 구할 수 있습니다. 평균에서 1.96 곱하기 표준편차를 더하고 빼서, 지수함수를 취하면 됩니다.",
     "교재 예에서 주가 100, 뮤 0.15, 시그마 0.3, 6개월이면 69.54부터 159.72까지입니다."],
    ["그림처럼 로그정규분포는 0보다 큰 값에서만 정의되고 왼쪽으로 치우친 비대칭 모양이라, 구간도 평균을 중심으로 대칭이 아닙니다."],
])

# ================================================================== 4. STEP 2-3 위험중립 + 할인 (도구 2, 3)
slide("STEP 2 · 3 · 위험중립과 BS 공식 = 도구 ② ③", "247–254", "전체 흐름", """
<div class="grid2 tight">
  <div class="card bx" data-hl="1"><div class="kicker">도구 ② μ와 r 구분</div>
    <b>분포·구간</b>을 물으면 → <b>μ</b><br><b>가치·현재가치</b>를 물으면 → <b>r</b><br><span style="font-size:25px">가치 문제에 μ가 주어져도 함정!</span></div>
  <div class="card bx" data-from="2" data-hl="2"><div class="kicker">도구 ③ 가치 = 기대값 할인</div>
    가치 = e<sup>−rT</sup> × E*[만기 수입]<br><span style="font-size:25px">E* = r로 바꾼 분포에서의 기대값</span></div>
</div>
<div class="card center-t" data-from="3"><div class="kicker">BS 공식 — 형태만 알아두기</div>
  <span class="eq">c = SN(d<sub>1</sub>) − Ke<sup>−rT</sup>N(d<sub>2</sub>)</span><br>
  <span style="font-size:26px">= 콜 만기 수입의 (위험중립) 기대값을 할인한 결과 · N(d<sub>2</sub>) ≈ 만기에 행사될 확률</span></div>""", [
    ["두 번째 도구는 뮤와 r의 구분입니다. 이 장의 시험 함정이 바로 여기에 있습니다.",
     "실제 주가의 분포나 구간을 물으면 뮤를 쓰고, 옵션이나 파생상품의 가치를 물으면 뮤 자리에 r을 넣습니다. 가치 문제에 뮤가 주어져 있어도 함정이니 쓰지 마세요."],
    ["세 번째 도구는 가치는 기대값을 할인한 것이라는 원리입니다. 제10장의 위험중립 가치평가 그대로죠.",
     "r로 바꾼 분포에서 만기 수입의 기대값을 구하고, 이의 마이너스 알 티 승을 곱하면 끝입니다."],
    ["이 원리를 콜옵션에 적용한 결과가 블랙-숄즈 공식입니다. 에스 N d1 빼기 케이 이의 마이너스 알 티 승 N d2. 형태만 알아두시면 됩니다.",
     "의미를 한 줄로 말하면, 콜의 만기 수입의 위험중립 기대값을 할인한 결과이고, N d2는 위험중립 세계에서 만기에 행사될 확률입니다."],
])

# ================================================================== 5. STEP 4 · 5
slide("STEP 4 · 5 · 수치적 방법과 그리스 문자 (개념만)", "255–269", "전체 흐름", """
<div class="card sm bx" data-hl="1"><b>수치적 방법(numerical method)</b>: 공식이 없을 때 반복 계산으로 → ① 이항 (n ↑ → BS 가격) ② 몬테칼로(MC) ③ 유한차분법</div>
<table class="t sm" data-from="2" style="font-size:28px">
  <tr><th>이름</th><th>무엇에 대한 민감도</th><th>콜</th><th>풋</th></tr>
  <tr class="hr" data-hl="2"><td>Δ 델타 (Delta)</td><td>주가 S</td><td class="pos">+</td><td class="neg">−</td></tr>
  <tr class="hr" data-hl="3"><td>Γ 감마 (Gamma)</td><td>델타의 변화 (S의 2차)</td><td colspan="2">+ (콜 = 풋)</td></tr>
  <tr class="hr" data-hl="4"><td>Θ 쎄타 (Theta)</td><td>시간의 경과 (−∂/∂T)</td><td colspan="2">보통 − (시간이 흐르면 가치 ↓)</td></tr>
  <tr class="hr" data-hl="5"><td>V 베가 (Vega)</td><td>변동성 σ</td><td colspan="2">+ (콜 = 풋)</td></tr>
  <tr class="hr" data-hl="6"><td>P 로 (Rho)</td><td>이자율 r</td><td class="pos">+</td><td class="neg">−</td></tr>
</table>""", [
    ["네 번째 단계, 수치적 방법입니다. 공식으로 풀 수 없는 옵션은 반복 계산으로 값을 구하는데, 대표적으로 이항 모형, 몬테칼로 시뮬레이션, 유한차분법이 있습니다. 이항 모형은 단계를 늘리면 블랙-숄즈 가격에 수렴합니다."],
    ["다섯 번째, 그리스 문자입니다. 공식은 외우지 말고, 이름과 무엇에 대한 민감도인지, 부호만 알아두세요.",
     "델타는 주가에 대한 민감도입니다. 주가가 오르면 콜은 오르고 풋은 내리니, 콜은 플러스, 풋은 마이너스입니다."],
    ["감마는 델타 자체의 변화, 즉 주가에 대한 2차 민감도입니다. 콜과 풋이 같고 플러스입니다."],
    ["쎄타는 시간의 경과에 대한 민감도입니다. 남은 만기 T가 줄어드는 방향이라 마이너스 T에 대한 미분이고, 보통 시간이 흐르면 옵션 가치가 줄어들어 마이너스입니다."],
    ["베가는 변동성에 대한 민감도입니다. 변동성이 커지면 콜과 풋 모두 오르니 플러스이고, 콜과 풋이 같습니다."],
    ["로는 이자율에 대한 민감도입니다. 이자율이 오르면 콜은 오르고 풋은 내리니, 콜은 플러스, 풋은 마이너스입니다. 제8장의 표 8.1과 같은 방향이죠."],
])

# ================================================================== 6. 도구 3개 정리
slide("계산 도구 3개 — 이것만 외우면 된다", "", "도구 정리", f"""
<div class="calc">
  <div class="row"><span class="lab">도구 ①</span><span class="eq s bx" data-hl="1">ln{ST}: 평균 lnS + (μ − 0.5σ²)T, 표준편차 σ√T</span></div>
  <div class="row" data-from="2"><span class="lab">도구 ②</span><span class="eq s bx" data-hl="2">분포를 물으면 μ, 가치를 물으면 <b>r</b></span></div>
  <div class="row" data-from="3"><span class="lab">도구 ③</span><span class="eq s bx" data-hl="3">가치 = e<sup>−rT</sup> × 기대값</span></div>
</div>
<div class="card sm ok" data-from="4">보조 공식 2개: <b>95% 구간 = exp(평균 ± 1.96 × 표준편차)</b> · <b>E(X²) = 분산 + 평균²</b></div>""", [
    ["도구 세 개를 다시 정리하겠습니다. 도구 1, 로그 에스 티의 평균은 로그 에스 더하기 뮤 빼기 0.5 시그마 제곱 곱하기 T, 표준편차는 시그마 루트 T."],
    ["도구 2, 분포를 물으면 뮤, 가치를 물으면 r."],
    ["도구 3, 가치는 이의 마이너스 알 티 승 곱하기 기대값."],
    ["여기에 보조 공식 두 개, 95% 구간은 지수 평균 플러스 마이너스 1.96 곱하기 표준편차, 그리고 제곱의 기대값은 분산 더하기 평균 제곱. 이것으로 세 문제를 풀어 보겠습니다."],
])

# ================================================================== 7. 11.1
slide("연습문제 11.1 (도구 ① + ②) — 최우선", "270", "연습문제", f"""
<div class="card sm">S = 40, μ = 0.12, σ = 0.25, T = 0.5 · 반년 후 주가의 95% 구간은? → <b>분포 문제 → μ</b></div>
<div class="calc">
  <div class="row" data-from="1"><span class="lab">평균</span><span class="eq s bx" data-hl="1">ln40 + (0.12 − 0.5 × 0.0625) × 0.5 = <b>3.7333</b></span></div>
  <div class="row" data-from="2"><span class="lab">표준편차</span><span class="eq s bx" data-hl="2">0.25 × √0.5 = <b>0.1768</b></span></div>
  <div class="row total" data-from="3"><span class="lab">95% 구간</span><span class="eq s bx" data-hl="3">exp(3.7333 ± 1.96 × 0.1768) = <b>[29.57, 59.13]</b></span></div>
</div>""", [
    ["첫 번째, 연습문제 11.1입니다. 교재 필기에 시험 유사 문제가 나올 수 있다고 되어 있으니 가장 먼저 챙기세요.",
     "주가 40, 뮤 0.12, 시그마 0.25, 반년 후 주가의 95% 구간을 묻습니다. 분포를 묻는 문제니까 도구 2에 따라 뮤를 그대로 씁니다."],
    ["도구 1로 평균을 구합니다. 로그 40 더하기 0.12 빼기 0.5 곱하기 0.0625, 곱하기 0.5, 3.7333입니다."],
    ["표준편차는 0.25 곱하기 루트 0.5, 0.1768입니다."],
    ["보조 공식대로 3.7333 플러스 마이너스 1.96 곱하기 0.1768에 지수를 취하면, 29.57부터 59.13까지가 답입니다."],
])

# ================================================================== 8. 11.6
slide("연습문제 11.6 (도구 ① ② ③)", "272", "연습문제", f"""
<div class="card sm">S = 100, μ = 0.12, σ = 0.2, r = 10%, 만기 1년 · 수입 (lnS₁)²의 현재가치는? → <b>가치 문제 → r</b></div>
<div class="calc">
  <div class="row" data-from="1"><span class="lab">평균 (r 사용)</span><span class="eq s bx" data-hl="1">ln100 + (0.10 − 0.5 × 0.04) × 1 = <b>4.6852</b>, 분산 = 0.04</span></div>
  <div class="row" data-from="2"><span class="lab">기대값</span><span class="eq s bx" data-hl="2">E[(lnS₁)²] = 분산 + 평균² = 0.04 + 4.6852² = <b>21.9908</b></span></div>
  <div class="row total" data-from="3"><span class="lab">할인</span><span class="eq s bx" data-hl="3">e<sup>−0.1</sup> × 21.9908 = <b>19.898</b></span></div>
</div>
<div class="note" data-from="3" style="font-size:26px">μ = 0.12는 함정 — 쓰지 않는다</div>""", [
    ["두 번째, 11.6번입니다. 만기에 로그 에스 1의 제곱을 주는 파생상품의 현재가치를 묻습니다. 가치 문제니까 뮤 대신 r을 씁니다. 뮤 0.12는 함정이에요."],
    ["도구 1에 r을 넣으면 로그 에스 1의 평균은 로그 100 더하기 0.1 빼기 0.02, 4.6852이고, 분산은 0.2 제곱, 0.04입니다."],
    ["보조 공식으로 제곱의 기대값은 분산 더하기 평균 제곱, 0.04 더하기 4.6852의 제곱, 21.9908입니다."],
    ["도구 3으로 할인하면 이의 마이너스 0.1 승 곱하기 21.9908, 약 19.898이 답입니다."],
])

# ================================================================== 9. 11.4
slide("연습문제 11.4 (도구 ② ③ + 주어진 공식)", "271", "연습문제", f"""
<div class="card sm">S = 20, μ = 0.15, σ = 0.4, r = 5%, T = 2 · 수입 ({ST} − 10)²의 현재가치는? → <b>가치 → r</b></div>
<div class="calc">
  <div class="row" data-from="1"><span class="lab">문제에 주어짐</span><span class="eq s">E = Se<sup>μT</sup>, var = S²e<sup>2μT</sup>(e<sup>σ²T</sup> − 1) → <b>μ를 r로!</b></span></div>
  <div class="row" data-from="2"><span class="lab">전개</span><span class="eq s bx" data-hl="2">E[({ST} − 10)²] = E({ST}²) − 20E({ST}) + 100</span></div>
  <div class="row" data-from="3"><span class="lab">E({ST})</span><span class="eq s">20e<sup>0.1</sup> = <b>22.103</b></span></div>
  <div class="row" data-from="3"><span class="lab">E({ST}²)</span><span class="eq s bx" data-hl="3">분산 + 평균² = 400e<sup>0.2</sup>(e<sup>0.32</sup> − 1) + 22.103² = <b>672.81</b></span></div>
  <div class="row total" data-from="4"><span class="lab">할인</span><span class="eq s bx" data-hl="4">e<sup>−0.1</sup>(672.81 − 442.07 + 100) = <b>299.27</b></span></div>
</div>""", [
    ["세 번째, 11.4번입니다. 만기에 에스 티 빼기 10의 제곱을 주는 파생상품의 현재가치입니다. 가치 문제니까 역시 r을 씁니다."],
    ["주가의 기대값과 분산 공식은 문제에 주어집니다. 다만 뮤로 쓰여 있으니, 도구 2에 따라 뮤를 r로 바꿔 넣는 것이 핵심입니다."],
    ["수입을 전개하면 에스 티 제곱의 기대값 빼기 20 곱하기 에스 티의 기대값 더하기 100입니다."],
    ["에스 티의 기대값은 20 이의 0.1 승, 22.103이고, 에스 티 제곱의 기대값은 분산 더하기 평균 제곱으로 672.81입니다."],
    ["그래서 기대 수입은 672.81 빼기 442.07 더하기 100이고, 도구 3으로 할인하면 약 299.27이 답입니다."],
])

# ================================================================== 10. 11.5
slide("연습문제 11.5 — 교수님 설명 후 판단", "271–272", "연습문제", """
<div class="card sm">디지털 옵션: 만기 주가가 100 이상이면 30 지급 (S = 80, σ = 0.4, r = 5%)</div>
<div class="grid2 tight">
  <div class="card sm bx" data-from="1" data-hl="1">같은 틀: 가치 = e<sup>−rT</sup> × <b>30 × (행사될 확률)</b><br>행사될 확률 = N(d<sub>2</sub>) → 답 <b>약 7.517</b></div>
  <div class="card sm warn" data-from="2">확률을 정규분포로 바꾸는 계산이 추가로 필요<br>→ 수업에서 비중을 확인하고 결정</div>
</div>""", [
    ["마지막으로 11.5번은 교수님이 설명하신다고 하셨으니 짧게만 보겠습니다. 만기 주가가 100 이상이면 30을 주는 디지털 옵션입니다.",
     "틀은 똑같습니다. 가치는 이의 마이너스 알 티 승 곱하기 30 곱하기 행사될 확률이고, 그 확률이 N d2라서 답은 약 7.517입니다."],
    ["다만 확률을 표준정규분포로 바꾸는 계산이 하나 더 들어가서 세 문제보다 어렵습니다. 수업에서 비중을 확인한 뒤에 공부할지 결정하시면 됩니다."],
])

# ================================================================== 11. 그리스 문자 영단어 집중
greek_rows = "".join(
    f'<tr class="hr" data-hl="{i + 1}"><td style="font-size:34px"><b>{e}</b></td><td>{k}</td><td>{m}</td></tr>'
    for i, (e, k, m) in enumerate([
        ("Delta (Δ)", "델타", "주가 S에 대한 민감도"),
        ("Gamma (Γ)", "감마", "델타의 변화율"),
        ("Theta (Θ)", "쎄타", "시간 경과에 대한 민감도"),
        ("Vega (V)", "베가", "변동성 σ에 대한 민감도"),
        ("Rho (P)", "로", "이자율 r에 대한 민감도"),
    ]))
slide("영단어 ① 그리스 문자 (Greeks) 집중", "260–269", "영단어", f"""
<table class="t">
  <tr><th>English</th><th>우리말</th><th>의미</th></tr>{greek_rows}
</table>
<div class="note" data-from="6">묶어서: <b>Greek letters / Greeks</b> = 그리스 문자들 · 이들은 BS 공식의 <b>derivatives(도함수들)</b> → <b>dynamic behavior(동태적 행태)</b></div>""", [
    ["이제 영단어입니다. 교수님이 영단어를 알아두라고 하셨으니 가장 중요한 그리스 문자부터 집중해서 보겠습니다.",
     "델타, 영어로 델타. 주가에 대한 민감도입니다."],
    ["감마, 영어로 감마. 델타의 변화율입니다."],
    ["쎄타, 영어로 쎄타. 시간 경과에 대한 민감도입니다."],
    ["베가, 영어로 베가. 변동성에 대한 민감도입니다. 그리스 문자가 아닌데도 그리스 문자들에 포함된다는 점이 특이하죠."],
    ["로, 영어로 로. 이자율에 대한 민감도입니다."],
    ["이들을 통틀어 그릭 레터즈, 또는 그릭스라고 부르고, 블랙-숄즈 공식의 데리버티브즈, 즉 도함수들로서 파생상품의 다이내믹 비헤이비어, 동태적 행태를 보여줍니다."],
])

# ================================================================== 12. 흐름별 핵심 영단어
groups = [
    ("분포", "lognormal distribution · normal distribution · probability distribution · parameter · stock price volatility · expected return · stochastic process"),
    ("평가", "risk-neutral valuation · Black-Scholes Model · Hull's formula · cumulative distribution function (cdf) · probability density function (pdf)"),
    ("방법", "numerical method · Monte Carlo simulation · random number generator · converge · path-dependent"),
    ("민감도", "Greeks · Delta · Gamma · Theta · Vega · Rho · derivatives · static analysis · dynamic behavior"),
]
grp_html = "".join(f'<div class="card sm bx" data-from="{i + 1}" data-hl="{i + 1}"><div class="kicker">STEP별 · {g}</div>{w}</div>' for i, (g, w) in enumerate(groups))
slide("영단어 ② 흐름별로 묶어서 외우기", "241–269", "영단어", f"""
<div class="stack" style="font-size:28px">{grp_html}</div>""", [
    ["나머지 영단어는 흐름별로 묶으면 외우기 쉽습니다. 분포 단계에서는 로그노멀 디스트리뷰션, 로그정규분포. 노멀 디스트리뷰션, 정규분포. 파라미터, 모수. 스톡 프라이스 볼러틸리티, 주가 변동성. 익스펙티드 리턴, 기대수익률. 스토캐스틱 프로세스, 확률과정입니다."],
    ["평가 단계에서는 리스크 뉴트럴 밸류에이션, 위험중립 가치평가. 블랙숄즈 모델. 헐스 포뮬러, 헐의 공식. 큐뮬러티브 디스트리뷰션 펑션, 누적분포함수. 프라버빌리티 덴서티 펑션, 확률밀도함수입니다."],
    ["방법 단계에서는 뉴메리컬 메서드, 수치적 방법. 몬테칼로 시뮬레이션. 랜덤 넘버 제너레이터, 난수발생기. 컨버지, 수렴하다. 패스 디펜던트, 과정의존적입니다."],
    ["민감도 단계에서는 앞에서 본 그릭스 다섯 개와, 데리버티브즈, 도함수들. 스태틱 어낼리시스, 정태분석. 다이내믹 비헤이비어, 동태적 행태입니다."],
])

# ================================================================== 13. 영단어 전체표
vocab_slides(slide, TERMS, "241–269", per_slide=11,
             intro="이제 교재에 나온 영단어 전체를 표로 한 번 더 훑겠습니다.")

# ================================================================== 14. 퀴즈
quiz = [("로그정규분포", "lognormal distribution"), ("위험중립 가치평가", "risk-neutral valuation"),
        ("과정의존적", "path-dependent"), ("수치적 방법", "numerical method"),
        ("변동성에 대한 민감도", "Vega"), ("시간 경과에 대한 민감도", "Theta")]
qrows = "".join(f'<tr class="hr" data-hl="{2 * i + 1} {2 * i + 2}"><td>{k}</td><td><span data-from="{2 * i + 2}"><b>{e}</b></span></td></tr>'
                for i, (k, e) in enumerate(quiz))
slide("영단어 퀴즈: 우리말 → 영어", "", "영단어", f"""
<table class="t" style="font-size:34px"><tr><th>우리말</th><th>English</th></tr>{qrows}</table>""",
      sum([[[f"{k}, 영어로는?"], [f"정답은 {s}입니다."]] for (k, _), s in zip(quiz, [
          "로그노멀 디스트리뷰션", "리스크 뉴트럴 밸류에이션", "패스 디펜던트", "뉴메리컬 메서드", "베가", "쎄타"])], []))

# ================================================================== 15. 정리
slide("요약판 정리", "", "정리", """
<div class="summary">
  <div data-from="1" class="sbox" data-hl="1"><b>흐름</b>: 로그정규 → 위험중립(μ → r) → 기대값 할인 = BS → 이항·MC → 그리스 문자</div>
  <div data-from="2" class="sbox" data-hl="2"><b>도구</b>: ① 평균 lnS + (μ − 0.5σ²)T, 표준편차 σ√T ② 분포 μ / 가치 r ③ 가치 = e<sup>−rT</sup> × 기대값</div>
  <div data-from="3" class="sbox" data-hl="3"><b>연습문제</b>: 11.1 [29.57, 59.13] · 11.6 19.898 · 11.4 299.27 (11.5는 수업 후)</div>
  <div data-from="4" class="sbox" data-hl="4"><b>영단어</b>: Delta · Gamma · Theta · Vega · Rho + 흐름별 묶음</div>
</div>""", [
    ["정리하겠습니다. 흐름은 로그정규분포, 위험중립, 기대값 할인으로 얻은 블랙-숄즈 공식, 수치적 방법, 그리고 그리스 문자 순서입니다."],
    ["계산 도구는 세 개, 주가 분포 한 줄, 분포는 뮤 가치는 r, 가치는 기대값 할인입니다."],
    ["연습문제 답은 11.1이 29.57부터 59.13, 11.6이 19.898, 11.4가 299.27입니다."],
    ["그리고 영단어는 그리스 문자 다섯 개를 중심으로 흐름별로 묶어서 외우세요. 요약판은 여기까지입니다. 수고 많으셨습니다!"],
])
