const test = require('node:test');
const assert = require('node:assert/strict');
const L = require('../js/logic.js');

test('기간: 시작일 기준으로 기간을 계산한다', () => {
  assert.deepEqual(L.getPeriod('2026-09-29', 25), { start: '2026-09-25', end: '2026-10-24', key: '2026-09-25' });
  assert.deepEqual(L.getPeriod('2026-09-10', 25), { start: '2026-08-25', end: '2026-09-24', key: '2026-08-25' });
  assert.deepEqual(L.getPeriod('2026-09-10', 1), { start: '2026-09-01', end: '2026-09-30', key: '2026-09-01' });
});

test('기간: 없는 날짜(31일)는 말일로 맞춘다', () => {
  assert.deepEqual(L.getPeriod('2026-02-28', 31), { start: '2026-02-28', end: '2026-03-30', key: '2026-02-28' });
  assert.deepEqual(L.getPeriod('2026-02-27', 31), { start: '2026-01-31', end: '2026-02-27', key: '2026-01-31' });
});

test('기간: 이전/다음 기간 이동', () => {
  const p = L.getPeriod('2026-01-10', 25);
  assert.equal(L.shiftPeriod(p, 1, 25).start, '2026-01-25');
  assert.equal(L.shiftPeriod(p, -1, 25).start, '2025-11-25');
});

const cats = [
  { id: 'a', name: '월세', type: 'fixed', value: 500000 },
  { id: 'b', name: '식비', type: 'ratio', value: 50 },
  { id: 'c', name: '저축', type: 'ratio', value: 50 },
];

test('예산: 고정 항목은 수입과 무관, 비율 항목은 수입에 비례', () => {
  const r1 = L.computeBudgets(cats, 3000000, 'income');
  assert.deepEqual(r1.budgets, { a: 500000, b: 1500000, c: 1500000 });
  assert.equal(r1.unallocated, -500000);

  const r2 = L.computeBudgets(cats, 3000000, 'afterFixed');
  assert.deepEqual(r2.budgets, { a: 500000, b: 1250000, c: 1250000 });
  assert.equal(r2.unallocated, 0);

  const r3 = L.computeBudgets(cats, 2000000, 'afterFixed');
  assert.deepEqual(r3.budgets, { a: 500000, b: 750000, c: 750000 });
});

test('자동 분류: 가장 긴 키워드, 학습된 가맹점 우선', () => {
  const c = [
    { id: 'shop', keywords: ['쿠팡'] },
    { id: 'food', keywords: ['쿠팡이츠', '스타벅스'] },
  ];
  assert.equal(L.classify('쿠팡이츠 주문', c), 'food');
  assert.equal(L.classify('쿠팡(주)', c), 'shop');
  assert.equal(L.classify('스타 벅스 강남', c), 'food');
  assert.equal(L.classify('알 수 없음', c), null);
  assert.equal(L.classify('쿠팡(주)', c, { '쿠팡(주)': 'food' }), 'food');
});

test('인식: 카드 승인 문자', () => {
  const text = '[Web발신]\n신한카드(1234)승인 홍*동 12,000원(일시불)09/28 13:45 스타벅스 강남점 누적1,234,567원';
  const { items, skipped } = L.parseExpenseText(text, '2026-09-29');
  assert.equal(items.length, 1);
  assert.deepEqual(skipped, ['[Web발신]']);
  assert.equal(items[0].amount, 12000);
  assert.equal(items[0].date, '2026-09-28');
  assert.equal(items[0].memo, '스타벅스 강남점');
});

test('인식: 다양한 형식', () => {
  const text = [
    '2026-09-27 배달의민족 23,500원',
    '2026.09.26\t이마트\t54000',
    '9월 25일 카카오T 택시 8,400원',
    '09/24 쿠팡 승인취소 15,000원',
  ].join('\n');
  const { items } = L.parseExpenseText(text, '2026-09-29');
  assert.deepEqual(
    items.map((i) => [i.date, i.amount, i.memo]),
    [
      ['2026-09-27', 23500, '배달의민족'],
      ['2026-09-26', 54000, '이마트'],
      ['2026-09-25', 8400, '카카오T 택시'],
      ['2026-09-24', -15000, '쿠팡'],
    ]
  );
});

test('인식: 날짜가 없으면 기준일, 연말 내역은 작년으로', () => {
  assert.equal(L.parseExpenseText('편의점 3,000원', '2026-09-29').items[0].date, '2026-09-29');
  assert.equal(L.parseExpenseText('12/30 편의점 3,000원', '2027-01-03').items[0].date, '2026-12-30');
});

test('기간 요약: 항목별 사용액과 미분류', () => {
  const state = {
    settings: { startDay: 25 },
    plans: [{ from: L.BASE_PLAN_FROM, ratioBase: 'afterFixed', categories: cats, updatedAt: '' }],
    incomes: { '2026-09-25': 3000000 },
    transactions: [
      { id: 1, date: '2026-09-25', amount: 500000, memo: '월세', categoryId: 'a' },
      { id: 2, date: '2026-09-30', amount: 20000, memo: '식당', categoryId: 'b' },
      { id: 3, date: '2026-10-01', amount: 7000, memo: '?', categoryId: null },
      { id: 4, date: '2026-09-24', amount: 99999, memo: '지난 기간', categoryId: 'b' },
    ],
  };
  const s = L.summarizePeriod(state, L.getPeriod('2026-09-29', 25));
  assert.equal(s.totalSpent, 527000);
  assert.equal(s.remaining, 2473000);
  assert.equal(s.unclassified, 7000);
  assert.equal(s.rows.find((r) => r.category.id === 'b').remaining, 1230000);
  assert.equal(L.statusOf(0.5), 'good');
  assert.equal(L.statusOf(0.9), 'warning');
  assert.equal(L.statusOf(1.1), 'critical');
});

