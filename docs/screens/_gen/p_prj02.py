# -*- coding: utf-8 -*-
"""PRJ-02 편집 프로젝트 목록 + PRJ-03 편집 프로젝트 상세 (공용 화면 조립)"""
from shell import page, frame
from shell import sel, field
from p_prj05 import modal as p05_modal, owner_block as p05_owner_block   # PRJ-05 그림 그대로 `PC-357`

CODE2, NAME2 = 'PRJ-02', '편집 프로젝트 목록'
PRD2 = 'docs/prd/PRJ-02_편집 프로젝트 목록.md'
CODE3, NAME3 = 'PRJ-03', '편집 프로젝트 상세'
PRD3 = 'docs/prd/PRJ-03_편집 프로젝트 상세.md'

# 고객사, 권수, 코드종류, 심볼, 사용자추가  — 고객사명 가나다순(영문 먼저)
#   줄 이름 = 「고객사-owner」(이미 -owner 로 끝나면 그대로) `PC-362`
EDIT_CUSTS = (('Cake-1009', 52, 'N', 7920, False), ('NeoLAB POD-100', 11, 'G', 1520, False),
              ('가쿠쇼-1022', 73, 'N', 8460, False), ('교원구몬-10', 298, 'G', 118240, False),
              ('대교-31', 355, 'G', 52310, False), ('시원스쿨-306', 22, 'N', 2140, True),
              ('웅진씽크빅-17', 114, 'G', 18482, False), ('잉글리시에그-18', 115, 'G', 15870, False),
              ('트윈클-34', 91, 'G', 11205, False), ('한솔교육-25', 155, 'G', 21044, False),
              ('헤르만헤세-15', 83, 'G', 9940, False))
MAXSYM = 118240


def cust_of(name):
    """「웅진씽크빅」 처럼 owner 없이 불러도 「웅진씽크빅-17」 줄을 찾는다."""
    for r in EDIT_CUSTS:
        if name and (r[0] == name or r[0].startswith(name + '-') or r[0].startswith(name + ' ')):
            return r
    return None

# No, 상태, 사용고객사, 교재명, 파일명, 코드, 타입, S/O/B, 페이지, 심볼,
# 편집방식, 발급일, 수정일, 원장건수, bytes, 청구액, 기준가·할인율
BOOKS = (
    (1, '완료', '한국뉴베리', '범블비 잉글리시 전집 1권', 'bumblebee_01.ncp2', 'G', '소리펜',
     (3, 17, 431), '1~48', 48, 1240, '기본, 투터치', '2019-04-11', '2019-08-16', 3,
     2418004, '1,264,000', None),
    (2, '완료', '한국뉴베리', '범블비 잉글리시 전집 2권', 'bumblebee_02.ncp2', 'G', '소리펜',
     (3, 17, 432), '1~48', 48, 1188, '기본, 투터치', '2019-04-11', '2019-08-16', 0,
     2311880, '1,090,800', ('1,212,000', 10)),
    (3, '진행중', '아들과딸', '범블비 잉글리시 전집 3권', 'bumblebee_03.ncp2', 'G', '소리펜',
     (3, 17, 433), '1~48', 48, 980, '기본', '2019-04-19', '2026-08-20', 5,
     1904220, '1,004,000', None),
    (4, '보류', None, '곰돌이 킨더 한글 1단계', 'kinder_h1.ncp2', 'G', '소리펜',
     (3, 17, 434), '1~36', 36, 0, '—', '2020-02-11', '—', 1,
     740112, '18,000', None),
    (5, '완료', '새알교육', '곰돌이 베이비 1단계', 'baby_01.ncp2', 'N', '필기펜',
     (3, 17, 435), '1~40', 40, 726, '기본, action', '2020-02-24', '2020-07-17', 0,
     1488640, '708,700', ('746,000', 5)),
)

# 같은 코드(S/O/B)에 작업물(ncp2)이 여럿인 교재 — [복제] 상태(S13)용 `PC-110` `PC-112`
#   교원구몬-10 S0/O10/B1108 『영어 A』 = 학생용 · 교사용 · 필기펜
BOOKS_DUP = (
    (1, '완료', None, '영어 A', 'ENGLISH_A_BOOK', 'G', '소리펜',
     (0, 10, 1108), '1~400', 400, 1016, '기본, 게임(0x02)', '2012-12-21', '2023-06-21', 1,
     148372192, '1,216,000', None),
    (2, '완료', None, '영어 A', 'ENGLISH_A_BOOK_INSTRUCTOR', 'G', '소리펜',
     (0, 10, 1108), '1~400', 400, 2819, '기본, 게임(0x02)', '2012-12-21', '2023-06-08', 0,
     168691552, '2,819,000', None),
    (3, '진행중', None, '영어 A', '—', 'G', '필기펜',
     (0, 10, 1108), '1~400', 400, 2356, '기본', '2012-12-21', '2024-12-10', 0,
     0, '2,356,000', None),
    (4, '완료', None, '영어 2A', 'ENGLISH_2A_BOOK', 'G', '소리펜',
     (0, 10, 1107), '1~400', 400, 980, '기본', '2012-12-21', '2023-05-02', 0,
     141203040, '1,180,000', None),
)
WORK_DUP = {1: (1, 3), 2: (2, 3), 3: (3, 3)}      # No → (작업 n, 전체 N)

STATE_C = {'완료': ('#dcfce7', '#166534'), '진행중': ('#eef6ff', '#2563eb'),
           '보류': ('#fef3c7', '#92400e')}



def top(kind='전체', search='', cnt=None):
    """상단 전체 요약 한 줄 — 목록 기준으로 다시 계산된다.
    cnt — (편집 고객사, 상위, 하위) 를 직접 줄 때(줄 목록 Common-21 예시: 69곳 · 하위 51 `PC-365`)"""
    if kind == 'PDS3(Ncode)':
        n, bk, sym, gb = 3, 164, 18520, 0.9
        cost, listed = '\u20a921,600,000', '\u20a922,300,000'
    elif search:
        n, bk, sym, gb = 1, 114, 18482, 1.1
        cost, listed = '\u20a925,087,000', '\u20a926,187,000'
    else:
        n, bk, sym, gb = 11, 2269, 325723, 12.4
        cost, listed = '\u20a9312,400,000', '\u20a9326,900,000'
    dc = ''
    if cost != listed:
        dc = ('<span style="color:#b91c1c;margin-left:5px">(기준가 %s · 할인 −%s)</span>'
              % (listed, '\u20a914,500,000' if not kind.startswith('PDS3') else '\u20a9700,000'))
    scope = (('<span style="color:#2563eb">· 필터 적용 (전체 11곳 / 2,269권)</span>')
             if (kind != '전체' or search)
             else '<span style="color:#9ca3af">· 편집현황 장부에 있는 업체만 표시</span>')
    it = lambda k, v, c='#111827': ('<span>%s <b style="color:%s">%s</b></span>' % (k, c, v))
    return ('<div style="display:flex;gap:18px;flex-wrap:wrap;font-size:12.5px;color:#6b7280;'
            'margin-bottom:12px">%s%s%s%s'
            '<span>청구액 <b style="color:#2563eb">%s</b>%s'
            '<span style="color:#9ca3af;margin-left:5px" title="기본 단가 적용 120 / 편집 85 · '
            '고객사 단가는 고객사 관리에서 지정">· 고객사 단가 기준</span></span>%s</div>'
            % (it('편집 고객사', cnt[0] if cnt else n).replace(
                   '</b></span>', '</b><span style="margin-left:5px">(상위 %d · 하위 %d)</span></span>'
                   % ((cnt[1], cnt[2]) if cnt else ((2 if n > 3 else 0), 0))),
               it('편집 북코드', '{:,}'.format(bk)),
               it('총 심볼', '{:,}'.format(sym), '#2563eb'), it('리소스', '%.1fGB' % gb),
               cost, dc, scope))


def co_head(n):
    """WsCoHead — 「고객사 {n}곳」 + [＋ 고객사]"""
    return ('<div style="display:flex;align-items:center;gap:6px;padding:10px 12px;border-bottom:1px solid #eef0f4">'
            '<b style="font-size:14px">고객사</b><span style="font-size:11.5px;color:#6b7280">%d곳</span><span style="flex:1"></span>'
            '<span class="btn sm" style="background:#5f8ff0;color:#fff;border:0;padding:5px 10px;font-size:12px">＋ 고객사</span></div>' % n)


def left(sel_cust='웅진씽크빅', kind='전체', search='', empty=False):
    # 코드 종류 셀렉트(건수) `PC-310`
    ks = ('<div class="inp" style="display:flex;justify-content:space-between">%s<span style="color:#9ca3af">▾</span></div>'
          % {'전체': '전체 코드 종류 (71)', 'PDS3(Ncode)': 'PDS3 (Ncode) (46)', 'PDS2(Gcode)': 'PDS2 (Gcode) (27)'}.get(kind, kind))
    sv = ('<div class="inp" style="padding-right:28px">%s'
          '<span style="position:absolute;right:6px;top:50%%;transform:translateY(-50%%);'
          'color:#9ca3af;font-size:16px">×</span></div>' % search) if search else \
         '<div class="inp ph">고객사 · owner 검색</div>'
    rows = EDIT_CUSTS
    if kind == 'PDS3(Ncode)':
        rows = tuple(r for r in rows if r[2] == 'N')
    elif kind == 'PDS2(Gcode)':
        rows = tuple(r for r in rows if r[2] == 'G')
    if search:
        rows = tuple(r for r in rows if search in r[0])
    if empty:
        rows = ()
    if not rows:
        body = '<div style="font-size:12px;color:#9ca3af;padding:14px 6px;text-align:center">검색 결과가 없습니다.</div>'
    else:
        selr = cust_of(sel_cust)
        body = ''.join(co_item(nm, bk, on=(selr is not None and nm == selr[0]), kinds=('PDS3' if k == 'N' else 'PDS2',),
                               tags=('<span style="font-size:9.5px;background:#ecfdf5;color:#047857;border-radius:5px;padding:0 5px">신규</span>'
                                     '<span style="font-size:11px;color:#dc2626;margin-left:4px">삭제</span>') if add else '')
                       for nm, bk, k, _sym, add in rows)
    cnt = '%d곳 표시%s' % (len(rows), (' · %s 보유' % kind.replace('(', ' (')) if kind != '전체' else '')
    return ('<div class="card" style="align-self:start;padding:0">%s<div style="padding:10px">'
            '<div style="margin-bottom:8px">%s</div>'
            '<div style="position:relative;margin-bottom:8px">%s</div>'
            '<div style="font-size:11px;color:#6b7280;margin:0 0 6px 4px">%s</div>%s'
            '</div></div>' % (co_head(len(rows)), ks, sv, cnt, body))


def kpi_group(title, items, grow, accent=False):
    cells = ''
    for it in items:
        sub = ('<div style="font-size:10px;color:#9ca3af;margin-top:2px">%s</div>' % it[2]) \
            if len(it) > 2 and it[2] else ''
        cells += ('<div style="border:1px solid %s;border-radius:10px;padding:10px 12px;'
                  'background:%s;flex:1;min-width:0">'
                  '<div style="font-size:10.5px;color:#6b7280;white-space:nowrap">%s</div>'
                  '<div style="font-size:17px;font-weight:700;color:%s;white-space:nowrap">%s</div>'
                  '%s</div>'
                  % ('#a7f3d0' if accent else '#eef0f4', '#f0fdf9' if accent else '#fff',
                     it[0], '#065f46' if accent else '#111827', it[1], sub))
    return ('<div class="card" style="flex:%d;min-width:0"><div class="bd" style="padding:12px">'
            '<div style="font-size:11px;font-weight:700;color:%s;margin-bottom:8px">%s</div>'
            '<div style="display:flex;gap:8px">%s</div></div></div>'
            % (grow, '#065f46' if accent else '#6b7280', title, cells))