test('기간별 계획: 이번 기간부터 바꾼 계획은 지난 기간에 영향을 주지 않는다', () => {
  const state = L.defaultState();
  state.settings.startDay = 25;
  const sep = L.getPeriod('2026-09-29', 25);
  const aug = L.shiftPeriod(sep, -1, 25);
  const oct = L.shiftPeriod(sep, 1, 25);

  const plan = L.ensurePlanFor(state, sep.key, '2026-09-29T00:00:00Z');
  plan.categories = plan.categories.filter((c) => c.id !== 'c-cafe');
  plan.categories.find((c) => c.id === 'c-food').value = 35;

  assert.equal(L.planFor(state, aug.key).categories.length, 8);
  assert.equal(L.planFor(state, sep.key).categories.length, 7);
  assert.equal(L.planFor(state, oct.key), plan); // 다음 기간은 새 계획을 물려받음
  assert.equal(L.ensurePlanFor(state, sep.key, 'x'), plan); // 같은 기간은 새로 만들지 않음
  assert.equal(L.nextPlanAfter(state, { from: aug.key }), plan);
});

test('기간별 계획: 계획이 바뀐 뒤 다시 분류하지 않은 지출 수', () => {
  const state = L.defaultState();
  const p = L.getPeriod('2026-09-10', 1);
  state.transactions = [
    { id: 1, date: '2026-09-02', amount: 1000, memo: 'a', categoryId: 'c-food', method: 'ai', classifiedAt: '2026-09-02T00:00:00Z' },
    { id: 2, date: '2026-09-03', amount: 1000, memo: 'b', categoryId: 'c-food', method: 'manual', classifiedAt: '2026-09-03T00:00:00Z' },
    { id: 3, date: '2026-09-20', amount: 1000, memo: 'c', categoryId: 'c-food', method: 'ai', classifiedAt: '2026-09-20T00:00:00Z' },
  ];
  assert.equal(L.summarizePeriod(state, p).staleCount, 0);
  L.ensurePlanFor(state, p.key, '2026-09-10T00:00:00Z');
  assert.equal(L.summarizePeriod(state, p).staleCount, 1); // 직접 고른 것, 계획 변경 뒤 분류된 것은 제외
});

test('시작일 변경: 수입과 계획의 기간 키를 옮긴다', () => {
  const state = L.defaultState();
  state.incomes = { '2026-09-01': 100 };
  L.ensurePlanFor(state, '2026-09-01', 'x');
  L.remapPeriodKeys(state, 25);
  assert.deepEqual(state.incomes, { '2026-09-25': 100 });
  assert.deepEqual(state.plans.map((p) => p.from), [L.BASE_PLAN_FROM, '2026-09-25']);
  assert.equal(state.settings.startDay, 25);
});

test('예전(v1) 데이터를 기간별 계획 구조로 옮긴다', () => {
  const v1 = { settings: { startDay: 25, ratioBase: 'income' }, categories: cats, incomes: { a: 1 }, transactions: [], merchantMap: {} };
  const s = L.normalizeState(v1);
  assert.equal(s.version, 2);
  assert.equal(s.plans.length, 1);
  assert.equal(s.plans[0].ratioBase, 'income');
  assert.equal(s.plans[0].categories, cats);
  assert.equal(s.settings.startDay, 25);
});

test('알림 인식(AI 없이): 여러 줄 카드 문자, 거래 아닌 문자는 무시', () => {
  const sms = '[Web발신]\n신한카드(1234)승인\n홍*동\n12,000원(일시불)\n09/28 13:45\n스타벅스 강남점\n누적1,234,567원';
  const r = L.parseMessageFallback(sms, '2026-09-29');
  assert.deepEqual([r.date, r.amount, r.memo, r.kind], ['2026-09-28', 12000, '스타벅스 강남점', 'expense']);
  assert.equal(L.parseMessageFallback('[Web발신] 인증번호 [123456]을 입력하세요', '2026-09-29'), null);
  assert.equal(L.parseMessageFallback('KB국민카드 승인취소 15,000원 쿠팡', '2026-09-29').amount, -15000);
});

test('알림 인식(AI 없이): 은행 입출금 알림, 계좌 연결, 잔액, 내 계좌끼리 이체', () => {
  const accounts = [{ id: 'kb', name: '국민', type: 'bank', last4: '9012' }, { id: 'card', name: '신한카드', type: 'card', last4: '1234' }];
  const opts = { accounts, myName: '홍길동' };
  const out = L.parseMessageFallback('[KB국민] 123456-**-789012 09/29 14:02 출금 500,000원 김철수 잔액 1,234,000원', '2026-09-29', opts);
  assert.deepEqual(out, { date: '2026-09-29', amount: 500000, memo: '김철수', kind: 'expense', accountId: 'kb', balance: 1234000 });
  const inc = L.parseMessageFallback('[KB국민] ***9012 09/25 입금 3,000,000원 (주)회사 잔액 4,000,000원', '2026-09-29', opts);
  assert.deepEqual([inc.kind, inc.amount, inc.accountId, inc.balance], ['income', 3000000, 'kb', 4000000]);
  assert.equal(L.parseMessageFallback('[KB국민] ***9012 이체 300,000원 홍길동 잔액 900,000원', '2026-09-29', opts).kind, 'transfer');
  assert.equal(L.parseMessageFallback('신한카드(1234)승인 홍길동님 8,000원 김밥천국', '2026-09-29', opts).accountId, 'card');
  assert.equal(L.matchAccount('2026-09-12 결제 5,000원', [{ id: 'x', last4: '0912' }]), null); // 날짜는 번호로 보지 않음
});

test('AI 요청: 항목 id 만 고를 수 있고, 직접 분류한 가맹점을 예시로 준다', () => {
  const categories = [
    { id: 'food', name: '식비', description: '외식', keywords: ['식당'] },
    { id: 'cafe', name: '카페', keywords: [] },
  ];
  const req = L.buildClassifyRequest(categories, [{ memo: '동네 빵집', amount: 5000, date: '2026-09-01' }], { '동네빵집': 'cafe' });
  const enumIds = req.schema.properties.results.items.properties.categoryId.enum;
  assert.deepEqual(enumIds, ['food', 'cafe', 'none']);
  const body = JSON.parse(req.user);
  assert.deepEqual(body.categories[1].examples, ['동네빵집']);
  assert.equal(body.expenses[0].merchant, '동네 빵집');

  assert.deepEqual(
    L.readClassifyResponse({ results: [{ index: 1, categoryId: 'cafe' }, { index: 0, categoryId: 'none' }, { index: 9, categoryId: 'food' }] }, categories, 2),
    [null, 'cafe']
  );
});

test('AI 알림 응답 읽기: 종류, 계좌, 잔액, 저축 이체', () => {
  const categories = [{ id: 'food', name: '식비' }, { id: 'save', name: '저축' }];
  const accounts = [{ id: 'kb', last4: '9012' }];
  const base = { kind: 'expense', is_cancel: false, to_savings: false, date: '2026-09-28', amount: 12000, merchant: '김밥천국', account_last4: '9012', balance: 88000, categoryId: 'food' };
  assert.deepEqual(L.readMessageResponse(base, categories, '2026-09-29', accounts), {
    date: '2026-09-28', amount: 12000, memo: '김밥천국', kind: 'expense', categoryId: 'food', accountId: 'kb', balance: 88000,
  });
  assert.equal(L.readMessageResponse({ ...base, kind: 'not_transaction' }, categories, '2026-09-29', accounts), null);
  const inc = L.readMessageResponse({ ...base, kind: 'income', categoryId: 'food' }, categories, '2026-09-29', accounts);
  assert.deepEqual([inc.kind, inc.categoryId], ['income', null]);
  const own = L.readMessageResponse({ ...base, kind: 'own_transfer', categoryId: 'none', balance: -1 }, categories, '2026-09-29', accounts);
  assert.deepEqual([own.kind, own.categoryId, own.balance], ['transfer', null, null]);
  const save = L.readMessageResponse({ ...base, kind: 'own_transfer', to_savings: true, categoryId: 'save' }, categories, '2026-09-29', accounts);
  assert.deepEqual([save.kind, save.categoryId], ['expense', 'save']); // 저축 계좌로 옮긴 돈은 저축 항목 지출
  const cancel = L.readMessageResponse({ ...base, is_cancel: true, date: '28일', account_last4: '' }, categories, '2026-09-29', accounts);
  assert.deepEqual([cancel.amount, cancel.date, cancel.accountId], [-12000, '2026-09-29', null]);
});

test('AI 알림 요청: 등록 계좌와 내 이름을 알려준다', () => {
  const req = L.buildMessageRequest([{ id: 'food', name: '식비' }], '알림', '2026-09-29', {}, { myName: '홍길동', accounts: [{ name: '적금', type: 'bank', last4: '12-3344', isSavings: true }] });
  const body = JSON.parse(req.user);
  assert.equal(body.my_name, '홍길동');
  assert.deepEqual(body.accounts, [{ name: '적금', type: 'bank', last4: '3344', isSavings: true }]);
  assert.deepEqual(req.schema.properties.kind.enum, ['expense', 'income', 'own_transfer', 'not_transaction']);
});

test('집계: 이체는 지출에서 빼고, 입금은 따로 모은다', () => {
  const state = L.defaultState();
  state.transactions = [
    { id: 1, date: '2026-09-02', amount: 10000, memo: '김밥', categoryId: 'c-food' },
    { id: 2, date: '2026-09-03', amount: 500000, memo: '내 계좌', kind: 'transfer' },
    { id: 3, date: '2026-09-04', amount: 3000000, memo: '급여', kind: 'income' },
    { id: 4, date: '2026-09-05', amount: 4000, memo: '김밥', categoryId: 'c-food', kind: 'expense' },
    { id: 5, date: '2026-08-05', amount: 8000, memo: '지난달 김밥', categoryId: 'c-food' },
  ];
  const p = L.getPeriod('2026-09-10', 1);
  const s = L.summarizePeriod(state, p);
  assert.equal(s.totalSpent, 14000);
  assert.equal(s.incomeReceived, 3000000);
  assert.equal(s.transactions.length, 2);
  assert.equal(s.allTransactions.length, 4);

  const days = L.dailyTotals(s.allTransactions);
  assert.deepEqual(days['2026-09-04'], { spent: 0, income: 3000000, count: 1 });
  assert.deepEqual(days['2026-09-03'], { spent: 0, income: 0, count: 1 });

  assert.deepEqual(L.topMerchants(s.allTransactions), [{ memo: '김밥', total: 14000, count: 2 }]);
  const cmp = L.compareWithPrevious(state, p);
  assert.equal(cmp.totalDiff, 6000);
  assert.deepEqual(cmp.rows.find((r) => r.id === 'c-food'), { id: 'c-food', name: '식비', current: 14000, previous: 8000, diff: 6000 });

  const br = L.categoryBreakdown(s);
  assert.deepEqual(br.map((r) => [r.id, r.share, r.colorIndex]), [['c-food', 1, 2]]);

  const tr = L.trend(state, p, 2);
  assert.deepEqual(tr.map((x) => [x.period.key, x.spent, x.incomeReceived]), [['2026-08-01', 8000, 0], ['2026-09-01', 14000, 3000000]]);
});