def basis_box(filtered=False, base_price=False, discount=True):
    """계산식 · 단가 근거 — 실물은 4블록 · maxHeight 70vh 스크롤."""
    if filtered:
        pg, sym, apply_amt = '220', '4,134', '110,000'
        sym_amt, listed, dc, dcp, cost, dcb = '4,134,000', '4,244,000', '158,500', '3.7', '4,085,500', '2'
    else:
        pg, sym, apply_amt = '15,410', '18,482', '7,705,000'
        sym_amt, listed, dc, dcp, cost, dcb = ('18,482,000', '26,187,000', '1,100,000',
                                               '4.2', '25,087,000', '2')
    if not discount:
        cost, dc = listed, None

    def line(label, detail, value, minus=False):
        return ('<tr><td style="padding:4px 0"><b>%s</b>'
                '<div style="font-size:10.5px;color:#6b7280">%s</div></td>'
                '<td style="padding:4px 0;text-align:right;font-family:ui-monospace,monospace;'
                'color:%s;white-space:nowrap">%s</td></tr>'
                % (label, detail, '#b91c1c' if minus else '#1e3a8a', value))

    calc = line('적용비용', 'Ncode 적용 %s × 500' % pg, '₩%s' % apply_amt)
    calc += line('편집·기능비', '심볼·기능 %s (항목별 단가 합)' % sym, '＋ ₩%s' % sym_amt)
    calc += line('기준가', '고객사 단가 기준 합계', '₩%s' % listed)
    if dc:
        calc += line('할인 (%s%%)' % dcp, '할인 적용 교재 %s건' % dcb, '− ₩%s' % dc, True)
    calc += ('<tr style="border-top:2px solid #bfdbfe">'
             '<td style="padding:7px 0;font-weight:700">청구액</td>'
             '<td style="padding:7px 0;text-align:right;font-weight:700;font-size:14px;'
             'color:#2563eb;font-family:ui-monospace,monospace">₩%s</td></tr>' % cost)

    rate_note = ('— 웅진씽크빅 전용 단가 (기본 500/1,000)' if not base_price
                 else '— 전사 기본 단가')
    ftag = ('<span style="color:#2563eb"> (필터 5건 기준)</span>') if filtered else ''

    return ('<div style="position:absolute;z-index:30;top:28px;left:0;width:430px;'
            'background:#fff;border:1px solid #e5e7eb;'
            'border-radius:10px;box-shadow:0 12px 32px rgba(15,23,42,.18);padding:14px;'
            'font-size:12px;color:#111827;text-align:left;line-height:1.6">'
            '<div style="font-weight:700;margin-bottom:2px">계산식 · 단가 근거</div>'
            '<div style="color:#9ca3af;margin-bottom:8px">단가는 3단계로 적용됩니다 — '
            '기본 단가 → 고객사 단가(고객사 관리) → 프로젝트 단가·할인(교재 편집 수정).</div>'

            '<div style="background:#f5f9ff;border:1px solid #bfdbfe;border-radius:8px;'
            'padding:9px 11px;margin-bottom:10px;color:#1e3a8a">'
            '<div style="font-weight:700;margin-bottom:5px">◼ 현재 집계 계산식%s</div>'
            '<table style="width:100%%;border-collapse:collapse;font-size:11.5px">%s</table>'
            '<div style="margin-top:6px;padding-top:6px;border-top:1px dashed #bfdbfe;'
            'color:#374151">적용 단가 <b>₩500</b>/페이지 · 편집 단가 <b>₩1,000</b>/심볼'
            '<span style="margin-left:6px;color:#6b7280">%s</span></div></div>'

            '<div style="font-weight:700;color:#111827;margin-bottom:4px">'
            '◼ 소리펜 변경후 단가 <span style="color:#dc2626">(전사 기본값)</span></div>'
            '<ul style="margin:0 0 6px;padding-left:16px;line-height:1.7">'
            '<li>적용 <b>₩500</b>/페이지 <span style="color:#9ca3af">(변경전 300)</span></li>'
            '<li>편집 <b>₩1,000</b>/심볼 <span style="color:#9ca3af">(변경전 900)</span></li>'
            '<li style="color:#9ca3af">전 고객사 공통(교원구몬·대교·웅진·YBM·크레버스 등). '
            '예외: 잉글리시에그 편집 변경전 600, 트윈클은 보드 단가'
            '(정규3장 50만·비정규1장 10만·코드재적용 장당 5만).</li></ul>'

            '<div style="border-top:1px solid #eef0f4;padding-top:8px;margin-bottom:2px;'
            'font-weight:700">◼ 개별 견적서 (참고)</div>'
            '<div style="font-weight:700;color:#2563eb;margin-bottom:2px">'
            '① 2026-07-16 · 양지사 플래너 4종</div>'
            '<ul style="margin:0 0 8px;padding-left:16px;line-height:1.7">'
            '<li>적용 <b>500원</b>/페이지 · 편집 <b>1,000~1,500원</b>/심볼 · '
            '노트서버 업로드 <b>10,000원</b>/건</li>'
            '<li style="color:#9ca3af">합계 ₩35,232,000 (VAT 별도)</li></ul>'
            '<div style="font-weight:700;color:#2563eb;margin-bottom:2px">'
            '② 2026-05-26 · 블루래빗 생생자연관찰</div>'
            '<ul style="margin:0 0 8px;padding-left:16px;line-height:1.7">'
            '<li>적용 <b>1,000원</b>/페이지 · 편집(기본) <b>2,000원</b>/심볼 · '
            '편집(프롬프트) <b>50,000원</b>/세션</li>'
            '<li style="color:#9ca3af">총 ₩30,514,000 (VAT 포함)</li></ul>'

            '<div style="border-top:1px solid #eef0f4;padding-top:8px;color:#374151;'
            'line-height:1.7"><div><b>정의</b></div>'
            '· 적용 = PDF 1페이지 당 (인쇄데이터에 Ncode 적용)<br>'
            '· 편집(기본) = <b>음원 재생 영역 1개 = 심볼</b> (mp3 개수와 다름)<br>'
            '· 프롬프트 = 대화(포코로) 세션 1개 당 · 별도 단가</div>'
            '<div style="text-align:right;margin-top:8px">'
            '<span class="lnk">닫기</span></div></div>'
            % (ftag, calc, rate_note))


def summary(filtered=False, base_price=False, discount=True, basis=False,
            unfilter=False, search='', share=False, nums=None):
    if nums:
        # 다른 고객사 예시(Common-21 전체 · 확장 언어 필터) 수치 `PC-344`
        bk, pg, s_sym, p_sym, sym = nums['bk'], nums['pg'], nums['s'], nums['p'], nums['sym']
        apply_amt, sym_amt, cost, dc = nums['apply'], nums['symamt'], nums['cost'], None
        listed, dcp = cost, '0'
    elif filtered:
        bk, pg, s_sym, p_sym, sym = '5', '220', '3,408', '726', '4,134'
        apply_amt, sym_amt, cost, dc = '₩110,000', '₩4,134,000', '₩4,085,500', '₩158,500'
        listed, dcp = '₩4,244,000', '3.7'
    else:
        bk, pg, s_sym, p_sym, sym = '114', '15,410', '17,756', '726', '18,482'
        apply_amt, sym_amt, cost, dc = ('₩7,705,000', '₩18,482,000', '₩25,087,000',
                                        '₩1,100,000')
        listed, dcp = '₩26,187,000', '4.2'
    if not discount and not nums:
        cost, dc = listed, None
    edit = kpi_group('편집량', (
        ('교재(책)·필터' if filtered else '교재(책)', bk, ''),
        ('TOTAL PAGE', pg, 'PDF 편집 대상'),
        ('소리펜 심볼 합', s_sym, ''), ('필기펜 심볼 합', p_sym, ''),
        ('심볼 합계', sym, '소리펜+필기펜')), 5)
    pay = kpi_group('정산', (
        ('적용비 (Ncode 적용)', apply_amt, '%sp × 500' % pg),
        ('편집·기능비', sym_amt, '심볼·기능 %s (항목별 단가)' % sym),
        ('청구액', cost, ('할인 −%s' % dc) if dc else '할인 없음')), 3, True)

    unit = '적용 - 500원/페이지 · 편집(기본) - 1,000원/심볼'
    tags = ''
    if base_price:
        tags += ('<span title="고객사 전용 단가가 없어 전사 기본 단가로 계산합니다." '
                 'style="font-size:11px;background:#f3f4f6;color:#6b7280;border-radius:5px;'
                 'padding:2px 7px;font-weight:700">기본 단가 (신규 교재 기준) : %s</span>' % unit)
    else:
        tags += ('<span style="font-size:11px;background:#fef3c7;color:#92400e;'
                 'border-radius:5px;padding:2px 7px;font-weight:700">'
                 '고객사 단가 (신규 교재 기준) : %s</span>'
                 '<span style="font-size:11px;color:#9ca3af">항목별 단가는 고객사 관리 참조</span>'
                 '<span style="font-size:11px;background:#eef6ff;color:#2563eb;'
                 'border-radius:5px;padding:2px 7px">프로젝트 단가·할인 2건</span>' % unit)
    if dc:
        tags += ('<span title="할인 적용 교재 2건 · 기준가 %s" '
                 'style="font-size:11px;background:#fee2e2;color:#b91c1c;border-radius:5px;'
                 'padding:2px 7px;font-weight:700">할인 −%s (%s%%)</span>'
                 % (listed, dc, dcp))
    tags += ('<span style="font-size:12.5px">청구액 '
             '<b style="color:#2563eb;font-size:15px">%s</b></span>' % cost)
    tags += ('<div style="position:relative">'
             '<span style="display:inline-grid;place-items:center;width:22px;height:22px;'
             'border-radius:50%%;border:1px solid #bfdbfe;background:%s;color:%s;'
             'font-weight:700;font-size:12px" title="계산식 · 단가 근거">?</span>%s</div>'
             % ('#2563eb' if basis else '#eff6ff', '#fff' if basis else '#2563eb',
                basis_box(filtered, base_price, discount) if basis else ''))
    if unfilter:
        tags += ('<span class="btn sm" style="margin-left:auto;color:#2563eb;'
                 'white-space:nowrap">%s</span>'
                 % (unfilter if isinstance(unfilter, str) else '필터 해제 (5/114)'))
    sv = ('<div class="inp" style="width:%dpx;padding-right:26px">%s'
          '<span style="position:absolute;right:6px;top:50%%;transform:translateY(-50%%);'
          'color:#9ca3af;font-size:14px">×</span></div>'
          % (280 if share else 240, search)) if search else \
         ('<div class="inp ph" style="width:%dpx">%s</div>'
          % (280 if share else 240,
             '교재명·NCP2명·사용고객사 검색' if share else '교재명·NCP2명 검색'))   # `PC-369` (옛 프로젝트명 `PC-282`)
    tags += ('<div style="position:relative;margin-left:%s">%s</div>'
             % ('8px' if unfilter else 'auto', sv))

    return ('<div style="display:flex;gap:10px;margin-bottom:12px;flex-wrap:wrap">%s%s</div>'
            '<div class="card" style="padding:10px 12px;margin-bottom:10px;font-size:12.5px;'
            'color:#374151;display:flex;gap:8px;align-items:center;flex-wrap:wrap">%s</div>'
            % (edit, pay, tags))


# 열 순서 `PC-369` `PC-370` — No · (사용 고객사) · 코드 · S/O/B · 교재명 · NCP2명 · 페이지 · 심볼 개수 ·
#   최초 등록일 · ncp2 최종수정 · 메모 · 정산 (청구액) · 복제
#   상태 열 · 프로젝트명 열 삭제(ncp2 파일명은 NCP2명 열) `PC-369` · 고객사 열은 전체 고객사 보기와 함께 삭제 `PC-371`
#   (옛: 타입 · 편집방식 · ncp2 크기 열 삭제 · 프로젝트명 열 `PC-282` · 옛 발급일 → 최초 등록일 `PC-284`)
HEAD3 = ('No', '코드', 'S/O/B', '교재명', 'NCP2명', '페이지', '심볼 개수',
         '최초 등록일', 'ncp2 최종수정', '메모', '정산 (청구액)')


def sob(s, o, b, ext=None):
    # ext = (실선 코드들, 점선 코드들) — S · O · B 칩 옆에 같은 칩 모양 [확장] {o} 를 **한 줄에** `PC-327`
    #   실선 = 이 교재에서 고른 확장 언어 코드(`PRJ-04` `PC-366`) — **둘까지**, 나머지는 +{n} `PC-359`
    #   점선 = 같은 사용 고객사가 그 슬롯 Book 을 따로 등록한 교재(옛 방식)
    chips = [('S', s, '#5f8ff0', False), ('O', o, '#14b8a6', False), ('B', b, '#8b5cf6', False)]
    more = ''
    if ext:
        chips += [('확장', x, '#0891b2', False) for x in ext[0][:2]]
        if len(ext[0]) > 2:
            more = ('<span title="%s" style="font-size:10.5px;color:#0891b2;font-weight:700;'
                    'margin-right:2px">+%d</span>'
                    % (' · '.join('O%d' % x for x in ext[0][2:]), len(ext[0]) - 2))
    out = ''
    for k, v, c, dash in chips:
        out += ('<span style="display:inline-flex;align-items:center;gap:3px;'
                'border:1px %s %s;border-radius:6px;padding:1px 5px 1px 1px;'
                'background:#fff;font-size:10.5px;margin-right:2px">'
                '<span style="background:%s;color:#fff;font-weight:700;font-size:9px;'
                'border-radius:4px;padding:1px 4px">%s</span>'
                '<span style="font-family:ui-monospace,monospace">%s</span></span>'
                % ('dashed' if dash else 'solid', '#67e8f9' if dash else '#e5e7eb',
                   '#a5d8e2' if dash else c, k, v))
    out += more
    if ext:
        for x in ext[1]:
            out += ('<span style="display:inline-flex;align-items:center;gap:3px;'
                    'border:1px dashed #67e8f9;border-radius:6px;padding:1px 5px 1px 1px;'
                    'background:#fff;font-size:10.5px;margin-right:2px">'
                    '<span style="background:#a5d8e2;color:#fff;font-weight:700;font-size:9px;'
                    'border-radius:4px;padding:1px 4px">확장</span>'
                    '<span style="font-family:ui-monospace,monospace">%s</span></span>' % x)
    return ('<span style="display:inline-flex;align-items:center;white-space:nowrap">%s</span>'
            % out)