test('자산: 계좌 잔액 합계와 카드별 사용액', () => {
  const state = L.normalizeState({
    accounts: [
      { id: 'kb', name: '국민', type: 'bank', last4: '9012', balance: 1000000 },
      { id: 'sv', name: '적금', type: 'bank', last4: '3344', isSavings: true, balance: 5000000 },
      { id: 'cd', name: '신한카드', type: 'card', last4: '1234' },
    ],
    transactions: [
      { id: 1, date: '2026-09-02', amount: 10000, memo: 'a', accountId: 'cd' },
      { id: 2, date: '2026-09-03', amount: 7000, memo: 'b' },
    ],
  });
  const a = L.assetSummary(state, L.getPeriod('2026-09-10', 1));
  assert.equal(a.total, 6000000);
  assert.equal(a.savings, 5000000);
  assert.equal(a.cards[0].spent, 10000);
  assert.equal(a.unlinkedSpent, 7000);
});


test('거래내역 파일: 카카오뱅크처럼 금액 한 칸에 부호가 있는 표', () => {
  const rows = [
    ['카카오뱅크 거래내역'], [],
    ['거래일시', '구분', '거래금액', '거래 후 잔액', '거래구분', '내용', '메모'],
    ['2026.09.28 14:02:11', '출금', '-50,000', '1,234,000', '일반이체', '김철수', ''],
    ['2026.09.27 09:00:00', '입금', '3,000,000', '1,284,000', '일반입금', '(주)회사', ''],
    ['2026.09.26 12:10:00', '출금', '-8,000', '', '체크카드결제', '김밥천국', ''],
    ['2026.09.25 12:10:00', '입금', '8,000', '', '체크카드취소', '김밥천국', ''],
    ['2026.09.24 10:00:00', '출금', '-300,000', '', '일반이체', '홍길동', ''],
  ];
  const r = L.parseStatementRows(rows, { myName: '홍길동', accountId: 'kb' });
  assert.deepEqual(r.items.map((x) => [x.date, x.kind, x.amount, x.memo]), [
    ['2026-09-28', 'expense', 50000, '김철수'],
    ['2026-09-27', 'income', 3000000, '(주)회사'],
    ['2026-09-26', 'expense', 8000, '김밥천국'],
    ['2026-09-25', 'expense', -8000, '김밥천국'], // 결제 취소는 지출을 줄인다
    ['2026-09-24', 'transfer', 300000, '홍길동'], // 내 이름으로 보낸 돈은 내 계좌 이체
  ]);
  assert.ok(r.items.every((x) => x.accountId === 'kb'));
  assert.deepEqual(r.latest, { date: '2026-09-28', time: '14:02:11', balance: 1234000 });
});

test('거래내역 파일: 출금·입금 칸이 나뉜 표, 엑셀 날짜 숫자, 구분 없는 부호 없는 금액', () => {
  const split = L.parseStatementRows([
    ['거래일자', '거래시간', '적요', '출금액', '입금액', '잔액'],
    [45928, '14:02', '스타벅스', '5,600', '0', '100,000'],
    ['2026-09-29', '09:00', '이자', '', '120', '100,120'],
  ]);
  assert.deepEqual(split.items.map((x) => [x.date, x.time, x.kind, x.amount, x.memo]), [
    ['2025-09-28', '14:02:00', 'expense', 5600, '스타벅스'],
    ['2026-09-29', '09:00:00', 'income', 120, '이자'],
  ]);
  const unsigned = L.parseStatementRows([['날짜', '내용', '금액'], ['2026/09/01', '편의점', '3,000']]);
  assert.equal(unsigned.items[0].kind, 'expense');
  assert.equal(L.parseStatementRows([['아무', '표']]).header, null);
});

test('CSV 읽기', () => {
  assert.deepEqual(L.parseCSV('﻿거래일시,내용,거래금액\r\n2026.09.01,"카페, 강남",-4500\n'), [
    ['거래일시', '내용', '거래금액'],
    ['2026.09.01', '카페, 강남', '-4500'],
  ]);
});

test('중복 찾기: 알림으로 이미 들어온 내역', () => {
  const txs = [
    { id: 1, date: '2026-09-28', amount: 50000, memo: '김철수', kind: 'expense', accountId: 'kb' },
    { id: 2, date: '2026-09-26', amount: 8000, memo: '김밥천국 역삼점', kind: 'expense' },
  ];
  assert.equal(L.findDuplicate({ date: '2026-09-28', amount: 50000, memo: '김철수 송금', kind: 'expense' }, txs).id, 1);
  assert.equal(L.findDuplicate({ date: '2026-09-26', amount: 8000, memo: '김밥천국', kind: 'expense' }, txs).id, 2);
  assert.equal(L.findDuplicate({ date: '2026-09-28', amount: 50000, memo: '다른 사람', kind: 'expense', accountId: 'kb' }, txs).id, 1);
  assert.equal(L.findDuplicate({ date: '2026-09-28', amount: 50000, memo: '다른 사람', kind: 'expense' }, txs), null);
  assert.equal(L.findDuplicate({ date: '2026-09-28', amount: 50000, memo: '김철수', kind: 'income' }, txs), null);
});