def book_list(rows=None, share=False, filtered=False, empty=False, sort=None,
              hf=False, page=True, dup=False, work=None, extmap=None, total=114,
              klock=None, cu_f=None):
    # dup — 행 맨 끝 [복제] 열 `PC-112` · work — {No: (n, N)} 「작업 n/N」 배지 `PC-112`
    # extmap — {No: (실선 코드, 점선 코드)} S/O/B 칸의 [확장] 칩 `PC-327` `PC-359` · total — 페이지네이션 전체 건수
    # klock — PRJ-02 코드 종류 필터로 잠긴 코드 필터 값 · cu_f — 사용 고객사 필터에 걸린 값(하위 고객사 진입)
    cols = list(HEAD3)
    if share:
        cols.insert(1, '사용 고객사')       # 코드 왼쪽 `PC-370`
    if dup:
        cols.append('복제')
    th = ''
    for h in cols:
        k = {'교재명': 't', 'NCP2명': 'p', '최초 등록일': 'd'}.get(h)   # 정렬 — 프로젝트명 → NCP2명 `PC-369`
        mark = ''
        if k:
            if sort and sort[0] == k:
                mark = ('<span style="margin-left:3px;color:#2563eb">%s</span>'
                        % ('▲' if sort[1] == 1 else '▼'))
            else:
                mark = '<span style="margin-left:3px;color:#d1d5db">↕</span>'
        th += ('<th style="text-align:%s;%s">%s%s</th>'
               % ('left' if h == 'S/O/B' else 'center', 'cursor:pointer' if k else '', h, mark))
    fr = ''
    if hf:
        def fsel(v, w=62, lock=False, on=False):
            return ('<th style="padding:4px 6px;background:#fafbfc;'
                    'border-bottom:1px solid #eef0f4"><div class="inp" '
                    'style="min-width:%dpx;font-size:11px;padding:3px 6px;%s'
                    'display:flex;align-items:center;justify-content:space-between">%s'
                    '<span style="color:#9ca3af;font-size:9px">▾</span></div></th>'
                    % (w, 'background:#f3f4f6;color:#6b7280;' if lock else
                       ('border-color:#93c5fd;color:#1d4ed8;font-weight:700;' if on else ''), v))
        blank = ('<th style="padding:4px 6px;background:#fafbfc;'
                 'border-bottom:1px solid #eef0f4"></th>')
        # 머리글 아래 필터 — 열 순서와 같다 `PC-370` · 상태 필터는 상태 열과 함께 삭제 `PC-369`
        fr = '<tr>' + blank
        if share:
            fr += fsel(cu_f or '전체', 100, on=bool(cu_f))
        fr += fsel(klock, 58, True) if klock else fsel('전체', 58)
        # S/O/B 열에는 **Book 필터 콤보박스** 가 붙는다 `PC-052` `PC-057`
        fr += ('<th style="padding:4px 6px;background:#fafbfc;'
               'border-bottom:1px solid #eef0f4;text-align:left"><div class="inp" '
               'style="min-width:96px;font-size:11px;padding:3px 6px;'
               'display:flex;align-items:center;justify-content:space-between">'
               '<span style="color:#9ca3af">B 전체</span>'
               '<span style="color:#9ca3af;font-size:9px">&#9662;</span></div></th>')
        # 교재명 · NCP2명 · 페이지 · 심볼 개수 / 최초 등록일 · ncp2 최종수정 · 메모 · 정산 (· 복제)
        fr += blank * 4 + blank * (5 if dup else 4) + '</tr>'

    body = ''
    if empty:
        body = ('<tr><td colspan="%d" style="padding:24px;text-align:center;color:#9ca3af">'
                '결과 없음</td></tr>' % len(cols))
    else:
        for (no, _st, cu, t, fn, k, ty, (s, o, b), prange, pg, sym, mth, d, nmod,
             logs, by, amt, dc) in (rows or BOOKS):
            cell_cu = ''
            if share:
                if cu:
                    v = ('<span style="font-size:11px;background:#f3e8ff;color:#7e22ce;'
                         'border-radius:5px;padding:2px 7px;font-weight:700">%s</span>' % cu)
                else:
                    # 공용 코드인데 사용 고객사를 고르지 않았으면 상위 고객사 소유 `PC-392`
                    v = ('<span style="color:#9ca3af" title="사용 고객사를 고르지 않아 '
                         '상위 고객사 소유입니다">상위 소유</span>')
                cell_cu = ('<td style="font-size:11.5px;text-align:left;max-width:130px">%s</td>'
                           % v)
            # 같은 코드(S/O/B)에 작업물이 여럿이면 교재명 옆에 「작업 n/N」 `PC-110` `PC-112`
            wbadge = ''
            if work and no in work:
                wn, wc = work[no]
                wbadge = ('<span style="margin-left:5px;font-size:10px;background:#fff7ed;'
                          'color:#c2410c;border-radius:5px;padding:2px 6px;font-weight:700">'
                          '작업 %d/%d</span>' % (wn, wc))
            cell_dup = ''
            if dup:
                cell_dup = ('<td><span style="font-size:11px;border:1px solid #e5e7eb;'
                            'border-radius:6px;padding:3px 8px;background:#fff;color:#374151">'
                            '복제</span></td>')
            dcv = ''
            if dc:
                dcv = ('<div style="font-size:10px;color:#9ca3af;font-weight:400">'
                       '<s>₩%s</s> <span style="color:#dc2626;font-weight:700">−%d%%</span>'
                       '</div>' % (dc[0], dc[1]))
            # NCP2명 — casterN 에서 내보낸 ncp2 파일명(자동 · 직접 등록 가능) · 없으면 미연동-필기펜 `PC-369` `PC-397`
            ncp2 = (('<span style="color:#374151">%s</span>' % fn) if fn and fn != '—' else
                    '<span style="color:#d1d5db" title="ncp2 파일이 없습니다 — NCP2 없이 작업하는 필기펜 교재이거나, casterN 에서 아직 내보내지 않은 교재입니다">미연동-필기펜</span>')
            body += ('<tr>'
                     '<td style="color:#9ca3af;font-family:ui-monospace,monospace">%d</td>%s'
                     '<td><span style="font-size:11px;background:%s;color:%s;border-radius:5px;'
                     'padding:2px 7px;font-weight:700">%s</span></td>'
                     '<td style="text-align:left">%s</td>'
                     '<td style="font-weight:600;text-align:left;max-width:200px">%s%s</td>'
                     '<td style="text-align:left;max-width:220px;font-size:11px;'
                     'font-family:ui-monospace,monospace;word-break:break-all">%s</td>'
                     '<td>%s<div style="font-size:10px;color:#9ca3af">%dp</div></td>'
                     '<td style="font-weight:700;white-space:nowrap">%s</td>'
                     '<td style="font-size:11px;color:#6b7280">%s</td>'
                     '<td style="font-size:11px;color:%s">%s</td>'
                     '<td>%s</td>'
                     '<td style="color:#2563eb;font-weight:600;white-space:nowrap">₩%s%s</td>'
                     '%s</tr>'
                     % (no, cell_cu,
                        '#eef6ff' if k == 'N' else '#fef3c7',
                        '#2563eb' if k == 'N' else '#92400e', 'PDS3' if k == 'N' else 'PDS2',
                        sob(s, o, b, (extmap or {}).get(no)),
                        t, wbadge, ncp2,
                        prange, pg, '{:,}'.format(sym), d,
                        '#374151' if nmod != '—' else '#d1d5db', nmod,
                        ('<span style="font-size:11px;background:#eef6ff;color:#2563eb;'
                         'border-radius:5px;padding:2px 7px">%d</span>' % logs) if logs
                        else '<span style="color:#d1d5db">0</span>',
                        amt, dcv, cell_dup))
    pgn = ''
    if page and not empty:
        npg = max(1, (total + 49) // 50)
        nums = ''.join('<span style="min-width:24px;text-align:center;font-size:11.5px;'
                       'padding:3px 6px;border-radius:6px;border:1px solid %s;background:%s;'
                       'color:%s">%d</span>'
                       % ('#93c5fd' if n == 1 else '#e5e7eb', '#eef6ff' if n == 1 else '#fff',
                          '#2563eb' if n == 1 else '#6b7280', n) for n in range(1, min(3, npg) + 1))
        pgn = ('<div style="display:flex;align-items:center;justify-content:space-between;'
               'gap:10px;padding:10px 14px;border-top:1px solid #eef0f4;flex-wrap:wrap">'
               '<div style="font-size:12px;color:#6b7280">전체 '
               '<b style="color:#111827">%s</b>건 중 1~%d 표시'
               '<span class="inp" style="display:inline-flex;align-items:center;'
               'margin-left:8px;font-size:12px;padding:3px 6px;width:auto">50건씩 '
               '<span style="color:#9ca3af;font-size:9px;margin-left:4px">▾</span></span></div>'
               '<div style="display:flex;align-items:center;gap:4px">'
               '<span style="font-size:11.5px;padding:3px 7px;border-radius:6px;'
               'border:1px solid #e5e7eb;color:#d1d5db">«</span>'
               '<span style="font-size:11.5px;padding:3px 7px;border-radius:6px;'
               'border:1px solid #e5e7eb;color:#d1d5db">‹</span>%s'
               '<span style="font-size:11.5px;padding:3px 7px;border-radius:6px;'
               'border:1px solid #e5e7eb;color:%s">›</span>'
               '<span style="font-size:11.5px;padding:3px 7px;border-radius:6px;'
               'border:1px solid #e5e7eb;color:%s">»</span>'
               '<span style="font-size:11.5px;color:#9ca3af;margin-left:6px">1 / %d</span>'
               '</div></div>'
               % ('{:,}'.format(total), min(50, total), nums,
                  '#6b7280' if npg > 1 else '#d1d5db', '#6b7280' if npg > 1 else '#d1d5db',
                  npg))
    return ('<div class="card" style="padding:0;overflow:auto">'
            '<table style="text-align:center;min-width:1120px">%s%s%s</table>%s</div>'
            % ('<tr>' + th + '</tr>', fr, body, pgn))


def ext_chips(on=False, n=16):
    # 확장 언어 그룹 고객사 머리 — [전체] [🌐 확장 언어 n] `PC-344`
    def chip(lab, act, ext):
        if act:
            bd, bg, fg = ('#67e8f9', '#ecfeff', '#0e7490') if ext else ('#93c5fd', '#eef6ff', '#1d4ed8')
        else:
            bd, bg, fg = '#e5e7eb', '#fff', '#374151'
        return ('<span style="font-size:12px;padding:3px 10px;border-radius:999px;border:1px solid %s;'
                'background:%s;color:%s;font-weight:%s;white-space:nowrap">%s</span>'
                % (bd, bg, fg, '700' if act else '400', lab))
    return ('<span style="display:inline-flex;gap:4px">%s%s</span>'
            % (chip('전체', not on, False), chip('🌐 확장 언어 %d' % n, on, True)))


KIND_C2 = {'PDS3': ('#eef6ff', '#2563eb'), 'PDS2': ('#fef3c7', '#d97706'),
           'PDS4': ('#f3e8ff', '#7c3aed'), 'OID': ('#ccfbf1', '#0f766e')}


def guide():
    """고객사를 고르지 않은 첫 화면 오른쪽 — 안내만(전체 고객사 목록 없음) `PC-371` (옛 `PC-038` `PC-040`)"""
    return ('<div class="card" style="padding:16px"><div style="padding:48px 0;text-align:center;'
            'color:#9ca3af;font-size:12.5px">왼쪽에서 고객사를 고르거나 '
            '<span class="lnk" style="color:#2563eb">[＋ 고객사]</span>를 누르세요.</div></div>')


def crumb(sub):
    """하위 고객사로 들어오면 상세 위 「{상위} ▸ {하위}」 — [← 전체 고객사] 는 없앴다 `PC-293` `PC-371`"""
    return ('<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;font-size:12px">'
            '<span style="color:#6b7280"><span class="lnk">%s</span> ▸ '
            '<b style="color:#7e22ce">%s</b></span></div>' % sub)


def slot_tabs(tabs):
    """확장 언어 그룹 고객사 상세 위 탭 — [{고객사-owner} 교재 · n권] [🌐 확장 O{n} · n권] … `PC-362`
    tabs = ((라벨, 권수, 고른 탭), …) · 첫 칸 = 그룹 고객사 교재"""
    out = ''
    for i, (lab, n, on) in enumerate(tabs):
        if on:
            bd, bg, fg = '#93c5fd', '#eef6ff', '#2563eb'
        else:
            bd, bg, fg = '#e5e7eb', '#fff', ('#374151' if i == 0 else '#0e7490')
        out += ('<span style="font-size:12px;padding:4px 10px;border-radius:7px;border:1px solid %s;'
                'background:%s;color:%s;font-weight:%s;white-space:nowrap">%s · %d권</span>'
                % (bd, bg, fg, '700' if on else '400', lab, n))
    return ('<div style="display:flex;gap:4px;flex-wrap:wrap;margin-bottom:10px">%s</div>' % out)


def detail(sel_cust='웅진씽크빅', share=False, filtered=False, base_price=False, discount=True,
           list_empty=False, basis=False, unfilter=False, search='', sort=None,
           hf=False, toast3='', dup=True, work=None, rows=None, who=None, ext=None,
           nums=None, extmap=None, total=114, sub=None, tabs=None, klock=None,
           standalone=False):
    # who — (고객사, owner, (코드 종류 …)) · ext — None / 'all' / 'ext' (확장 언어 칩) `PC-344`
    # sub — (상위, 하위) 하위 고객사로 들어옴 `PC-293` · tabs — 확장 언어 슬롯 탭 `PC-362`
    # standalone — 교재 화면에서 [목록] 으로 돌아온 교재 목록(왼쪽 목록 없는 별도 화면) `PC-368`
    if who:
        name, own, kinds = who
    else:
        r = cust_of(sel_cust) or EDIT_CUSTS[6]
        name, own = r[0], r[0].rsplit('-', 1)[-1]
        kinds = ('PDS3' if r[2] == 'N' else 'PDS2',)
    ktags = ''.join('<span style="font-size:11px;background:%s;color:%s;border-radius:5px;'
                    'padding:2px 7px;font-weight:700">%s</span>'
                    % (KIND_C2[k][0], KIND_C2[k][1], k) for k in kinds)
    back = ('<span class="btn gho" style="padding:6px 12px">편집 프로젝트</span>'
            if standalone else '')
    # 교재에서 [목록] 으로 돌아오면 머리에도 「▸ {하위}」 `PC-368`
    subh = ('<div style="font-size:18px;font-weight:700;color:#7e22ce">'
            '<span style="color:#9ca3af;font-weight:400;margin-right:6px">▸</span>%s</div>'
            % sub[1]) if (standalone and sub) else ''
    head = ('<div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;flex-wrap:wrap">'
            '%s<div style="font-size:18px;font-weight:700">%s</div>%s'
            '<span style="font-size:11px;background:#eef2f7;color:#475569;border-radius:5px;'
            'padding:2px 7px;font-family:ui-monospace,monospace">owner %s</span>%s%s'
            '<div style="flex:1"></div>'
            '<span class="btn gho" style="margin-right:8px">초기화</span>'
            '<span class="btn pri">＋ 교재(책) 추가</span></div>'
            % (back, name, subh, own, ktags, ext_chips(ext == 'ext') if ext else ''))
    ts = ('<div class="toast" style="margin-bottom:10px">%s</div>' % toast3) if toast3 else ''
    top_ = ''
    if not standalone:
        top_ = (crumb(sub) if sub else '') + (slot_tabs(tabs) if tabs else '')
    return ('<div>%s%s%s%s%s</div>'
            % (top_, head, ts, summary(filtered, base_price, discount, basis, unfilter,
                                       search, share, nums),
               book_list(rows=rows, share=share, filtered=filtered, empty=list_empty,
                         sort=sort, hf=hf, page=not list_empty, dup=dup, work=work,
                         extmap=extmap, total=total, klock=klock,
                         cu_f=sub[1] if sub else None)))


# ── 확장 언어 그룹 고객사(Common-21) 예시 — `PC-344` `PC-362` `PC-327` ─────────────
#   옛 슬롯 고객사 「Common 추가 언어 슬롯-964」(16권) · 「-965」(12권) 는 왼쪽 목록에 나오지 않고
#   Common-21 을 고르면 오른쪽 상세 위 탭 [🌐 확장 O964] [🌐 확장 O965] 로 본다 `PC-362` (옛 ▶ 안 🌐 줄 `PC-344`)
#   하위 고객사 50곳 + 하위 등록만 한 고객사 1곳(0권 `PC-365`) = 「하위 51」 — 슬롯은 세지 않는다
#   (편집 데이터 기준: Common-21 396권 · 확장 언어 교재 16권 · 전북교육청 9권 · 슬롯-964 16권)
COMMON_WHO = ('Common-21', 21, ('PDS2', 'OID'))
COMMON_ALL = dict(bk='396', pg='71,124', s='413,595', p='0', sym='413,595',
                  apply='₩35,562,000', symamt='₩413,595,000', cost='₩449,157,000')
COMMON_EXT = dict(bk='16', pg='2,003', s='33,946', p='0', sym='33,946',
                  apply='₩1,001,500', symamt='₩33,946,000', cost='₩34,947,500')
COMMON_SUB = dict(bk='9', pg='976', s='16,089', p='0', sym='16,089',
                  apply='₩488,000', symamt='₩16,089,000', cost='₩16,577,000')
SLOT964 = dict(bk='16', pg='2,003', s='27,819', p='0', sym='27,819',
               apply='₩1,001,500', symamt='₩27,819,000', cost='₩28,820,500')


def _cb(no, cu, t, fn, b, pg, sym, d, nmod, logs=0, o=21):
    amt = '{:,}'.format(pg * 500 + sym * 1000)
    return (no, '완료', cu, t, fn, 'G', '소리펜', (3, o, b), '1~%d' % pg, pg, sym, '기본',
            d, nmod, logs, 0, amt, None)


CB = {
    1: _cb(1, '한국뉴베리', '루하의명작 (1-40권)', 'Luha_classic_01-40', 1, 1636, 1276,
           '2013-10-24', '2014-02-12', 1),
    14: _cb(14, '방교영 교수', '병원에서 통하는 러시아어 의료회화 데모',
            'Russian_medical_conversation_1', 27, 8, 214, '2026-02-10', '2026-02-13'),
    102: _cb(102, '전북교육청', '톡톡 누르면 배움이 쏙쏙 1', 'TOKTOK_Korean_Book_1-1', 262,
             106, 2125, '2025-04-30', '2025-07-22'),
    103: _cb(103, '전북교육청', '톡톡 누르면 배움이 쏙쏙 2', 'TOKTOK_Korean_Book_2-1', 263,
             98, 1438, '2025-04-30', '2025-07-22'),
    104: _cb(104, '전북교육청', '톡톡 누르면 배움이 쏙쏙 3', 'TOKTOK_Korean_Book_3-1', 264,
             120, 1803, '2025-04-30', '2025-07-22'),
    105: _cb(105, '전북교육청', '톡톡 누르면 배움이 쏙쏙 4', 'TOKTOK_Korean_Book_4-1', 265,
             132, 1940, '2025-04-30', '2025-07-22', 2),
    106: _cb(106, '전북교육청', '톡톡 누르면 배움이 쏙쏙 5', 'TOKTOK_Korean_Book_5-1', 266,
             112, 1758, '2025-04-30', '2025-07-22'),
    115: _cb(115, '에듀윈드', '영재쌤과 함께하는 쉬운 한국어_학교생활편', 'yjkor01_1', 275,
             113, 1902, '2025-08-12', '2025-09-25'),
    160: _cb(160, '현대미포조선', '외국인근로자용 한국어 안전교육교재', 'HD_SafetytrainingBook', 511,
             157, 3120, '2025-01-02', '2025-02-06'),
    170: _cb(170, '충남교육청', '어서와 한국 학교는 처음이지', 'CNE_KOREAN', 602,
             200, 2654, '2021-11-25', '2021-12-10'),
}
# 전체 보기 — 확장 언어 교재와 아닌 교재가 섞여 있다(목록 일부)
COMMON_ROWS_ALL = (CB[1], CB[14], CB[102], CB[105])
# 확장 언어만 — 16권 중 일부
COMMON_ROWS_EXT = (CB[14], CB[102], CB[103], CB[105], CB[115], CB[160], CB[170])
# 하위 고객사 전북교육청으로 들어옴 — 9권 중 일부 `PC-293` `PC-368`
COMMON_ROWS_SUB = (CB[102], CB[103], CB[104], CB[105], CB[106])
# No → (실선 = 교재에서 고른 확장 언어 코드, 점선 = 같은 사용 고객사가 슬롯 Book 을 따로 등록) `PC-327`
#   B265 는 교재 편집(PRJ-04)에서 O964 · O965 · O966 · O967 을 고른 예 — 칩은 둘까지 + 2 `PC-366` `PC-359`
#   나머지는 옛 방식(따로 등록)
COMMON_EXTMAP = {14: ((), (964,)), 102: ((), (964, 965)), 103: ((), (964, 965)),
                 104: ((), (964, 965)), 105: ((964, 965, 966, 967), ()),
                 106: ((), (964, 965)), 115: ((), (964, 965)), 160: ((), (964, 965)),
                 170: ((), (964,))}
# 확장 슬롯 탭 [🌐 확장 O964] 를 고른 화면 — 슬롯 고객사 「Common 추가 언어 슬롯-964」 교재(편집 데이터 그대로)
SLOT_WHO = ('Common 추가 언어 슬롯-964', 964, ('PDS2',))
SLOT_ROWS = (_cb(1, '방교영 교수', '병원에서 통하는 러시아어 의료회화 데모', 'Russian medical conversation 2',
                 27, 8, 97, '2026-02-10', '2026-02-13', o=964),
             _cb(2, '전북교육청', '톡톡 누르면 배움이 쏙쏙 1', 'TOKTOK_Korean_Book_1-2', 262, 106, 1844,
                 '2025-04-30', '2025-07-22', o=964),
             _cb(3, '전북교육청', '톡톡 누르면 배움이 쏙쏙 2', 'TOKTOK_Korean_Book_2-2', 263, 98, 1186,
                 '2025-04-30', '2025-07-22', o=964),
             _cb(4, '전북교육청', '톡톡 누르면 배움이 쏙쏙 3', 'TOKTOK_Korean_Book_3-2', 264, 120, 1537,
                 '2025-04-30', '2025-07-22', o=964),
             _cb(5, '전북교육청', '톡톡 누르면 배움이 쏙쏙 4', 'TOKTOK_Korean_Book_4-2', 265, 132, 1660,
                 '2025-04-30', '2025-07-22', o=964))


def common_tabs(i=0):
    return (('Common-21 교재', 396, i == 0), ('🌐 확장 O964', 16, i == 1), ('🌐 확장 O965', 12, i == 2))


# 줄 목록 — (고객사, 권수, 코드 종류, 하위 수) · 가나다순(영문 먼저) · 슬롯 고객사 3곳은 빠진다 `PC-362`
TOP_ROWS = (('Cake-1009', 52, ('PDS3',), 0), ('Common-21', 396, ('PDS2', 'OID'), 51),
            ('가쿠쇼-1022', 73, ('PDS3',), 0), ('교원구몬-10', 298, ('PDS2', 'PDS3'), 0),
            ('웅진씽크빅-17', 114, ('PDS2', 'OID'), 0))
# 하위 고객사 — 교재 소유 고객사 + 하위 등록만 한 고객사(교재 없으면 0권) `PC-365`
COMMON_SUBS = (('ABC 어학원', 0), ('EBS', 1), ('LG U+', 50), ('NeoLAB', 49), ('The M', 1),
               ('Tranwisdom', 1), ('YBM', 6))


def co_item(label, n, on=False, sub=False, fold=None, sub_n=0, kinds=(), tags='', tip=''):
    """고객사 관리 · App Key 관리와 같은 줄 — ▶ · 이름 · 하위 n · 권수 배지 / 둘째 줄 코드 종류 `PC-294`"""
    arrow = ('<span style="width:12px;color:#6b7280;font-size:10px">%s</span>' % fold) if fold else \
        ('' if sub else '<span style="width:12px"></span>')
    subb = ('<span style="font-size:10px;background:#f3f4f6;color:#6b7280;border-radius:5px;'
            'padding:1px 6px;white-space:nowrap">하위 %d</span>' % sub_n) if sub_n else ''
    kt = ''.join('<span style="font-size:9.5px;background:%s;color:%s;font-weight:700;'
                 'border-radius:5px;padding:0 5px;margin-right:3px">%s</span>'
                 % (KIND_C2[k][0], KIND_C2[k][1], k) for k in kinds)
    line2 = ('<div style="margin:3px 0 0 18px">%s</div>' % kt) if kt else ''
    return ('<div style="padding:%s;border-radius:8px;background:%s;margin-bottom:2px"%s>'
            '<div style="display:flex;align-items:center;gap:5px">%s'
            '<span style="flex:1;min-width:0;white-space:nowrap;overflow:hidden;'
            'text-overflow:ellipsis;font-size:%s;font-weight:%s;color:%s">%s</span>%s'
            '<span style="font-size:10.5px;background:%s;color:%s;border-radius:999px;'
            'padding:1px 7px;font-family:ui-monospace,monospace">%s</span></div>%s</div>'
            % ('5px 8px' if sub else '7px 8px', '#eef6ff' if on else 'transparent',
               (' title="%s"' % tip) if tip else '',
               arrow, '12px' if sub else '13px', '700' if (on or not sub) else '400',
               '#1d4ed8' if on else '#111827', label, subb + tags,
               '#dbeafe' if on else '#f3f4f6', '#1d4ed8' if on else '#6b7280',
               '{:,}'.format(n), line2))


def left_rows(search='', open_common=True, sel='Common-21', sub_sel=None):
    """줄 목록 왼쪽 — 확장 언어 슬롯 고객사는 왼쪽에 두지 않는다(오른쪽 탭) `PC-362`
    sub_sel — 고른 하위 고객사(전북교육청 등) `PC-293`"""
    sv = ('<div class="inp" style="padding-right:28px">%s'
          '<span style="position:absolute;right:6px;top:50%%;transform:translateY(-50%%);'
          'color:#9ca3af;font-size:16px">×</span></div>' % search) if search else \
         '<div class="inp ph">고객사 · owner 검색</div>'
    rows = TOP_ROWS
    if search:
        rows = tuple(r for r in rows if search.lower() in r[0].lower())
    more = ('<div style="font-size:11px;color:#9ca3af;padding:3px 8px">%s</div>')
    body = ''
    for nm, bk, kinds, subn in rows:
        opened = open_common and nm == 'Common-21'
        body += co_item(nm, bk, on=(nm == sel and not sub_sel),
                        fold=('▼' if opened else '▶') if subn else None,
                        sub_n=subn, kinds=kinds)
        if opened:
            kids = ''.join(co_item(l, n, sub=True,
                                   tip=('%s — 교재 %d권' % (l, n))) for l, n in COMMON_SUBS)
            if sub_sel:
                kids += more % '⋯ 하위 고객사 40곳 (가나다순)'
                kids += co_item(sub_sel[0], sub_sel[1], on=True, sub=True)
                kids += more % '⋯ 하위 고객사 3곳 더'
            else:
                kids += more % '⋯ 하위 고객사 44곳 더 (가나다순)'
            body += ('<div style="margin:0 0 4px 14px;border-left:2px solid #e5e7eb;'
                     'padding-left:6px">%s</div>' % kids)
    n = len(rows) if search else 69
    return ('<div class="card" style="align-self:start;padding:0">%s<div style="padding:10px">'
            '<div style="margin-bottom:8px"><div class="inp" style="display:flex;'
            'justify-content:space-between">전체 코드 종류 (69)<span style="color:#9ca3af">▾</span>'
            '</div></div>'
            '<div style="position:relative;margin-bottom:8px">%s</div>'
            '<div style="font-size:11px;color:#6b7280;margin:0 0 6px 4px">%d곳 표시</div>%s'
            '</div></div>' % (co_head(n), sv, n, body))


def common_view(ext='all', search='', left_open=True, tab=0, sub=None):
    """Common-21 을 고른 화면 `PC-344` `PC-362`
    ext — 'all' [전체] / 'ext' [🌐 확장 언어 16] · tab — 0 그룹 고객사 교재 / 1 🌐 확장 O964
    sub — 하위 고객사 이름(전북교육청)으로 들어옴 `PC-293`"""
    # 상단 요약 — 줄 목록 69곳(슬롯 고객사 제외) · 하위 51(하위 등록 0권 포함 `PC-365` · 슬롯 제외 `PC-362`)
    cnt = (1, 1, 51) if search else (69, 2, 51)
    if tab == 1:
        # 확장 슬롯 탭 — 슬롯 고객사 교재(확장 언어 칩 · [확장] 칩 없음 — 그룹 기본 코드 교재가 아니다)
        return content(left_html=left_rows(search, left_open), search=search, cnt=cnt, who=SLOT_WHO, share=True,
                       base_price=True, discount=False, nums=SLOT964, rows=SLOT_ROWS,
                       total=16, tabs=common_tabs(1))
    if sub:
        return content(left_html=left_rows(search, True, sub_sel=(sub, 9)), search=search, cnt=cnt,
                       who=COMMON_WHO,
                       ext='all', share=True, base_price=True, discount=False, filtered=True,
                       unfilter='필터 해제 (9/396)', nums=COMMON_SUB, rows=COMMON_ROWS_SUB,
                       extmap=COMMON_EXTMAP, total=9, hf=True, sub=('Common-21', sub),
                       tabs=common_tabs(0))
    on = (ext == 'ext')
    return content(left_html=left_rows(search, left_open), search=search, cnt=cnt, who=COMMON_WHO, ext=ext,
                   share=True, base_price=True, discount=False, filtered=on,
                   unfilter='필터 해제 (16/396)' if on else False,
                   nums=COMMON_EXT if on else COMMON_ALL,
                   rows=COMMON_ROWS_EXT if on else COMMON_ROWS_ALL,
                   extmap=COMMON_EXTMAP, total=16 if on else 396, tabs=common_tabs(0))


def standalone_sub(sub='전북교육청'):
    """교재 화면에서 [목록] 으로 돌아온 교재 목록 — 왼쪽 목록 없이 머리 「Common-21 ▸ {하위}」 `PC-368`"""
    return detail(who=COMMON_WHO, ext='all', share=True, base_price=True, discount=False,
                  filtered=True, unfilter='필터 해제 (9/396)', nums=COMMON_SUB,
                  rows=COMMON_ROWS_SUB, extmap=COMMON_EXTMAP, total=9, hf=True,
                  sub=('Common-21', sub), standalone=True)


def content(sel_cust='웅진씽크빅', kind='전체', search='', left_empty=False, nosel=False,
            share=False, filtered=False, base_price=False,
            discount=True, list_empty=False, toast='', top_row=True,
            basis=False, unfilter=False, bsearch='', sort=None, hf=False, toast3='',
            dup=True, work=None, rows=None, left_html=None, who=None, ext=None,
            nums=None, extmap=None, total=114, sub=None, tabs=None, cnt=None):
    # left_html — 줄 목록(상위 ▶ 하위)으로 그린 왼쪽 `PC-294` `PC-362`
    # nosel — 고객사를 고르지 않은 첫 화면: 오른쪽은 안내만 `PC-371`
    head = top(kind, search, cnt) if top_row else ''
    klock = None
    if kind != '전체':
        klock = 'PDS3' if kind.startswith('PDS3') else 'PDS2'
    return (toast + head
            + '<div style="display:flex;gap:16px;align-items:flex-start">'
              '<div style="width:280px;flex-shrink:0">%s</div>'
              '<div style="flex:1;min-width:0">%s</div></div>'
            % (left_html or left('' if nosel else sel_cust, kind, search, left_empty),
               guide() if nosel else
               detail(sel_cust=sel_cust, share=share, filtered=filtered, base_price=base_price,
                      discount=discount, list_empty=list_empty, basis=basis, unfilter=unfilter,
                      search=bsearch, sort=sort, hf=hf, toast3=toast3, dup=dup, work=work,
                      rows=rows, who=who, ext=ext, nums=nums, extmap=extmap, total=total,
                      sub=sub, tabs=tabs, klock=klock)))


OWNER_OPTS = (('N', 3, 306), ('N', 3, 307), ('G', 0, 88))


def prj05(step='cust', picked=0, direct=False):
    """편집 고객사 추가 모달 — step: cust(미선택) / owner(칩 선택) / none(할당 코드 없음)"""
    co = '- 고객사 선택 (536곳) -' if step == 'cust' else ('시원스쿨' if direct else '대교')
    body = field('고객사 * (고객사 관리 등록 고객사)', sel(co, ph=(step == 'cust')))
    if step == 'owner':
        chips = ''
        for i, (k, s, o) in enumerate(OWNER_OPTS):
            on = (i == picked)
            chips += ('<span style="display:inline-flex;align-items:center;gap:5px;'
                      'border:1px solid %s;background:%s;border-radius:9px;padding:5px 8px">'
                      '<span style="font-size:9px;font-weight:700;color:#fff;border-radius:5px;'
                      'padding:1px 5px;background:%s">%s</span>%s%s</span>'
                      % ('#93c5fd' if on else '#e5e7eb', '#eef6ff' if on else '#fff',
                         '#2563eb' if k == 'N' else '#d97706',
                         'N(PDS3)' if k == 'N' else 'G(PDS2)', sc('S', s), sc('O', o)))
        body += ('<div style="margin-top:12px">'
                 '<div style="font-size:12px;color:#6b7280;margin-bottom:6px">'
                 'Owner 코드 <span style="color:#dc2626">*</span> '
                 '<span style="color:#9ca3af">· 3개 중 선택</span></div>'
                 '<div style="display:flex;flex-wrap:wrap;gap:8px">%s</div>'
                 '<p style="font-size:11.5px;color:#9ca3af;margin:8px 0 0">선택한 Owner 코드가 '
                 '<b>편집 관리</b> 대상이 되어 코드 프로젝트·SOBP 맵에서 <b>편집</b> 플래그로 '
                 '표시됩니다.</p></div>' % chips)
    elif step == 'none':
        # 코드 할당은 SOBP 맵에서만 — 직접 입력 없음 `PC-045`
        body += ('<div style="margin-top:12px;background:#fef2f2;border:1px solid #fecaca;border-radius:9px;'
                 'padding:11px 13px;font-size:12.5px;color:#991b1b;line-height:1.7">'
                 '🚫 <b>시원스쿨</b> 는 아직 <b>할당된 코드가 없습니다.</b>'
                 '<div style="margin-top:4px;color:#7f1d1d">코드 할당은 <b>[SOBP 맵]</b> 에서만 합니다. '
                 '먼저 SOBP 맵에서 이 고객사에 코드를 할당한 뒤 다시 추가하세요.</div>'
                 '<div style="margin-top:8px;font-size:12px;font-weight:700;color:#b91c1c">SOBP 맵으로 이동 →</div></div>')
    # 옛 'base'(기본 코드 미정 안내 `PC-349`)는 없앴다 `PC-357`
    ok = (step == 'owner')
    return ('<div class="ovl"><div class="mdl">'
            '<div class="mh"><div class="mt">편집 고객사 추가 '
            '<span class="tag">PRJ-05</span></div><div class="mx">✕</div></div>%s'
            '<p style="font-size:11.5px;color:#9ca3af;margin:12px 0 0">추가 후 우측 상세에서 '
            '<b>＋교재(책) 추가</b>로 편집 교재를 등록하세요.</p>'
            '<div class="mf"><div class="btn gho">취소</div>'
            '<div class="btn %s">추가</div></div></div></div>'
            % (body, 'pri' if ok else 'dis'))


def sc(k, v):
    c = {'S': '#5f8ff0', 'O': '#14b8a6'}[k]
    return ('<span style="display:inline-flex;align-items:center;gap:5px;border:1px solid #e5e7eb;'
            'border-radius:8px;padding:2px 6px 2px 2px;background:#fff;font-size:12px">'
            '<span style="background:%s;color:#fff;font-weight:700;font-size:10.5px;'
            'border-radius:6px;padding:2px 6px;min-width:12px;text-align:center">%s</span>'
            '<span style="font-family:ui-monospace,monospace;color:#111827">%s</span></span>'
            % (c, k, v))


def alertbox(msg):
    return ('<div class="ovl"><div class="mdl">'
            '<div class="mh"><div class="mt">확인</div><div class="mx">✕</div></div>'
            '<div style="font-size:13px;color:#374151;line-height:1.7">%s</div>'
            '<div class="mf"><div class="btn pri">확인</div></div></div></div>' % msg)


def confirmbox(msg):
    return ('<div class="ovl"><div class="mdl">'
            '<div class="mh"><div class="mt">확인</div><div class="mx">✕</div></div>'
            '<div style="font-size:13px;color:#374151;line-height:1.7">%s</div>'
            '<div class="mf"><div class="btn gho">취소</div>'
            '<div class="btn dan">삭제</div></div></div></div>' % msg)


NAV2 = [('고객사 줄', '클릭', '<code>PRJ-03</code>', '우측 상세가 그 고객사로 바뀐다'),
        ('발급 코드 확인', '이동', '<code>PRJ-01</code>', '코드 프로젝트'),
        ('코드 위치 확인', '이동', '<code>SOB-01</code>', 'SOBP 맵')]

H2 = 1240


def build2():
    B = []

    B.append((
        'S1', '첫 화면 — 고객사 선택 안내', '기본',
        '좌 고객사 <b>줄 목록</b>(고객사 관리 · App Key 관리와 같은 줄 — 이름 <b>「고객사-owner」</b> <code>PC-362</code> · 하위 n · 권수 배지 / 둘째 줄 코드 종류, 심볼 막대 없음 <code>PC-294</code>) + '
        '우 <b>안내만</b> — <b>왼쪽에서 고객사를 고르거나 [＋ 고객사]를 누르세요.</b> <code>PC-371</code>. '
        '<b>특정 고객사를 미리 고르지 않는다</b>. 옛 <b>전체 고객사 교재 목록</b>(모든 고객사 교재를 합친 조회 전용 표 · 고객사 열 · 고객사 필터 '
        '<code>PC-038</code> <code>PC-040</code>)과 상세 위 <b>[← 전체 고객사]</b> 는 없앴다 — 교재는 고객사를 골라서만 본다. '
        '상단 한 줄은 <b>지금 목록 기준</b> 집계이며 청구액은 <b>고객사 단가</b>로 계산한다 '
        '<code>P-16</code>.',
        frame('PRJ-02', '편집 프로젝트', content(nosel=True), height=H2 - 500),
        [('안내', '표시', '—',
          '<b>왼쪽에서 고객사를 고르거나 [＋ 고객사]를 누르세요.</b> — 전체 고객사 목록 없음 <code>PC-371</code>'),
         ('안내 안 [＋ 고객사]', '클릭', 'S7 <code>PRJ-05</code>', '왼쪽 머리의 [＋ 고객사] 와 같다'),
         ('좌측 고객사 줄', '클릭', '<code>PRJ-03</code> S1', '그 고객사의 교재별 상세로 들어간다(수정 가능) · 상세 위 [← 전체 고객사] 없음 <code>PC-371</code>'),
         ('좌측 하위 고객사 줄', '클릭', '<code>PRJ-03</code> S16',
          '상위 고객사 상세를 그 사용 고객사로 걸러 연다 · 상세 위 <b>{상위} ▸ {하위}</b> 만 <code>PC-293</code> <code>PC-371</code>'),
         ('고객사 이름', '표시', '—',
          '<b>「고객사-owner」</b> — 이미 「-owner」 로 끝나면 그대로(예: Common-21) <code>PC-362</code>'),
         ('URL ?owner={n}', '진입', '해당 고객사 상세',
          '<code>SOB-01</code> [✏️ 편집으로 이동 →] 은 그 고객사로 바로 연다'),
         ('상단 요약', '표시', '—',
          '편집 고객사 {n} <b>(상위 {n} · 하위 {n})</b> · 편집 북코드 · 총 심볼 · 리소스 · <b>청구액</b>(할인 있으면 기준가·할인 표기) <code>PC-293</code> — 하위에는 하위 등록만 한 고객사도 센다 <code>PC-365</code>'),
         ('범위 안내', '표시', '—', '<b>· 편집현황 장부에 있는 업체만 표시</b>'),
         ('[＋ 고객사]', '클릭', 'S7 <code>PRJ-05</code>', '왼쪽 칸 머리 「고객사 {n}곳」 오른쪽 파란 버튼'),
         ('고객사 줄', '클릭', '우측 상세 교체', '오른쪽 배지 = 교재(권) 수 · 심볼 수는 목록에 두지 않는다(고르면 오른쪽 집계) <code>PC-294</code>'),
         ('정렬', '자동', '가나다순', '고객사명 오름차순'),
         ('<code>SOB-01</code> 에서 진입', '자동', '해당 고객사 선택',
          '[✏️ 편집으로 이동 →] 로 오면 그 Owner 의 고객사가 선택된 상태로 열린다')] + NAV2))

    B.append((
        'S2', '코드 종류 필터 · 고객사 상세', '필터',
        '<code>P-02</code> <code>PC-037</code> — 코드 종류는 <b>셀렉트</b>(전체 코드 종류 · PDS2 · PDS3 · PDS4 · OID, 항목마다 고객사 수) <code>PC-310</code>. 코드 종류는 교재 행의 <b>(종류값, Section)</b> 으로 판별한다 — '
        '<b>OID</b>(옛 IDS 포함)로 작업한 교재도 여기서 걸러 본다. '
        '고르면 목록뿐 아니라 <b>상단 요약 · 카드 권수 · 우측 상세 집계</b>가 모두 '
        '그 종류의 교재만으로 다시 계산된다.',
        frame('PRJ-02', '편집 프로젝트',
              content(sel_cust='시원스쿨', kind='PDS3(Ncode)', filtered=True), height=H2 - 120),
        [('코드 종류 셀렉트', '선택', '목록·집계 재계산', '교재(행) 단위로 걸린다'),
         ('표시 수', '자동', '—', '<b>3곳 표시 · PDS3(Ncode) 보유</b>'),
         ('OID 필터', '클릭', 'OID 보유 고객사',
          'OID 로 작업한 교재를 가진 고객사만 — <b>book 미분할</b> 교재도 포함된다 '
          '(예: 한솔교육-25 『Ready Readers Book』·『신기한 영어나라』)'),
         ('고객사 배지', '자동', '—', '<b>PDS3 · PDS2 · PDS4 · OID</b> 라벨로 표시'),
         ('줄 권수 배지', '자동', '—', '그 종류 교재 권수'),
         ('범위 안내', '자동', '—', '<b>· 필터 적용 (전체 11곳 / 2,269권)</b> 파랑'),
         ('우측 상세', '자동', '같은 필터 적용', '상세 목록·정산도 그 종류만')] + NAV2))

    B.append((
        'S3', '고객사 · owner 검색', '필터',
        '<b>고객사명과 owner 번호</b>를 함께 찾는다. 입력하면 오른쪽에 <b>×</b> 가 나타나고, '
        '누르면 검색어가 지워진다.',
        frame('PRJ-02', '편집 프로젝트',
              content(sel_cust='웅진씽크빅', search='웅진', filtered=True), height=H2 - 260),
        [('검색', '입력', '목록·집계 재계산', '고객사명 + owner'),
         ('×', '클릭', '검색 해제', 'S1 로 복귀'),
         ('범위 안내', '자동', '—', '검색도 <b>필터 적용</b> 으로 친다')] + NAV2))

    B.append((
        'S4', '검색 결과 없음', '빈 상태',
        '조건에 맞는 고객사가 없을 때. 목록 자리에 <b>검색 결과가 없습니다.</b> 만 남는다. '
        '<b>우측 상세는 이전 선택을 그대로 유지</b>한다.',
        frame('PRJ-02', '편집 프로젝트',
              content(search='없는업체', left_empty=True), height=H2 - 300),
        [('목록', '표시', '—', '<b>검색 결과가 없습니다.</b>'),
         ('우측 상세', '—', '유지', '선택이 풀리지 않는다'),
         ('해제', '×  클릭', 'S1', '')] + NAV2))

    B.append((
        'S5', '사용자 추가 항목 — 신규 · 삭제', '분기',
        '<code>PRJ-05</code> 로 직접 추가한 고객사에는 <b>신규</b> 배지가 붙고 '
        '<b>삭제</b> 를 쓸 수 있다. <b>편집 장부에서 온 항목은 삭제할 수 없다.</b>',
        frame('PRJ-02', '편집 프로젝트', content(sel_cust='시원스쿨'), height=H2),
        [('신규 배지', '표시', '—', '이 화면에서 추가한 항목만'),
         ('[삭제]', '클릭', 'S11 확인창',
          '그 고객사·<b>추가한 교재</b>·<b>SOBP 맵 편집 표시</b>가 함께 사라진다 <code>PC-075</code>'),
         ('장부 항목', '—', '<b>삭제 없음</b>', '삭제 표시 자체가 나오지 않는다')] + NAV2))

    B.append((
        'S6', 'PRJ-05 · 확장 언어 그룹 고객사 — 확장 코드만 뺀다', '모달',
        '<code>PC-349</code> <code>PC-357</code> — 확장 언어 그룹은 <b>고객사당 하나</b>(기본 코드 1개)다 <code>PC-373</code>. 그룹 고객사를 고르면 '
        '<b>확장 코드만</b> 버튼에서 빠지고, 그룹의 <b>기본 코드</b>가 버튼으로 나오며 끝에 <b>[기본]</b> 칩이 붙는다. '
        '그룹 밖 코드는 <b>단독(전용) 코드</b>로 칩 없이 그대로 나온다. 옛 「기본 코드 미정」 안내는 없앴다 — 그룹은 고객사 관리에서 기본 코드를 골라 만든다. '
        '자세한 규칙은 <code>PRJ-05</code> S5.',
        frame('PRJ-02', '편집 프로젝트', content(),
              overlay=p05_modal('(유한)언어테스트', p05_owner_block(picked=4, opts=(('N', 0, 4, (5, 6)), ('N', 0, 7), ('N', 0, 20))), ok=True),
              height=H2),
        [('Owner 코드 버튼', '표시', '<b>확장 코드만 뺀다</b>',
          '예: <b>N(PDS3) S0 O4 [기본]</b> · <b>N(PDS3) S0 O7</b> · <b>N(PDS3) S0 O20</b>(O7 · O20 = 칩 없는 단독 코드) — 확장 O5 · O6 은 나오지 않는다 · 기본은 고객사당 1개 <code>PC-357</code> <code>PC-373</code>'),
         ('[기본]', 'hover', '툴팁', '<b>확장 언어 그룹 기본 코드 · 슬롯 1~4 · 확장 O{n} · O{n}</b>'),
         ('기본 코드 미정 안내', '—', '<b>없음</b>', '그룹은 기본 코드를 골라 만들므로 기본 코드가 없는 그룹이 없다 <code>PC-357</code>'),
         ('[추가]', '클릭', 'S1 목록', '고른 코드로 고객사가 목록에 올라간다')]))

    B.append((
        'S7', 'PRJ-05 · 편집 고객사 추가 — 고객사 선택', '모달',
        '편집 장부에 없는 고객사를 편집 대상으로 올린다. <b>수정 기능은 없다</b>(추가 전용). '
        '먼저 <code>MEM-01</code> 에 등록된 고객사를 고른다. '
        '고르기 전에는 <b>[추가]</b> 가 눌리지 않는다.',
        frame('PRJ-02', '편집 프로젝트', content(), overlay=prj05('cust'), height=H2),
        [('고객사 * (고객사 관리 등록 고객사)', '선택', 'S8 · S9 · S6',
          '자리표시 <b>- 고객사 선택 ({n}곳) -</b> · <code>MEM-01</code> 등록 고객사 전부(확장 언어 슬롯 고객사 제외 <code>PC-345</code>) · 가나다 정렬 · 사업 종료는 「(사업 종료)」 · '
          '0곳이면 <b>등록된 고객사가 없습니다 — 고객사 관리에서 먼저 등록하세요.</b>'),
         ('[추가]', '—', '비활성', '고객사·Owner 를 모두 골라야 활성'),
         ('[추가]', '강제 실행', '확인창',
          '<b>고객사 관리에 등록된 고객사를 선택하세요.</b>'),
         ('[취소] · ✕', '클릭', '<code>PRJ-02</code>', '변경 없음')]))

    B.append((
        'S8', 'PRJ-05 · Owner 코드 선택', '모달',
        '그 고객사가 <b>보유한 Owner</b> 를 <b>SOBP 칩</b>(코드 종류 + S + O)으로 보여준다. '
        '눌러서 고르며, 여러 개면 <b>· {n}개 중 선택</b> 이 붙는다. '
        '하나뿐이면 <b>자동으로 선택</b>된다.',
        frame('PRJ-02', '편집 프로젝트', content(), overlay=prj05('owner'), height=H2),
        [('Owner 칩', '클릭', '선택', '<b>코드 프로젝트 발급 내역</b> 기준 · 칩 = <b>N(PDS3) / G(PDS2)</b> + S + O · 확장 언어 그룹 고객사는 <b>확장 코드만 빼고</b> 기본 코드에 <b>[기본]</b> 칩(S6) <code>PC-346</code> <code>PC-349</code> <code>PC-357</code>'),
         ('선택 효과', '참고', '<code>PRJ-01</code> · <code>SOB-01</code>',
          '그 Owner 가 <b>편집</b> 플래그로 표시된다'),
         ('[추가]', '클릭', '목록에 반영',
          '같은 고객사·owner 가 이미 있으면 <b>새로 만들지 않고 그 항목으로 이동</b>'),
         ('추가 후', '안내', '—',
          '<b>추가 후 우측 상세에서 ＋교재(책) 추가로 편집 교재를 등록하세요.</b>')]))

    B.append((
        'S9', 'PRJ-05 · 할당된 코드 없음', '모달',
        '아직 <code>SOB-02</code> 로 코드를 받지 않은 고객사를 고른 경우. <b>직접 입력은 없다</b> — 코드 할당은 SOBP 맵에서만 한다 <code>PC-045</code>. '
        '빨간 🚫 안내와 <b>[SOBP 맵으로 이동 →]</b> 이 나오고 [추가] 가 눌리지 않는다.',
        frame('PRJ-02', '편집 프로젝트', content(),
              overlay=prj05('none', direct=True), height=H2),
        [('안내', '표시', '—',
          '<b>🚫 {고객사} 는 아직 할당된 코드가 없습니다.</b> · <b>코드 할당은 [SOBP 맵] 에서만 합니다. 먼저 SOBP 맵에서 이 고객사에 코드를 할당한 뒤 다시 추가하세요.</b>'),
         ('[SOBP 맵으로 이동 →]', '클릭', '<code>SOB-01</code> → <code>SOB-02</code>', '코드를 할당한 뒤 다시 추가'),
         ('[추가]', '—', '비활성', '')]))

    B.append((
        'S10', 'PRJ-05 · 검증 확인창', '오류',
        '<b>[추가]</b> 를 눌렀을 때 빠진 값이 있으면 확인창으로 막는다.',
        frame('PRJ-02', '편집 프로젝트', content(),
              overlay=prj05('cust')
                      + alertbox('고객사 관리에 등록된 고객사를 선택하세요.'), height=H2),
        [('고객사 미선택', '[추가]', '확인창',
          '<b>고객사 관리에 등록된 고객사를 선택하세요.</b>'),
         ('Owner 미선택', '[추가]', '확인창',
          '<b>Owner 코드를 선택하세요. (여러 개면 하나를 고르세요)</b>'),
         ('[확인]', '클릭', '모달 유지', '입력값은 그대로 남는다')]))

    B.append((
        'S11', '고객사 삭제 확인창', '확인창',
        '사용자가 추가한 고객사를 지운다. 삭제는 <b>[＋ 고객사] 로 등록한 것을 그대로 되돌린다</b> '
        '<code>PC-075</code> — 목록·<b>추가한 교재</b>·<b>SOBP 맵 Book 오버라이드</b>·'
        '<b>코드 프로젝트 편집 플래그</b>가 함께 사라지므로 확인창으로 한 번 막는다.',
        frame('PRJ-02', '편집 프로젝트', content(sel_cust='시원스쿨'),
              overlay=confirmbox('이 고객사를 편집 프로젝트에서 삭제할까요?'), height=H2),
        [('[삭제]', '클릭', '확인창',
          '<b>이 고객사를 편집 프로젝트에서 삭제할까요?</b> / '
          '<b>추가한 교재와 SOBP 맵의 편집 표시도 함께 지워집니다.</b>'),
         ('[삭제] 확정', '클릭', '목록에서 제거',
          '선택 중이었으면 <b>장부의 첫 고객사</b>로 옮겨간다'),
         ('되돌리는 것', '—', '<b>4가지</b>',
          '① 고객사 카드 ② 추가한 교재 ③ SOBP 맵 Book 오버라이드(사용 고객사·편집 표시) '
          '④ 코드 프로젝트 편집 플래그 → <b>OWNER 카드의 [편집] 배지가 사라진다</b> <code>PC-075</code>'),
         ('남는 것', '—', '<b>장부 편집 이력</b>',
          '편집현황 장부에 편집 이력이 있는 좌표는 계속 <b>[편집]</b> — 실제 편집량이라 잔재가 아니다'),
         ('[취소]', '클릭', '<code>PRJ-02</code>', '변경 없음'),
         ('장부 데이터', '—', '<b>삭제 불가</b>', '이 화면에서 추가한 항목만 지울 수 있다')]))

    B.append((
        'S12', '확장 언어 슬롯 고객사 — 오른쪽 상세 위 탭 [🌐 확장 O{n}]', '분기',
        '<code>PC-362</code> — 교재가 <b>모두</b> 다른 고객사 확장 언어 그룹의 확장 Owner 에 있는 '
        '<b>옛 슬롯 고객사</b>(「Common 추가 언어 슬롯-964」 16권 · 「-965」 12권 · 「Cake-1003」)는 '
        '<b>왼쪽 목록에 나오지 않는다</b> — 그룹 고객사(Common-21 · Cake-1009)만 보인다. '
        '그룹 고객사를 고르면 <b>오른쪽 상세 위 탭</b> <b>[Common-21 교재 · 396권] [🌐 확장 O964 · 16권] [🌐 확장 O965 · 12권]</b> 이 붙고, '
        '확장 탭을 누르면 그 슬롯에 따로 등록된 교재를 본다(편집 데이터 그대로). 그림은 <b>[🌐 확장 O964]</b> 를 고른 상태. '
        '(옛 그룹 고객사 ▶ 안 🌐 줄 <code>PC-344</code> 은 없앴다) '
        '▶ 를 펼친 하위 고객사에는 <b>고객사 관리에서 하위 등록만 한 고객사도 0권</b>으로 들어온다(예: ABC 어학원) <code>PC-365</code> — '
        '묶음의 <b>「하위 51」</b> 은 하위 고객사 50곳 + 하위 등록 1곳이고 슬롯은 세지 않는다.',
        frame('PRJ-02', '편집 프로젝트', common_view(tab=1), height=H2 + 40),
        [('[{고객사-owner} 교재 · {n}권]', '클릭', '<code>PRJ-03</code> S14',
          '그룹 고객사 자기 교재 · 툴팁 <b>그룹 고객사 교재</b> <code>PC-362</code>'),
         ('[🌐 확장 O{n} · {n}권]', '클릭', '그 슬롯 고객사 교재',
          '툴팁 <b>확장 언어 슬롯 O{n} 에 따로 등록된 교재 {n}권</b> · 고른 하위 고객사는 풀린다 · 머리는 슬롯 고객사(owner {n})'),
         ('탭 줄', '표시', '—', '확장 슬롯 고객사가 있는 그룹 고객사만 · owner 오름차순'),
         ('왼쪽 고른 줄', '표시', '—', '확장 탭을 골라도 <b>그룹 고객사 줄</b>이 고른 상태'),
         ('슬롯 고객사로 바로 진입', '자동', '그룹 고객사 + 그 확장 탭', 'URL 등으로 슬롯 고객사가 들어오면 그룹 고객사 상세 + 그 탭으로 연다'),
         ('하위 {n}', '표시', '—', '하위 고객사 수 — <b>슬롯은 세지 않는다</b> · 하위 등록만 한 고객사는 센다 <code>PC-365</code>'),
         ('하위 고객사 0권', '표시', '—',
          '고객사 관리 ▸ 공통코드 사용 고객사(하위 등록) 명단 · 교재가 없으면 <b>0</b> · 이름은 띄어쓰기 · 대소문자 무시로 교재 쪽과 합침 · 코드 종류 필터 따라감 · 이력전용 공통코드 제외 <code>PC-365</code>'),
         ('하위 고객사 0권', '클릭', '빈 목록', '사용 고객사 = 그 고객사로 거른 <code>PRJ-03</code> — 교재 0건'),
         ('{n}곳 표시', '자동', '—', '슬롯 고객사는 세지 않는다')] + NAV2))

    B.append((
        'S13', '검색 「common」 — 그룹 고객사만', '필터',
        '<code>PC-344</code> <code>PC-362</code> — 검색은 <b>그룹 고객사 이름</b>으로 찾는다. 「common」 을 치면 '
        '<b>Common-21 한 줄만</b> 남고 「Common 추가 언어 슬롯-…」 은 따로 걸리지 않는다. '
        '슬롯 고객사 이름 · owner(예: 964)로 찾으면 <b>그룹 고객사가 남는다</b> — 슬롯 교재는 고른 뒤 오른쪽 탭으로 본다.',
        frame('PRJ-02', '편집 프로젝트', common_view('all', search='common', left_open=False),
              height=H2 - 120),
        [('검색 「common」', '입력', '<b>Common-21 만</b>', '<b>1곳 표시</b> · 슬롯 고객사는 왼쪽에 나오지 않는다'),
         ('검색 「964」 · 슬롯 이름', '입력', '그룹 고객사 남음',
          'Common-21 이 남는다 — 고르면 오른쪽 상세 위 <b>[🌐 확장 O964]</b> 탭으로 본다(S12)'),
         ('하위 고객사 이름', '입력', '그룹 고객사 펼침', '맞는 하위 고객사만 펼쳐진다 <code>PC-293</code>'),
         ('×', '클릭', '검색 해제', 'S12 로 복귀')] + NAV2))

    intro = ('편집(casterN) 대상 고객사를 왼쪽에서 고르고 <b>같은 화면 오른쪽</b>에서 '
             '그 고객사의 편집 내역·정산(<code>PRJ-03</code>)을 본다. '
             '<b>사용 서비스 = casterN</b> 으로 할당된 코드가 이 화면의 관리 대상이다 '
             '<code>P-14</code>.<br>'
             '고르기 전 오른쪽은 <b>고객사 선택 안내</b>만 나온다 — 전체 고객사 목록은 없다 <code>PC-371</code>. '
             '상단 한 줄 요약과 카드 수치는 모두 <b>지금 목록 기준</b>으로 다시 계산된다. '
             'S7~S10 은 <code>PRJ-05</code> 편집 고객사 추가 모달이다.')
    return page(CODE2, NAME2, PRD2, intro, B)


NAV3 = [('[＋ 교재(책) 추가]', '클릭', '<code>PRJ-04</code> (등록)', ''),
        ('교재 행', '클릭', '<code>PRJ-04</code> (수정)', '행 어디를 눌러도 열린다'),
        ('코드 위치 확인', '이동', '<code>SOB-01</code>', 'SOBP 맵')]

H3 = 1320


def build3():
    B = []

    B.append((
        'S1', '기본 — 편집 내역과 정산', '기본',
        '<code>PRJ-02</code> 에서 고객사를 고르면 <b>같은 화면 오른쪽</b>에 나온다. '
        '편집량(페이지·심볼)이 곧 청구 근거라 <b>편집팀의 작업 관리 화면이자 '
        '재무팀의 정산 근거 화면</b>이다. 지표는 <b>편집량</b>(수량)과 <b>정산</b>(금액) '
        '두 묶음으로 나뉜다. 청구액 = <b>적용비([Ncode 적용] 수량 × 적용단가) + 편집·기능비 − 할인</b> '
        '<code>PC-085</code> — <b>Total Page 로 계산하지 않는다</b> <code>PC-089</code>. '
        '<code>P-16</code>. '
        '목록 열은 <b>No · (사용 고객사) · 코드 · S/O/B · 교재명 · NCP2명 · 페이지 · 심볼 개수</b> · 최초 등록일 · ncp2 최종수정 · 메모 · 정산 (청구액) · 복제 '
        '<code>PC-369</code> <code>PC-370</code> — 상태 · 프로젝트명 열은 없앴다.',
        frame('PRJ-02', '편집 프로젝트', content(), height=H3),
        [('헤더', '표시', '—', '고객사명 · <b>owner {번호}</b> · 코드 종류 배지'),
         ('[초기화]', '클릭', 'S12 확인창', '엑셀 시드로 되돌린다'),
         ('적용비 (Ncode 적용)', '표시', '—',
          '아래에 <b>{타입} {n}p × 단가</b> — 타입이 정하는 <b>활성 펜</b>의 [Ncode 적용] 기준 <code>PC-091</code>'),
         ('편집·기능비', '표시', '—', '아래에 <b>심볼·기능 {n} (항목별 단가)</b>'),
         ('청구액', '표시', '—', '아래에 <b>할인 −{n}</b> 또는 <b>할인 없음</b>'),
         ('열 순서', '표시', '—',
          '<b>No · (사용 고객사) · 코드 · S/O/B · 교재명 · NCP2명 · 페이지 · 심볼 개수</b> · 최초 등록일 · ncp2 최종수정 · 메모 · 정산 (청구액) · 복제 '
          '<code>PC-369</code> <code>PC-370</code> — <b>상태 열</b>은 없앴다(진행 상태는 교재 편집 <code>PRJ-04</code> 에서) · 고객사 열은 전체 고객사 보기와 함께 없앴다 <code>PC-371</code>'),
         ('교재명 열', '표시', '—', 'NPROJ 타이틀(없으면 파일명)로 채워지고 교재 편집에서 고친 값 <code>PC-284</code>'),
         ('NCP2명 열', '표시', '—',
          '<b>교재명 오른쪽</b> · casterN 에서 내보낸 <b>ncp2 파일명</b>(자동 · 직접 등록 포함). '
          '없으면 <b>미연동-필기펜</b> <code>PC-397</code> — 옛 프로젝트명(.nproj) 열 <code>PC-282</code> 폐지'),
         ('미연동-필기펜', 'hover', '툴팁', '<b>ncp2 파일이 없습니다 — NCP2 없이 작업하는 필기펜 교재이거나, casterN 에서 아직 내보내지 않은 교재입니다</b>'),
         ('ncp2 최종수정 열', '표시', '—', 'casterN 에서 ncp2 를 마지막으로 고친 날짜(자동)'),
         ('페이지 열', '표시', '—', '<b>{시작}~{끝}</b> + 아래 <b>{n}p</b>'),
         ('메모 열', '표시', '—', '⚠ 메모 글이 아니라 <b>업무 원장(요청·처리·메모) 건수</b>')]
        + NAV3))

    B.append((
        'S2', '고객사 전용 단가 · 할인 적용', '분기',
        '<code>PC-018</code> — 고객사 관리에서 항목별 전용 단가를 지정한 경우. '
        '주황 배지로 바뀌고 <b>프로젝트 단가·할인 {n}건</b>, <b>할인 −{금액} ({n}%)</b> 이 '
        '함께 뜬다. 목록의 정산 칸에도 <b>취소선 기준가 + 할인율</b>이 붙는다.',
        frame('PRJ-02', '편집 프로젝트', content(), height=H3),
        [('고객사 단가 배지', 'hover', '툴팁',
          '고객사 관리에서 지정한 <b>전용 단가(항목별)</b>'),
         ('프로젝트 단가·할인', 'hover', '툴팁',
          '고객사 단가와 다른 단가·할인이 걸린 교재 수 — 단가는 각 행의 정산 칸에'),
         ('할인 배지', 'hover', '툴팁', '적용 교재 수 · 기준가'),
         ('행 정산', '표시', '—', '<b><s>기준가</s> −{n}%</b>'),
         ('단가 적용 시점', '참고', '<code>PC-027</code>',
          '교재는 <b>등록 시점 단가로 고정</b> — 단가를 올려도 기존 교재 금액은 그대로')]
        + NAV3))

    B.append((
        'S3', '기본 단가 (전용 단가 없음)', '분기',
        '고객사 전용 단가가 없으면 <b>전사 기본 단가</b>로 계산한다. 배지가 회색으로 바뀌고 '
        '<b>프로젝트 단가·할인</b> 표시가 사라진다.',
        frame('PRJ-02', '편집 프로젝트',
              content(base_price=True, discount=False), height=H3),
        [('기본 단가 배지', 'hover', '툴팁',
          '<b>고객사 전용 단가가 없어 전사 기본 단가로 계산합니다.</b>'),
         ('청구액', '표시', '—', '<b>할인 없음</b>'),
         ('전용 단가 지정', '이동', '<code>MEM-02</code>', '고객사 등록·수정에서 항목별 단가 입력')]
        + NAV3))

    B.append((
        'S4', '계산식 · 단가 근거 펼침', '분기',
        '단가 줄 끝의 <b>?</b> 버튼을 누르면 산출 근거가 펼쳐진다. '
        '내용이 길어 <b>세로로 스크롤</b>되며(최대 화면 높이의 70%), '
        '<b>4개 블록</b>으로 구성된다 — ① 현재 집계 계산식 ② 소리펜 변경후 단가(전사 기본값) '
        '③ 개별 견적서(참고) ④ 정의. ①의 수치는 <b>지금 화면(필터 반영)</b> 기준이다.',
        frame('PRJ-02', '편집 프로젝트', content(basis=True), height=H3),
        [('?', '클릭', '펼침 · 접힘', '누를 때마다 토글 · 단가 줄 <b>왼쪽 아래</b>로 열린다'),
         ('3단계 안내', '표시', '—',
          '<b>기본 단가 → 고객사 단가(고객사 관리) → 프로젝트 단가·할인(교재 편집 수정)</b>'),
         ('① 현재 집계 계산식', '표시', '—',
          '<b>적용비용 → 편집·기능비 → 기준가 → 할인 → 청구액</b> 표 + '
          '아래에 <b>적용 단가 · 편집 단가</b>와 전용/기본 구분'),
         ('① 필터 중일 때', '표시', '—', '제목 옆에 <b>(필터 {n}건 기준)</b> 파랑'),
         ('① 미등록 고객사', '표시', '—',
          '<b>※ 고객사 관리에 등록되지 않아 기본 단가로 계산됩니다.</b> 주황'),
         ('② 소리펜 변경후 단가', '표시', '—',
          '적용 <b>₩500</b>/페이지(변경전 300) · 편집 <b>₩1,000</b>/심볼(변경전 900) · '
          '예외(잉글리시에그·트윈클) 안내'),
         ('③ 개별 견적서', '표시', '—',
          '양지사 플래너 4종 · 블루래빗 생생자연관찰 <b>2건</b> — 참고용 실제 견적'),
         ('④ 정의', '표시', '—',
          '적용 = PDF 1페이지 당 · 편집(기본) = <b>음원 재생 영역 1개 = 심볼</b>'
          '(mp3 개수와 다름) · 프롬프트 = 대화(포코로) 세션 1개 당'),
         ('[닫기]', '클릭', '접힘', '')] + NAV3))

    B.append((
        'S5', '사용 고객사 열 — 교재에 고른 하위 고객사', '분기',
        '<code>P-12</code> — 공유(커먼) 코드를 쓰는 Owner 거나, <b>사용 고객사 값이 있는 교재가 하나라도 있는 고객사</b>면 '
        '<b>No 다음(코드 왼쪽)에 「사용 고객사」 열</b>이 추가되고 그 열의 필터도 함께 나타난다 <code>PC-109</code> <code>PC-370</code>. '
        '값은 <b>교재 등록 때 고른 사용 고객사(하위 고객사)</b>다 <code>PC-392</code> — 서비스 티켓과는 연결하지 않는다. '
        '공용 코드 교재인데 고르지 않았으면 <b>상위 소유</b>(회색), 그 밖은 <b>-</b>. 필터의 <b>(미지정)</b> 으로 '
        '사용 고객사를 고르지 않은 공용 코드 교재만 골라 볼 수 있다. '
        '검색창도 <b>교재명·NCP2명·사용고객사 검색</b> 으로 바뀐다 <code>PC-369</code>. '
        '하위 고객사로 들어오면 이 필터가 그 고객사로 걸린 채 열린다(S16).',
        frame('PRJ-02', '편집 프로젝트',
              content(share=True, sel_cust='NeoLAB'), height=H3),
        [('사용 고객사 열', '표시', '—', '교재에 고른 하위 고객사명 · 보라 배지 <code>PC-392</code>'),
         ('상위 소유', '표시', '—', '공용 코드 교재인데 사용 고객사를 고르지 않음 — 툴팁 <b>사용 고객사를 고르지 않아 상위 고객사 소유입니다</b>'),
         ('-', '표시', '—', '공용 코드가 아니고 옛 사용 고객사 값도 없는 교재'),
         ('사용 고객사 필터', '선택', '행 필터', '그 열 아래 드롭다운 — <b>전체 · (미지정) · 고객사명</b> <code>PC-109</code>'),
         ('(미지정)', '선택', '미지정 교재만', '사용 고객사를 고르지 않은 <b>공용 코드</b> 교재만 남는다 <code>PC-392</code>'),
         ('⚠ 티켓 필요 · 티켓 없음', '—', '<b>삭제</b>', '서비스 티켓으로 사용 고객사를 정하지 않는다 <code>PC-392</code> (옛 <code>PC-289</code> <code>PC-290</code>)'),
         ('검색', '입력', '교재명 + NCP2명 + 사용 고객사', '검색창이 넓어진다 <code>PC-369</code>')]
        + NAV3))

    B.append((
        'S6', '머리글 필터 · 코드 필터 잠금', '필터',
        '머리글 <b>아래 줄</b>에 필터가 붙는다 — <b>(사용 고객사) · 코드 · Book</b>(열 순서와 같다 <code>PC-370</code>). '
        '<b>상태 필터</b>는 상태 열과 함께 없앴다 <code>PC-369</code> · 타입 · 편집방식 필터는 열과 함께 없앴다 <code>PC-282</code>. '
        '<code>PRJ-02</code> 에서 코드 종류를 고르면 이 화면의 '
        '<b>코드 필터가 그 값으로 고정·잠긴다</b>(회색).',
        frame('PRJ-02', '편집 프로젝트',
              content(kind='PDS2(Gcode)', filtered=True, hf=True, unfilter=True),
              height=H3),
        [('(사용 고객사)', '선택', '행 필터', '사용 고객사 열이 있을 때만 — <b>전체 · (미지정) · 고객사명</b> (S5)'),
         ('코드', '—', '<b>잠금</b>',
          '<code>PRJ-02</code> 필터가 걸리면 회색으로 고정 — <b>목록의 PDS 필터로 고정됨</b>'),
         ('S/O/B 의 B 필터', '입력 또는 선택', '행 필터 · 정렬',
          '<b>콤보박스</b> — 입력칸에 Book 번호를 <b>바로 친다</b>(별도 [직접 입력] 선택 없음) '
          '<code>PC-057</code>. 목록에서는 <b>B 낮은순 · B 높은순</b> 을 고른다 <code>PC-052</code>. '
          '비우면 <b>B 전체</b>'),
         ('지표', '자동', '재계산', '교재 지표가 <b>교재(책)·필터</b> 로 바뀐다')] + NAV3))

    B.append((
        'S7', '정렬 — 교재명 · NCP2명 · 최초 등록일', '분기',
        '정렬 가능한 열은 <b>교재명 · NCP2명 · 최초 등록일</b> 셋이다 <code>PC-369</code>(옛 프로젝트명 <code>PC-282</code>) <code>PC-284</code>. 머리글을 누르면 '
        '<b>오름 → 내림 → 해제</b> 3단으로 돈다. 정렬 중이면 <b>▲▼</b>(파랑), '
        '아니면 <b>↕</b>(회색).',
        frame('PRJ-02', '편집 프로젝트', content(sort=('t', 1)), height=H3),
        [('교재명', '클릭', '오름 → 내림 → 해제', '3번 누르면 원래 순서로'),
         ('NCP2명', '클릭', '오름 → 내림 → 해제', 'ncp2 파일명 · 미연동 행은 뒤로 <code>PC-369</code>'),
         ('최초 등록일', '클릭', '오름 → 내림 → 해제', '옛 발급일 — 교재 생성 요청이 처음 들어온 날짜'),
         ('그 외 열', '클릭', '<b>동작 없음</b>', '정렬 대상이 아니다'),
         ('기본', '—', '정렬 없음', '엑셀 시드 순서 그대로')] + NAV3))

    B.append((
        'S8', '교재명·NCP2명 검색', '필터',
        '교재명 · NCP2명(ncp2 파일명)으로 거른다 <code>PC-369</code> — 프로젝트명(.nproj)으로는 찾지 않는다. 공유 코드 Owner 면 <b>사용 고객사까지</b> 함께 찾는다. '
        '입력하면 <b>×</b> 가 나타난다.',
        frame('PRJ-02', '편집 프로젝트',
              content(bsearch='범블비', filtered=True, unfilter=True), height=H3),
        [('검색', '입력', '행 필터 · 1페이지로', '입력할 때마다 페이지가 1로 돌아간다'),
         ('×', '클릭', '검색 해제', ''),
         ('자리표시', '표시', '—', '<b>교재명·NCP2명 검색</b>'),
         ('공유 코드', '참고', '—', '<b>교재명·NCP2명·사용고객사 검색</b> 으로 바뀐다')] + NAV3))

    B.append((
        'S9', '필터 해제', '필터',
        '필터가 하나라도 걸리면 단가 줄 오른쪽에 <b>필터 해제 ({보이는}/{전체})</b> 버튼이 '
        '나타난다. 누르면 <b>사용 고객사·코드·Book·검색</b>(확장 언어 그룹이면 확장 언어 칩까지)이 한 번에 풀린다.',
        frame('PRJ-02', '편집 프로젝트',
              content(filtered=True, unfilter=True, hf=True), height=H3),
        [('[필터 해제]', '표시', '—', '괄호 안은 <b>보이는 건수 / 전체 건수</b>'),
         ('[필터 해제]', '클릭', 'S1 복귀', '검색어까지 함께 지워진다'),
         ('코드 잠금', '참고', '—',
          '<code>PRJ-02</code> 에서 건 코드 필터는 <b>이 버튼으로 풀리지 않는다</b>')]
        + NAV3))

    B.append((
        'S10', '페이지네이션', '분기',
        '교재가 많으면 나눠서 본다. 왼쪽에 <b>전체 {n}건 중 {a}~{b} 표시</b> 와 '
        '<b>건수 선택</b>(25 / 50 / 100 / 200 / 500 / 전체 보기), 오른쪽에 페이지 이동이 있다.',
        frame('PRJ-02', '편집 프로젝트', content(), height=H3),
        [('건수 선택', '선택', '1페이지로', '25 / 50 / 100 / 200 / 500 / <b>전체 보기</b>'),
         ('« ‹ › »', '클릭', '페이지 이동', '처음 · 이전 · 다음 · 끝'),
         ('숫자', '클릭', '그 페이지로', '현재 페이지는 파랑'),
         ('{현재}/{전체}', '표시', '—', '오른쪽 끝'),
         ('필터 변경', '자동', '1페이지로', '')] + NAV3))

    B.append((
        'S11', '목록 결과 없음', '빈 상태',
        '조건에 맞는 교재가 없을 때. 표 자리에 <b>결과 없음</b> 만 남고 '
        '<b>페이지네이션이 사라진다</b>. 위쪽 지표는 <b>0 기준</b>으로 다시 계산된다.',
        frame('PRJ-02', '편집 프로젝트',
              content(bsearch='없는교재', list_empty=True, unfilter=True), height=H3 - 300),
        [('표', '표시', '—', '<b>결과 없음</b>'),
         ('페이지네이션', '—', '숨김', ''),
         ('지표', '자동', '0 기준', '교재(책)·필터 = 0'),
         ('해제', '[필터 해제] · ×', 'S1', '')] + NAV3))

    B.append((
        'S12', '초기화 확인창', '확인창',
        '입력한 편집 내역을 <b>엑셀 시드 상태</b>로 되돌린다. 되돌릴 수 없어 확인창으로 막는다. '
        '완료되면 상단에 <b>초기화됨</b> 알림이 뜬다.',
        frame('PRJ-02', '편집 프로젝트', content(toast3='초기화됨'),
              overlay=confirmbox('엑셀 시드로 초기화할까요?'), height=H3),
        [('[초기화]', '클릭', '확인창', '<b>엑셀 시드로 초기화할까요?</b>'),
         ('확정', '클릭', '시드로 복원', '상단 알림 <b>초기화됨</b>'),
         ('[취소]', '클릭', '변경 없음', ''),
         ('저장 실패', '알림', '—',
          '<b>⚠ 브라우저 저장 공간이 가득 차 저장하지 못했습니다. '
          '다른 사이트 데이터를 정리한 뒤 다시 저장하세요.</b>')] + NAV3))

    B.append((
        'S13', '같은 코드의 작업물 — 「작업 n/N」 배지 · [복제]', '분기',
        '<b>코드(S/O/B)는 1개, 작업은 N행</b>이다 <code>PC-110</code> — 같은 코드라도 '
        '<b>ncp2 파일명이 다르면 다른 작업</b>(학생용·교사용·필기펜)이라 행을 묶지 않는다. '
        '작업이 여럿인 교재는 교재명 옆에 <b>「작업 n/N」</b> 배지가 붙고, 행 맨 끝 <b>[복제]</b> 로 '
        '같은 코드에 작업물을 하나 더 만든다 <code>PC-112</code>. '
        '교재 추가([＋ 교재(책) 추가])의 Book 목록에는 <b>이미 쓴 Book 이 나오지 않으므로</b> '
        '같은 S/O/B 교재는 <b>[복제]로만</b> 만들어진다. '
        '(옛 조회 전용 전체 고객사 보기는 <code>PC-371</code> 로 없앴다 — [복제] 열은 모든 목록에 있다)',
        frame('PRJ-02', '편집 프로젝트',
              content(sel_cust='교원구몬', dup=True, work=WORK_DUP, rows=BOOKS_DUP),
              height=H3),
        [('작업 n/N', '표시', '—',
          '같은 <b>S/O/B</b> 에 작업물이 N건일 때만 — 이 행이 몇 번째인지. '
          '<b>현재 목록 기준</b>이라 복제 직후 바로 N 이 늘어난다'),
         ('작업 n/N', 'hover', '툴팁',
          '<b>같은 코드(S{s}/O{o}/B{b})에 작업물이 {N}건 — 이 행은 {n}번째</b>'),
         ('[복제]', '클릭', '<code>PRJ-04</code> 복제 등록',
          '코드(종류·S/O/B)는 <b>원본에 고정(수정 불가)</b> · 교재명만 물려받고 '
          '<b>기본 정보·심볼 입력·산출물은 초기화</b>'),
         ('[복제] 행 클릭', '참고', '—', '버튼만 복제로 동작 — 행 자체를 누르면 수정으로 들어간다'),
         ('NCP2명', '규칙', '자동',
          '복제본의 NCP2명은 비어 있다가(<b>미연동-필기펜</b>) casterN 에서 새 작업을 내보내면 채워진다 '
          '<code>PC-282</code> <code>PC-369</code> <code>PC-397</code> (ncp2 파일명은 같은 S/O/B 안에서만 중복 차단 <code>PC-395</code>)')] + NAV3))

    B.append((
        'S14', '확장 언어 그룹 고객사 — 슬롯 탭 · [전체] [🌐 확장 언어 16] · S/O/B 확장 칩', '분기',
        '<code>PC-344</code> — 교재 코드가 확장 언어 그룹의 기본 코드인 고객사(Common-21 · Cake-1009)면 '
        '머리의 코드 종류 배지(PDS2 · OID) 뒤에 <b>[전체] [🌐 확장 언어 {n}]</b> 칩이 붙는다. '
        '{n} = 확장 언어 교재 수 — 확장 언어 코드를 고른 교재(<code>PRJ-04</code> §4.2.1) + '
        '같은 사용 고객사가 그 슬롯 Book 을 따로 등록해 둔 교재(옛 방식). '
        '상세 위에는 확장 슬롯 고객사를 보는 탭 <b>[Common-21 교재 · 396권] [🌐 확장 O964 · 16권] [🌐 확장 O965 · 12권]</b> 이 있다 '
        '<code>PC-362</code>(<code>PRJ-02</code> S12). '
        '목록의 <b>S/O/B 칸</b>에는 S · O · B 칩 옆에 같은 칩 모양 <b>[확장] {o}</b> 가 한 줄로 붙는다 '
        '<code>PC-327</code> — <b>실선</b> = 교재에서 고른 확장 언어 코드 <code>PC-366</code>, <b>점선</b> = 따로 등록된 슬롯. '
        '실선 칩은 <b>둘까지</b> 보이고 나머지는 <b>+{n}</b> <code>PC-359</code>(그림: No 105 = O964 · O965 + 2).',
        frame('PRJ-02', '편집 프로젝트', common_view('all'), height=H3 + 60),
        [('[{고객사-owner} 교재] [🌐 확장 O{n}] …', '클릭', '<code>PRJ-02</code> S12',
          '확장 슬롯 고객사가 있는 그룹 고객사만 · 탭마다 권수 <code>PC-362</code>'),
         ('[전체] [🌐 확장 언어 {n}]', '표시', '—',
          '코드 종류 배지 뒤 · 확장 언어 그룹 고객사만 · 교재 편집 화면에는 없다'),
         ('[🌐 확장 언어 {n}]', 'hover', '툴팁', '<b>확장 언어 슬롯을 붙인 교재 · 슬롯 Book 을 따로 등록해 둔 교재만</b>'),
         ('[🌐 확장 언어 {n}]', '클릭', 'S15', '확장 언어 교재만 남는다'),
         ('[확장] {o} 실선', '표시', '—',
          '교재에서 고른 확장 언어 코드(<code>PRJ-04</code> <code>PC-366</code>) · 툴팁 <b>확장 언어 코드 S{s}/O{o}/B{b} — 5 베트남어 · …</b>'),
         ('+{n}', '표시', '—',
          '실선 칩은 <b>앞 둘만</b> · 나머지 수 · 툴팁에 나머지 코드(<b>O966 · O967</b>) <code>PC-359</code>'),
         ('[확장] {o} 점선', '표시', '—',
          '같은 사용 고객사가 그 슬롯 Book 을 따로 등록한 교재 · 툴팁 <b>같은 Book 이 확장 슬롯에 따로 등록돼 있습니다 — '
          'S{s}/O{o}/B{b} ({언어}) / 교재를 열어 확장 언어 슬롯을 고르면 이 교재에 묶여 보입니다(따로 등록된 교재는 그대로)</b>'),
         ('S/O/B 칸', '—', '<b>왼쪽 정렬 · 한 줄</b>', '확장 칩도 아래로 내리지 않는다 <code>PC-327</code>')]
        + NAV3))

    B.append((
        'S15', '확장 언어 필터 — 16 / 396', '필터',
        '<code>PC-344</code> — <b>[🌐 확장 언어 16]</b> 을 누르면 396권 중 <b>확장 언어 교재 16권만</b> 남는다. '
        '편집량 · 정산 지표도 <b>걸러진 교재 기준</b>으로 다시 계산되고(교재(책)·필터), '
        '단가 줄 끝에 <b>필터 해제 (16/396)</b> 이 나타난다. 누르면 이 칩도 <b>[전체]</b> 로 함께 풀린다.',
        frame('PRJ-02', '편집 프로젝트', common_view('ext'), height=H3),
        [('[🌐 확장 언어 16]', '선택', '목록 · 지표 재계산', '1페이지로 돌아간다'),
         ('지표', '자동', '걸러진 16권 기준', '<b>교재(책)·필터</b> · TOTAL PAGE · 심볼 · 적용비 · 편집·기능비 · 청구액'),
         ('[필터 해제 (16/396)]', '클릭', 'S14', '확장 언어 칩을 포함해 모든 필터가 풀린다'),
         ('[전체]', '클릭', 'S14', '확장 언어 필터만 푼다'),
         ('다른 필터', '참고', '함께 걸림', '사용 고객사 · Book · 검색과 겹쳐 걸 수 있다')] + NAV3))

    B.append((
        'S16', '하위 고객사로 진입 — 「상위 ▸ 하위」', '분기',
        '<code>PC-293</code> — <code>PRJ-02</code> 왼쪽에서 <b>하위 고객사</b>(예: Common-21 ▶ 안 전북교육청)를 고르면 '
        '<b>상위 고객사의 상세</b>가 열리고 <b>사용 고객사 필터가 그 하위 고객사로</b> 걸린다. '
        '상세 위에는 <b>{상위} ▸ {하위}</b> 만 나온다 — 옛 [← 전체 고객사] 는 없앴다 <code>PC-371</code>. '
        '{상위} 는 <b>「고객사-owner」</b> 표기 <code>PC-362</code>. '
        '이 상태에서 [＋ 교재(책) 추가] · 교재 행 · [복제] 로 들어가면 교재 화면 머리말이 <b>{상위} ▸ {하위}</b> 이고, '
        '[목록] 으로 돌아와도 그 하위 고객사로 걸려 있다(S17) <code>PC-368</code>.',
        frame('PRJ-02', '편집 프로젝트', common_view(sub='전북교육청'), height=H3 + 80),
        [('{상위} ▸ {하위}', '표시', '—', '상세 위 · 하위 고객사로 들어왔을 때만 <code>PC-293</code>'),
         ('{상위}', '클릭', 'S14', '하위 고객사 거르기를 푼다(상위 고객사 전체 교재)'),
         ('사용 고객사 필터', '자동', '<b>{하위}</b>', '그 하위 고객사 교재만 · 지표도 그 기준(교재(책)·필터)'),
         ('왼쪽 하위 고객사 줄', '표시', '고른 상태', '상위 줄이 저절로 펼쳐지고 하위 줄이 고른 상태'),
         ('[＋ 교재(책) 추가] · 교재 행 · [복제]', '클릭', '<code>PRJ-04</code>',
          '교재 화면 머리말 <b>{상위} ▸ {하위}</b> — 하위 고객사를 이어 간다 <code>PC-368</code>'),
         ('사용 고객사 필터 변경', '선택', '—', '필터를 바꾸면 교재 화면에 하위 고객사를 붙이지 않는다 <code>PC-368</code>'),
         ('🌐 확장 탭', '클릭', '<code>PRJ-02</code> S12', '확장 슬롯 교재로 바꾸면 고른 하위 고객사는 풀린다')] + NAV3))

    B.append((
        'S17', '교재에서 [목록] 으로 돌아옴 — 머리 「상위 ▸ 하위」', '분기',
        '<code>PC-368</code> — 하위 고객사로 들어와(S16) 교재 추가 · 수정 · 복제를 한 뒤 <b>[목록]</b> 이나 저장으로 돌아오면 '
        '그 고객사 교재 목록이 <b>별도 화면</b>(왼쪽 고객사 목록 없음)으로 열리고, 머리에 <b>{상위} ▸ {하위}</b> 가 붙으며 '
        '<b>사용 고객사 필터가 그 하위 고객사로</b> 걸려 있다. 필터를 바꾸면 머리의 <b>▸ {하위}</b> 도 사라진다.',
        frame('PRJ-02', '편집 프로젝트', standalone_sub('전북교육청'), height=H3),
        [('[편집 프로젝트]', '클릭', '<code>PRJ-02</code>', '편집 프로젝트 목록 화면으로'),
         ('머리 ▸ {하위}', '표시', '—',
          '고객사명 오른쪽 · 툴팁 <b>하위 고객사 — {상위} 코드를 쓰는 {하위}</b> · 사용 고객사 필터가 그 하위 고객사일 때만'),
         ('사용 고객사 필터', '자동', '<b>{하위}</b>', '돌아와도 그 하위 고객사로 걸려 있다'),
         ('사용 고객사 필터 변경', '선택', '—', '머리의 ▸ {하위} 가 사라지고, 이후 교재 화면에도 붙이지 않는다'),
         ('[필터 해제 (9/396)]', '클릭', 'S14 와 같은 목록', '하위 고객사 거르기도 함께 풀린다')] + NAV3))

    intro = ('한 고객사의 <b>편집 내역과 정산</b>을 보는 화면. '
             '<code>PRJ-02</code> 목록에서 고객사를 고르면 <b>같은 화면 오른쪽</b>에 열린다(고르기 전에는 안내만 — 전체 고객사 목록 없음 <code>PC-371</code>).<br>'
             '편집량(페이지·심볼)이 곧 청구 근거라, <b>편집팀의 작업 관리</b>이자 '
             '<b>재무팀의 정산 근거</b>가 되는 화면이다. '
             '단가는 <b>기본 → 고객사 → 프로젝트</b> 3단으로 적용되고, '
             '교재는 <b>등록 시점 단가로 고정</b>된다 <code>PC-027</code>.')
    return page(CODE3, NAME3, PRD3, intro, B)