test('예산: 고정 항목 합계가 수입보다 크면 알리거나 비율대로 줄인다', () => {
  const c = [
    { id: 'rent', name: '월세', type: 'fixed', value: 600000 },
    { id: 'tel', name: '통신', type: 'fixed', value: 100000 },
    { id: 'food', name: '식비', type: 'ratio', value: 100 },
  ];
  const warn = L.computeBudgets(c, 560000, 'afterFixed', 'warn');
  assert.equal(warn.fixedOver, 140000);
  assert.equal(warn.fixedScaled, false);
  assert.deepEqual(warn.budgets, { rent: 600000, tel: 100000, food: 0 });

  const scale = L.computeBudgets(c, 560000, 'afterFixed', 'scale');
  assert.equal(scale.fixedScaled, true);
  assert.deepEqual(scale.budgets, { rent: 480000, tel: 80000, food: 0 });
  assert.equal(scale.unallocated, 0);

  // 나누어떨어지지 않아도 합계는 수입과 정확히 같다
  const odd = L.computeBudgets([{ id: 'a', type: 'fixed', value: 100 }, { id: 'b', type: 'fixed', value: 100 }, { id: 'c', type: 'fixed', value: 100 }], 100, 'income', 'scale');
  assert.equal(odd.budgets.a + odd.budgets.b + odd.budgets.c, 100);

  // 수입이 충분하거나 아직 입력 전이면 줄이지 않는다
  assert.equal(L.computeBudgets(c, 2000000, 'afterFixed', 'scale').fixedScaled, false);
  assert.equal(L.computeBudgets(c, 0, 'afterFixed', 'scale').fixedScaled, false);
  assert.equal(L.computeBudgets(c, 0, 'afterFixed', 'scale').budgets.rent, 600000);
});

test('계획 버전마다 고정 항목 초과 처리 방식을 저장한다 (예전 데이터는 알림)', () => {
  const s = L.normalizeState({ plans: [{ from: L.BASE_PLAN_FROM, ratioBase: 'afterFixed', categories: [] }, { from: '2026-10-01', fixedOverflow: 'scale', categories: [] }] });
  assert.equal(s.plans[0].fixedOverflow, 'warn');
  assert.equal(s.plans[1].fixedOverflow, 'scale');
});

test('미분류 정리: 미분류 지출을 가맹점별로 묶고, 그 기간 계획에 없는 항목도 미분류로 본다', () => {
  const st = L.normalizeState({
    settings: { startDay: 1 },
    plans: [
      { from: L.BASE_PLAN_FROM, categories: [{ id: 'food', name: '식비', type: 'ratio', value: 50 }, { id: 'cafe', name: '카페', type: 'ratio', value: 10 }] },
      { from: '2026-10-01', categories: [{ id: 'food', name: '식비', type: 'ratio', value: 60 }] },
    ],
    transactions: [
      { id: '1', date: '2026-10-03', amount: 30000, memo: '홍*동', categoryId: null },
      { id: '2', date: '2026-10-09', amount: 20000, memo: '홍*동', categoryId: null },
      { id: '3', date: '2026-10-05', amount: 4500, memo: '스타벅스', categoryId: 'cafe' }, // 10월 계획엔 카페가 없음
      { id: '4', date: '2026-09-05', amount: 4500, memo: '스타벅스', categoryId: 'cafe' }, // 9월엔 있음
      { id: '5', date: '2026-10-06', amount: 9000, memo: '김밥천국', categoryId: 'food' },
      { id: '6', date: '2026-10-07', amount: 50000, memo: '엄마', kind: 'transfer' },
    ],
  });
  const g = L.unclassifiedGroups(st);
  assert.deepEqual(g.map((x) => [x.memo, x.items.length, x.total, x.latest]), [
    ['홍*동', 2, 50000, '2026-10-09'],
    ['스타벅스', 1, 4500, '2026-10-05'],
  ]);
  assert.deepEqual(g[0].items.map((t) => t.id), ['2', '1']);

  // 기간별로 나누기
  const sep = L.getPeriod('2026-09-05', 1);
  assert.deepEqual(L.unclassifiedGroups(st, sep), []);
  st.transactions.push({ id: '7', date: '2026-09-20', amount: 7000, memo: '다이소', categoryId: null, kind: 'expense' });
  assert.deepEqual(L.unclassifiedGroups(st, sep).map((x) => x.memo), ['다이소']);
  assert.deepEqual(L.unclassifiedByPeriod(st).map((e) => [e.period.key, e.count, e.total]), [
    ['2026-10-01', 3, 54500],
    ['2026-09-01', 1, 7000],
  ]);
});

test('기간 옮기기: 날짜는 그대로, 계산되는 기간만 바뀐다 (시작일을 바꿔도 유지)', () => {
  const st = L.normalizeState({
    settings: { startDay: 10 },
    incomes: {},
    transactions: [
      { id: 'pay', date: '2026-10-09', amount: 3000000, memo: '월급', kind: 'income', periodShift: 1 },
      { id: 'eat', date: '2026-10-09', amount: 9000, memo: '김밥', kind: 'expense', categoryId: null },
    ],
  });
  const sep = L.getPeriod('2026-10-09', 10); // 9/10 ~ 10/9
  const oct = L.getPeriod('2026-10-10', 10); // 10/10 ~ 11/9
  assert.equal(L.txPeriod(st.transactions[0], 10).key, oct.key);
  assert.deepEqual(L.txsInPeriod(st, sep).map((t) => t.id), ['eat']);
  assert.deepEqual(L.txsInPeriod(st, oct).map((t) => t.id), ['pay']);
  assert.equal(L.summarizePeriod(st, oct).incomeReceived, 3000000);
  assert.equal(L.summarizePeriod(st, sep).incomeReceived, 0);
  assert.equal(st.transactions[0].date, '2026-10-09');

  // 시작일을 25일로 바꿔도 "다음 기간" 은 그대로 다음 기간
  L.remapPeriodKeys(st, 25);
  assert.equal(L.txPeriod(st.transactions[0], 25).key, L.shiftPeriod(L.getPeriod('2026-10-09', 25), 1, 25).key);
});

test('간편결제 머니: 다른 계좌의 페이 출금은 정산 전 미분류 지출, 페이 결제내역은 지출, 기간별 흐름', () => {
  const accounts = [
    { id: 'kb', name: '카카오뱅크', type: 'bank', last4: '1234' },
    { id: 'kp', name: '카카오페이', type: 'pay', payName: '카카오페이' },
  ];
  const topup = { date: '2026-10-11', amount: 50000, memo: '카카오페이 충전', kind: 'expense', categoryId: 'c-food', method: 'ai', accountId: 'kb' };
  assert.equal(L.applyPayRules(topup, accounts), true);
  assert.deepEqual([topup.kind, topup.categoryId, topup.method], ['expense', null, L.PAY_PENDING]);
  assert.equal(L.isPayPending(topup), true);
  assert.equal(L.applyPayRules(topup, accounts), false); // 이미 정산 전
  const refund = { date: '2026-10-11', amount: 3000, memo: '카카오페이', kind: 'income', accountId: 'kb' };
  assert.equal(L.applyPayRules(refund, accounts), true);
  assert.equal(refund.kind, 'transfer');
  const payItem = { date: '2026-10-12', amount: 4500, memo: '카카오페이 스타벅스', kind: 'expense', accountId: 'kp' };
  assert.equal(L.applyPayRules(payItem, accounts), false); // 페이 자체 내역은 그대로 지출
  assert.equal(L.applyPayRules({ memo: '스타벅스', kind: 'expense', accountId: 'kb' }, accounts), false);

  const st = L.normalizeState({ settings: { startDay: 10 }, accounts, transactions: [{ id: '1', ...topup }] });
  assert.equal(st.accounts[1].type, 'pay');
  assert.equal(st.accounts[1].payName, '카카오페이');
  const period = L.getPeriod('2026-10-11', 10);
  let flows = L.payFlows(st, period);
  assert.deepEqual(flows.map((f) => [f.account.id, f.topup, f.pending, f.pendingCount, f.estimate]), [['kp', 50000, 50000, 1, 50000]]);
  const sum = L.summarizePeriod(st, period);
  assert.equal(sum.unclassified, 50000);
  assert.equal(sum.totalSpent, 50000);

  // 잔액 보정: 기준 잔액 0, 지금 20,000 → 30,000 만 쓴 것으로
  L.recordBalance(st.accounts[1], 0, '', '2026-10-09');
  L.recordBalance(st.accounts[1], 20000, 'x', '2026-10-15');
  assert.equal(st.accounts[1].balance, 20000);
  flows = L.payFlows(st, period);
  assert.equal(flows[0].adjust, -20000);
  assert.equal(flows[0].estimate, 30000);
  assert.equal(L.summarizePeriod(st, period).totalSpent, 30000);
  // 잔액이 충전보다 더 늘어도 0 아래로는 안 내려간다
  L.recordBalance(st.accounts[1], 90000, 'y', '2026-10-15');
  assert.equal(L.payFlows(st, period)[0].estimate, 0);
  // 같은 날짜 잔액 기록은 하나만
  assert.equal(st.accounts[1].balanceLog.length, 2);
  // 잔액 기록이 저장된 상태에서도 유지
  assert.equal(L.normalizeState(st).accounts[1].balanceLog.length, 2);

  // 페이 결제내역 파일의 충전 줄은 내 계좌 이동
  const rows = [['거래일시', '구분', '금액', '내용'], ['2026-10-11 10:00', '충전', '30,000', '카카오페이머니 충전'], ['2026-10-11 12:00', '결제', '-4,500', '스타벅스']];
  const parsed = L.parseStatementRows(rows, { accountId: 'kp', payAccount: true });
  assert.deepEqual(parsed.items.map((i) => [i.kind, i.amount, i.memo]), [['transfer', 30000, '카카오페이머니 충전'], ['expense', 4500, '스타벅스']]);
});

test('카카오페이 정산: 결제내역이 덮는 날짜의 출금은 내 계좌 이체, 나머지는 정산 전', () => {
  const st = L.normalizeState({
    settings: { startDay: 1 },
    accounts: [
      { id: 'kb', name: '카카오뱅크', type: 'bank', last4: '1234' },
      { id: 'kp', name: '카카오페이', type: 'pay', payName: '카카오페이' },
    ],
    transactions: [
      { id: 'p1', date: '2026-10-03', amount: 4500, memo: '스타벅스', kind: 'expense', accountId: 'kp', categoryId: 'c-cafe' },
      { id: 'p2', date: '2026-10-08', amount: 12000, memo: '배민', kind: 'expense', accountId: 'kp', categoryId: 'c-food' },
      { id: 't1', date: '2026-10-02', amount: 50000, memo: '카카오페이', kind: 'expense', accountId: 'kb', method: PAY() },
      { id: 't2', date: '2026-10-05', amount: 20000, memo: '카카오페이', kind: 'expense', accountId: 'kb', categoryId: 'c-shop', method: 'ai' },
      { id: 't3', date: '2026-10-12', amount: 30000, memo: '카카오페이', kind: 'transfer', accountId: 'kb' },
      { id: 't4', date: '2026-10-13', amount: 7000, memo: '카카오페이', kind: 'expense', accountId: 'kb', categoryId: 'c-food', method: 'manual' },
      { id: 't5', date: '2026-10-14', amount: 9000, memo: '카카오페이', kind: 'expense', accountId: 'kb', categoryId: 'c-food', method: 'ai' },
      { id: 't6', date: '2026-10-15', amount: 1000, memo: '카카오페이', kind: 'transfer', accountId: 'kb', raw: '[카카오뱅크] 입금 1,000원 카카오페이' },
      { id: 'x', date: '2026-10-05', amount: 9000, memo: '김밥천국', kind: 'expense', accountId: 'kb' },
    ],
  });
  function PAY() { return L.PAY_PENDING; }
  assert.deepEqual(L.payCoverage(st), { kp: { start: '2026-10-03', end: '2026-10-08' } });
  const fixes = Object.fromEntries(L.payReconcile(st).map((f) => [f.tx.id, f.patch]));
  assert.deepEqual(Object.keys(fixes).sort(), ['t2', 't3', 't5']);
  assert.equal(fixes.t2.kind, 'transfer'); // 결제내역 기간 안 → 이중 계산 없앰
  assert.deepEqual(fixes.t3, { kind: 'expense', categoryId: null, method: L.PAY_PENDING }); // 예전에 이체로 바꾼 것 → 정산 전
  assert.deepEqual(fixes.t5, { categoryId: null, method: L.PAY_PENDING }); // AI 분류 → 정산 전, 직접 고른 t4 는 그대로
  // 정산 맞춘 뒤에는 바꿀 것이 없다
  for (const f of L.payReconcile(st)) Object.assign(f.tx, f.patch);
  assert.deepEqual(L.payReconcile(st), []);
  // 결제내역 끝 다음날부터 정산 전으로 센다
  const f = L.payFlows(st, L.getPeriod('2026-10-10', 1))[0];
  assert.equal(f.from, '2026-10-09');
  assert.equal(f.pending, 30000 + 50000 + 9000);
});

test('페이를 은행 계좌로 등록했으면 찾아낸다', () => {
  const st = L.normalizeState({
    accounts: [
      { id: 'kb', name: '카카오뱅크', type: 'bank', last4: '1234' },
      { id: 'kp', name: '카카오페이', type: 'bank' },
    ],
    transactions: [
      { id: '1', date: '2026-10-11', amount: 50000, memo: '카카오페이', kind: 'expense', accountId: 'kb' },
      { id: '2', date: '2026-10-11', amount: 4500, memo: '스타벅스', kind: 'expense', accountId: 'kp' },
    ],
  });
  assert.deepEqual(L.payMisregistered(st).map((a) => a.id), ['kp']);
  st.accounts[1].type = 'pay';
  assert.deepEqual(L.payMisregistered(st), []);
});

test('카카오페이 정산 버튼: 페이 계정이 없어도 카카오페이 이름으로 찾는다', () => {
  const st = L.normalizeState({
    accounts: [{ id: 'kb', name: '카카오뱅크', type: 'bank', last4: '1234' }],
    transactions: [
      { id: '1', date: '2026-09-11', amount: 50000, memo: '카카오페이', kind: 'expense', accountId: 'kb', categoryId: 'c-food', method: 'ai' },
      { id: '2', date: '2026-10-11', amount: 20000, memo: '(주)카카오페이 충전', kind: 'expense', accountId: 'kb' },
      { id: '3', date: '2026-10-11', amount: 9000, memo: '김밥천국', kind: 'expense', accountId: 'kb' },
      { id: '4', date: '2026-10-12', amount: 10000, memo: '카카오페이', kind: 'transfer', accountId: 'kb' },
    ],
  });
  const c = L.payTopupCandidates(st);
  assert.equal(c.account, null);
  assert.equal(c.payName, '카카오페이');
  assert.deepEqual(c.txs.map((t) => t.id), ['1', '2', '4']);
});

test('카카오페이 결제내역: 사용처 칸을 사용처로 읽는다', () => {
  const rows = [
    ['카카오페이 거래내역'],
    ['결제일시', '구분', '내용', '사용처', '결제금액'],
    ['2026-10-11 12:00', '결제', '카카오페이머니', '스타벅스 강남점', '4,500'],
    ['2026-10-11 13:00', '충전', '카카오페이머니 충전', '', '30,000'],
  ];
  const parsed = L.parseStatementRows(rows, { accountId: 'kp', payAccount: true });
  assert.deepEqual(parsed.items.map((i) => [i.memo, i.kind, i.amount]), [
    ['스타벅스 강남점', 'expense', 4500],
    ['카카오페이머니 충전', 'transfer', 30000],
  ]);
});


test('조건 규칙: 계좌·금액·날짜로 이름 없는 입금을 잡는다', () => {
  const st = L.normalizeState({
    settings: { startDay: 1 },
    accounts: [{ id: 'st', name: '주식 계좌', type: 'bank' }, { id: 'kb', name: '카카오뱅크', type: 'bank' }],
    rules: [
      { id: 'r1', accountId: 'st', amount: 300000, day: 11, flow: 'in', target: 'transfer' },
      { id: 'r2', name: '관리비', amount: 150000, flow: 'out', target: 'c-house' },
      { id: 'bad', target: 'c-food' }, // 이름도 금액도 없으면 버린다
    ],
  });
  assert.deepEqual(st.rules.map((r) => r.id), ['r1', 'r2']);
  const dep = (date, accountId, amount) => ({ date, accountId, amount, memo: '입금', kind: 'income' });
  for (const [date, ok] of [['2026-11-11', true], ['2026-11-13', true], ['2026-11-14', false], ['2026-11-09', true]]) {
    const t = dep(date, 'st', 300000);
    assert.equal(!!L.applyRules(t, st), ok, date);
    if (ok) assert.deepEqual([t.kind, t.categoryId], ['transfer', null]);
  }
  assert.equal(L.applyRules(dep('2026-11-11', 'kb', 300000), st), null); // 다른 계좌
  assert.equal(L.applyRules(dep('2026-11-11', 'st', 310000), st), null); // 다른 금액
  // 31일 규칙은 짧은 달엔 말일, 월말·월초는 이어서 본다
  const r31 = L.normalizeRule({ id: 'x', amount: 1000, day: 31, target: 'transfer' });
  assert.equal(L.ruleMatches(r31, { date: '2026-02-28', amount: 1000, kind: 'income' }), true);
  assert.equal(L.ruleMatches(r31, { date: '2026-03-01', amount: 1000, kind: 'income' }), true);
  // 항목으로 보내는 규칙
  const bill = { date: '2026-11-25', amount: 150000, memo: '아파트 관리비', kind: 'expense', categoryId: 'c-food', method: 'ai' };
  assert.equal(L.applyRules(bill, st).id, 'r2');
  assert.deepEqual([bill.kind, bill.categoryId, bill.method], ['expense', 'c-house', 'rule']);
  // 이미 있는 내역 중 직접 고른 것은 건드리지 않는다
  st.transactions = [{ id: 'a', ...dep('2026-10-12', 'st', 300000) }, { id: 'b', ...dep('2026-09-11', 'st', 300000), method: 'manual' }];
  assert.deepEqual(L.ruleTargets(st, st.rules[0]).map((t) => t.id), ['a']);
});

test('내역 검색: 이름 또는 금액', () => {
  assert.equal(L.parseKoreanAmount('30만'), 300000);
  assert.equal(L.parseKoreanAmount('3만5천'), 35000);
  assert.equal(L.parseKoreanAmount('1억 2000만'), 120000000);
  assert.equal(L.parseKoreanAmount('12,000원'), 12000);
  assert.equal(L.parseKoreanAmount('스타벅스'), null);
  const t = { memo: '스타벅스 강남점', amount: 4500 };
  assert.equal(L.txMatchesSearch(t, '스타벅스'), true);
  assert.equal(L.txMatchesSearch(t, '4500'), true);
  assert.equal(L.txMatchesSearch(t, '4,500원'), true);
  assert.equal(L.txMatchesSearch(t, '450'), true); // 숫자만 쓰면 일부만 맞아도
  assert.equal(L.txMatchesSearch(t, '5000'), false);
  assert.equal(L.txMatchesSearch({ memo: '입금', amount: 300000 }, '30만'), true);
  assert.equal(L.txMatchesSearch({ memo: '입금', amount: 1300000 }, '30만'), false); // 단위를 쓰면 정확히
  assert.equal(L.txMatchesSearch({ memo: '환불', amount: -4500 }, '4500'), true);
});

test('돌려받은 돈(정산): 입금을 항목에서 빼는 마이너스 지출로', () => {
  const st = L.normalizeState({
    settings: { startDay: 1 },
    incomes: { '2026-12-01': 1000000 },
    rules: [{ id: 'r', name: '김친구', flow: 'in', amount: 15000, target: 'c-fun' }],
    transactions: [
      { id: 'a', date: '2026-12-03', amount: 40000, memo: '고깃집', kind: 'expense', categoryId: 'c-food' },
      { id: 'b', date: '2026-12-03', amount: 30000, memo: '이친구', kind: 'income' },
    ],
  });
  const b = st.transactions[1];
  Object.assign(b, L.refundPatch(b, 'c-food'));
  assert.deepEqual([b.kind, b.categoryId, b.amount, b.method], ['expense', 'c-food', -30000, 'manual']);
  const p = L.getPeriod('2026-12-03', 1);
  let sum = L.summarizePeriod(st, p);
  assert.equal(sum.rows.find((r) => r.category.id === 'c-food').spent, 10000);
  assert.equal(sum.totalSpent, 10000);
  assert.equal(sum.incomeReceived, 0);
  assert.equal(sum.remaining, 990000);
  // 다시 입금으로 되돌리면 금액은 양수
  Object.assign(b, L.kindPatch(b, 'income'));
  assert.deepEqual([b.kind, b.categoryId, b.amount], ['income', null, 30000]);
  sum = L.summarizePeriod(st, p);
  assert.equal(sum.totalSpent, 40000);
  assert.equal(sum.incomeReceived, 30000);
  // 규칙: 들어온 돈을 항목으로 보내면 정산
  const t = { date: '2026-12-05', amount: 15000, memo: '김친구', kind: 'income' };
  assert.equal(L.applyRules(t, st).id, 'r');
  assert.deepEqual([t.kind, t.categoryId, t.amount, t.method], ['expense', 'c-fun', -15000, 'rule']);
});
