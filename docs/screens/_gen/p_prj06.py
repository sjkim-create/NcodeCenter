# -*- coding: utf-8 -*-
"""PRJ-06 PUI 코드 (페이퍼) — web/components/PuiView.tsx 실제 구현 기준

`PC-326` 오른쪽 탭 · 프로젝트 이름 · `PC-377` 올리고 고치는 화면 · `PC-378` PUI 프로젝트 추가
(기능 매핑 · 좌표 상세 탭은 없앴다 — 원본 시트에서 본다)
"""
from shell import page, frame

CODE, NAME = 'PRJ-06', 'PUI 코드 (페이퍼)'
PRD = 'docs/prd/PRJ-06_PUI 코드 (페이퍼).md'

# data/pui-data.json 실제 값 (summary: sheets 6 · projects 56)
# (시트, 코드종류, Section, Owner, 이름, 프로젝트 수, 원본 행 수)
ALLOCS = (('PDS3_S3_O52_아이글 출석부', 'PDS3', 3, 52, '아이글 출석부', 0, 1007),
          ('PDS3_S3_O1011', 'PDS3', 3, 1011, '', 2, 518),
          ('PDS3_S3_O1012', 'PDS3', 3, 1012, '', 10, 16),
          ('PDS3_S3_O1013', 'PDS3', 3, 1013, '', 28, 209),
          ('PDS3_S3_O1013_B3087~3088', 'PDS3', 3, 1013, 'B3087~3088', 12, 23),
          ('PDS3_S9999_O1', 'PDS3', 9999, 1, '', 4, 7))

# 화면에서 추가한 PUI 프로젝트 — 원장 S3/O1014 를 골라 만든 예 `PC-378`
NEW = ('PDS3_S3_O1014', 'PDS3', 3, 1014, '테스트 컨트롤러', 0, 0)


def alloc(sheet):
    return [x for x in ALLOCS + (NEW,) if x[0] == sheet][0]


TABS = ('개요', '프로젝트 / 할당 코드', '원본 시트', '컨트롤러 이미지')

PCOLS = (('프로젝트', 180), ('Book', 80), ('Page', 80), ('제품', 140),
         ('고객사', 120), ('메모/포함기능', 200), ('부서/발급인', 110), ('비고', 140))

PROJ_1011 = (('녹음기', '', '1~50', '컨트롤러', '', '상세 기능은 배정표 참고', '상품기획실', '공식제품용'),
             ('StickyClipboard x Chrome OS', '', '51~100', 'POC 카드', '',
              '상세 기능은 배정표 참고', '상품기획실', '데모용'))

# 원본 시트(엑셀 그대로) 일부 — 머리말 · 프로젝트 블록 · 기능 배정 블록이 한 시트에 이어진다
RAW_1011 = (('코드 정보 · 페이지 사용 PUI 는 네트워크 X, 이벤트 전송 O 로 동작한다', '', '', '', '', ''),
            ('No.', 'PROJECT', 'PAGE', 'PRODUCT', '메모', '발급 요청 부서'),
            ('1', '녹음기', '1~50', '컨트롤러', '상세 기능은 배정표 참고', '상품기획실'),
            ('2', 'StickyClipboard x Chrome OS', '51~100', 'POC 카드', '상세 기능은 배정표 참고', '상품기획실'),
            ('', '', '', '', '', ''),
            ('No.', '대구분', '소구분', '기능 명칭 (영문표기)', 'Book (0~8191)', 'Page (0~511)'),
            ('1', '녹음/재생', '녹음', 'REC START', '1', '1'),
            ('2', '녹음/재생', '녹음', 'REC STOP', '1', '2'),
            ('3', '녹음/재생', '플레이 조작', 'PLAY', '1', '3'),
            ('4', '녹음/재생', '플레이 조작', 'PAUSE', '1', '4'),
            ('5', '녹음/재생', '플레이 조작', 'STOP', '1', '5'),
            ('6', '녹음/재생', '플레이 조작', 'PREVIOUS', '1', '6'))

SHEET_NAMES = ('PUI action,params_전체', 'PDS3_S3_O1011', 'PDS3_S3_O1012', 'PDS3_S3_O1013',
               'PDS3_S9999_O1', 'PDS3_S3_O1013_B3087~3088', 'PDS3_S3_O52_아이글 출석부')


def card(inner, pad=None):
    p = ('padding:%s;' % pad) if pad else ''
    return ('<div style="background:#fff;border:1px solid #e5e7eb;border-radius:12px;%s">%s</div>'
            % (p, inner))


def tag(txt, bg='#eef2f7', fg='#475569', size=11, bold=False):
    return ('<span style="font-size:%spx;background:%s;color:%s;border-radius:5px;padding:2px 7px;%s">'
            '%s</span>' % (size, bg, fg, 'font-weight:700' if bold else '', txt))


def info():
    """ⓘ — 설명은 본문에 늘어놓지 않고 누른 자리 아래 말풍선으로 `PC-184`"""
    return ('<span style="display:inline-flex;align-items:center;justify-content:center;'
            'width:20px;height:20px;border-radius:999px;color:#6b7280;font-size:12px">ⓘ</span>')


def btn(txt, kind='small'):
    if kind == 'primary':
        return ('<span style="background:#2563eb;color:#fff;border-radius:9px;padding:6px 14px;'
                'font-size:12.5px;font-weight:600">%s</span>' % txt)
    if kind == 'primary_off':
        return ('<span style="background:#2563eb;color:#fff;border-radius:9px;padding:6px 14px;'
                'font-size:12.5px;font-weight:600;opacity:.5">%s</span>' % txt)
    if kind == 'ghost':
        return ('<span style="background:#fff;color:#374151;border:1px solid #e5e7eb;'
                'border-radius:9px;padding:6px 12px;font-size:12.5px">%s</span>' % txt)
    if kind == 'ghost_off':
        return ('<span style="background:#fff;color:#374151;border:1px solid #e5e7eb;'
                'border-radius:9px;padding:6px 12px;font-size:12.5px;opacity:.5">%s</span>' % txt)
    return ('<span style="background:#f3f4f6;color:#374151;border:1px solid #e5e7eb;'
            'border-radius:7px;padding:5px 10px;font-size:12px">%s</span>' % txt)


def inp(value, w=160, focus=False, mono=False):
    bd = '#2563eb' if focus else '#e5e7eb'
    mo = 'font-family:ui-monospace,monospace;' if mono else ''
    return ('<span style="display:inline-block;width:%dpx;border:1px solid %s;border-radius:8px;'
            'padding:6px 8px;font-size:12.5px;color:#111827;background:#fff;%s'
            'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;vertical-align:middle">%s</span>'
            % (w, bd, mo, value or '&nbsp;'))


def head_row(projects=56, allocs=6):
    return ('<div style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin-bottom:12px;'
            'font-size:12.5px;color:#6b7280">'
            '<b style="font-size:14px;color:#111827">PUI 코드 관리</b>'
            '<span>종이 위 컨트롤러(Paper UI) 프로젝트 할당 코드</span>'
            '<span>할당 <b style="color:#111827">%d</b></span>'
            '<span>프로젝트 <b style="color:#111827">%d</b></span>%s</div>'
            % (allocs, projects, info()))


def toast(msg, bad=False):
    if not msg:
        return ''
    bg, bd, fg = ('#fef2f2', '#fecaca', '#991b1b') if bad else ('#ecfdf5', '#a7f3d0', '#065f46')
    return ('<div style="background:%s;border:1px solid %s;color:%s;border-radius:9px;'
            'padding:9px 14px;font-size:12.5px;margin-bottom:12px">%s</div>' % (bg, bd, fg, msg))


def left_col(sel, extra_proj=0, extra=None):
    rows = ''
    for sheet, pds, s, o, label, np_, nraw in (ALLOCS + (extra,) if extra else ALLOCS):
        on = (sheet == sel)
        n = np_ + (extra_proj if on else 0)
        if label:
            head = ('<div style="font-weight:700;font-size:13px;color:%s">%s</div>'
                    '<div style="display:flex;align-items:center;gap:6px;margin-top:2px">'
                    '<span style="font-family:ui-monospace,monospace;font-size:11px;color:#6b7280">'
                    'S%d/O%d</span>%s</div>'
                    % ('#1d4ed8' if on else '#111827', label, s, o, tag(pds, size=9)))
        else:
            head = ('<div style="display:flex;align-items:center;gap:6px">'
                    '<b style="font-family:ui-monospace,monospace;font-size:12.5px;color:%s">'
                    'S%d/O%d</b>%s</div>' % ('#1d4ed8' if on else '#111827', s, o, tag(pds, size=9)))
        rows += ('<div style="display:block;width:100%%;text-align:left;border:1px solid %s;'
                 'border-left:3px solid %s;background:%s;border-radius:9px;padding:8px 10px;'
                 'margin:2px 0">%s'
                 '<div style="font-size:10.5px;color:#9ca3af;margin-top:2px">'
                 '프로젝트 %d · 원본 %d행</div></div>'
                 % ('#93c5fd' if on else '#eef0f4', '#2563eb' if on else 'transparent',
                    '#f5f9ff' if on else '#fff', head, n, nraw))
    head = ('<div style="display:flex;align-items:center;gap:4px;padding:2px 4px 6px">'
            '<span style="font-size:11px;color:#9ca3af;font-weight:700">PUI 할당 (코드 프로젝트)</span>'
            '%s<span style="flex:1"></span>'
            '<span style="background:#f3f4f6;color:#374151;border:1px solid #e5e7eb;'
            'border-radius:7px;padding:4px 9px;font-size:11.5px">＋ PUI 프로젝트</span></div>' % info())
    return card(head + rows, '8px')


def title_bar(sheet, edited=False, extra_name=''):
    a = alloc(sheet)
    _, pds, s, o, label, _, _ = a
    nm = extra_name or label
    if nm:
        head = ('%s<span style="font-weight:400;color:#9ca3af;font-size:12.5px;margin-left:8px">'
                'S%d/O%d</span>' % (nm, s, o))
    else:
        head = 'S%d / O%d' % (s, o)
    return card('<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">'
                '<div style="font-size:15px;font-weight:700">%s</div>%s%s'
                '<span style="flex:1"></span>'
                '<span style="font-size:11px;color:#9ca3af;font-family:ui-monospace,monospace">%s</span>'
                '</div>'
                % (head, tag(pds), tag('수정됨', '#eef6ff', '#2563eb', bold=True) if edited else '',
                   sheet), '12px 14px')


def tab_bar(active, badges):
    cells = ''
    for t in TABS:
        on = (t == active)
        bd = badges.get(t)
        bdg = ('<span style="font-size:10.5px;background:%s;color:%s;border-radius:5px;'
               'padding:2px 7px;margin-left:5px;font-weight:700">%s</span>'
               % ('#eef6ff' if on else '#f3f4f6', '#2563eb' if on else '#9ca3af', bd)) if bd else ''
        cells += ('<span style="padding:9px 14px;font-size:13px;white-space:nowrap;color:%s;'
                  'font-weight:%s;border-bottom:2px solid %s;margin-bottom:-1px">%s%s</span>'
                  % ('#111827' if on else '#6b7280', '700' if on else '400',
                     '#5f8ff0' if on else 'transparent', t, bdg))
    return ('<div style="display:flex;border-bottom:1px solid #eef0f4;margin:10px 0 14px;'
            'overflow-x:auto">%s</div>' % cells)


def label_line(txt):
    return ('<div style="display:flex;align-items:center;gap:4px;font-size:12px;color:#6b7280;'
            'margin-bottom:6px">%s%s</div>' % (txt, info()))


def tab_overview(sheet, imgs=0, added=False):
    a = alloc(sheet)
    _, pds, s, o, label, np_, nraw = a
    name = ('<span style="font-size:14px;font-weight:700">%s</span> %s' % (label, btn('이름 수정'))) \
        if label else ('<span style="font-size:14px;font-weight:400;color:#9ca3af">'
                       '(이름 없음 · S%d/O%d)</span> %s' % (s, o, btn('이름 입력')))
    code = ''.join('<div style="border:1px solid #eef0f4;border-radius:10px;padding:10px 12px;'
                   'background:#fafbfc"><div style="font-size:10.5px;color:#6b7280">%s</div>'
                   '<div style="font-size:15px;font-weight:700;font-family:ui-monospace,monospace">'
                   '%s</div></div>' % (l, v)
                   for l, v in (('코드 종류', pds), ('Section', 'S%d' % s), ('Owner', 'O%d' % o)))
    return card('<div style="display:flex;flex-direction:column;gap:14px">'
                '<div>%s<div style="display:flex;align-items:center;gap:8px">%s</div></div>'
                '<div>%s<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px">%s</div></div>'
                '<div>%s<div style="border:1px solid #eef0f4;border-radius:10px;padding:10px 12px;'
                'font-size:12.5px;color:#374151;line-height:1.75;background:#fafbfc">%s</div></div>'
                '<div style="display:flex;align-items:center;gap:14px;font-size:12px;color:#6b7280">'
                '<span>프로젝트 <b style="color:#111827">%d</b></span>'
                '<span>원본 시트 <b style="color:#0f766e">%d</b>행</span>'
                '<span>컨트롤러 이미지 <b style="color:#111827">%d</b></span>%s</div></div>'
                % (label_line('프로젝트 이름'), name,
                   label_line('할당 코드'), code,
                   label_line('코드 정보'),
                   '코드 정보 · 페이지 사용 PUI 는 네트워크 X, 이벤트 전송 O 로 동작한다',
                   np_, nraw, imgs,
                   ('<span style="flex:1"></span><span style="color:#dc2626;font-size:12.5px">'
                    '이 PUI 프로젝트 삭제</span>') if added else ''), '16px')


def tab_projects(rows, dirty=False, saved=False, blank_row=False):
    th = ''.join('<th style="text-align:left;padding:10px 12px;color:#6b7280;font-weight:600;'
                 'background:#fafbfc;font-size:11.5px">%s</th>' % h for h, _ in PCOLS)
    th += '<th style="background:#fafbfc;width:56px"></th>'
    tr = ''
    body = list(rows) + ([('', '', '', '', '', '', '', '')] if blank_row else [])
    for r in body:
        tds = ''.join('<td style="padding:6px 8px">%s</td>' % inp(c, w)
                      for c, (_, w) in zip(r, PCOLS))
        tds += ('<td style="padding:6px 8px"><span style="color:#dc2626;font-size:11.5px">삭제'
                '</span></td>')
        tr += '<tr style="border-top:1px solid #eef0f4">%s</tr>' % tds
    if not body:
        tr = ('<tr><td colspan="9" style="padding:20px;font-size:12.5px;color:#9ca3af">'
              '프로젝트 / 할당 코드가 없습니다. <b>＋ 행 추가</b> 로 넣거나 <b>원본 시트</b> 탭에서 '
              '확인하세요.</td></tr>')
    state = ''
    if dirty:
        state = '<span style="font-size:11.5px;color:#b45309">저장하지 않은 내용이 있습니다</span>'
    elif saved:
        state = '<span style="font-size:11.5px;color:#6b7280">브라우저에 저장됨</span>'
    bar = ('<div style="display:flex;align-items:center;gap:8px;padding:10px 12px;'
           'border-bottom:1px solid #eef0f4;flex-wrap:wrap">%s%s<span style="flex:1"></span>%s%s%s</div>'
           % (btn('＋ 행 추가'), info(), state,
              btn('불러온 값으로', 'ghost' if (dirty or saved) else 'ghost_off'),
              btn('저장', 'primary' if dirty else 'primary_off')))
    return card('%s<div style="overflow-x:auto"><table style="width:100%%;border-collapse:collapse;'
                'font-size:12.5px;text-align:left;min-width:1000px"><thead><tr>%s</tr></thead>'
                '<tbody>%s</tbody></table></div>' % (bar, th, tr))


def tab_raw(rows, rown=518, dirty=False, saved=False, edit=None):
    tr = ''
    for i, row in enumerate(rows):
        tds = ('<td style="padding:2px 4px;color:#cbd5e1;font-size:10px;text-align:right;'
               'white-space:nowrap">%d <span style="color:#f87171;font-size:11px">✕</span></td>'
               % (i + 1))
        for j, c in enumerate(row):
            if edit and edit == (i, j):
                tds += '<td style="padding:1px">%s</td>' % inp(c, 180, focus=True)
            else:
                tds += ('<td style="padding:4px 8px;white-space:nowrap;max-width:220px;'
                        'overflow:hidden;text-overflow:ellipsis;color:#374151">%s</td>' % c)
        tr += '<tr style="border-top:1px solid #f3f4f6">%s</tr>' % tds
    state = ''
    if dirty:
        state = '<span style="font-size:11.5px;color:#b45309">저장하지 않은 내용이 있습니다</span>'
    elif saved:
        state = '<span style="font-size:11.5px;color:#6b7280">브라우저에 저장됨</span>'
    bar = ('<div style="display:flex;align-items:center;gap:8px;padding:10px 12px;'
           'border-bottom:1px solid #eef0f4;flex-wrap:wrap">%s%s%s%s%s'
           '<span style="flex:1"></span>%s%s%s</div>'
           % (btn('⬆ 원본 시트 업로드'), btn('엑셀에서 붙여넣기'), btn('＋ 행'), btn('＋ 열'), info(),
              state, btn('불러온 원본으로', 'ghost' if (dirty or saved) else 'ghost_off'),
              btn('저장', 'primary' if dirty else 'primary_off')))
    foot = ('<div style="padding:6px 12px;font-size:11px;color:#cbd5e1">… %d행 중 앞 %d행</div>'
            % (rown, len(rows)))
    return card('%s<div style="padding:6px 10px;overflow:auto">'
                '<table style="width:100%%;border-collapse:collapse;font-size:11.5px;'
                'text-align:left"><tbody>%s</tbody></table>%s</div>' % (bar, tr, foot))


def tab_images(imgs=0):
    if imgs:
        cells = ''.join(
            '<div style="border:1px solid #eef0f4;border-radius:10px;overflow:hidden;background:#fff">'
            '<div style="width:100%%;height:120px;background:#fafbfc;display:grid;place-items:center;'
            'color:#cbd5e1;font-size:11px">컨트롤러 시안 %d</div>'
            '<div style="display:flex;align-items:center;gap:6px;padding:6px 8px">'
            '<span style="font-size:10.5px;color:#6b7280;flex:1;overflow:hidden;'
            'text-overflow:ellipsis;white-space:nowrap">pui_ctrl_%d.png</span>'
            '<span style="color:#dc2626;font-size:11px">삭제</span></div></div>' % (i, i)
            for i in range(1, imgs + 1))
    else:
        cells = ('<div style="font-size:12px;color:#9ca3af;padding:14px;border:1px dashed #e5e7eb;'
                 'border-radius:10px;grid-column:1/-1;text-align:center">'
                 '업로드된 이미지가 없습니다. PUI 컨트롤러 디자인/인쇄 시안을 올려보세요.</div>')
    return card('<div style="display:flex;align-items:center;gap:6px">%s%s</div>'
                '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));'
                'gap:10px;margin-top:12px">%s</div>' % (btn('＋ 이미지 업로드'), info(), cells), '16px')


def content(sheet, tab, body, projects=56, msg='', bad=False, edited=False, badges=None,
            allocs=6, extra=None):
    bd = dict(badges or {})
    return ('<div style="margin:-2px">%s%s'
            '<div style="display:grid;grid-template-columns:280px 1fr;gap:12px;align-items:start">'
            '%s<div style="min-width:0">%s%s%s</div></div></div>'
            % (head_row(projects, allocs), toast(msg, bad), left_col(sheet, extra=extra),
               title_bar(sheet, edited), tab_bar(tab, bd), body))


def modal(inner, w=640):
    return ('<div style="position:absolute;inset:0;background:rgba(15,23,42,.45);display:grid;'
            'place-items:center;z-index:50;padding:20px">'
            '<div style="background:#fff;border-radius:14px;padding:18px 20px;width:%dpx;'
            'box-shadow:0 20px 60px rgba(0,0,0,.25)">%s</div></div>' % (w, inner))


NAV = [('코드 좌표 확인', '이동', '<code>SOB-01</code>', '해당 S/O/B 위치·상태'),
       ('신규 PUI 코드 발급', '이동', '<code>SOB-02</code>', '<b>이 화면에서는 발급하지 않는다</b>'),
       ('고객사 확인', '이동', '<code>MEM-01</code>', '업체 상세')]

BADGE_1011 = {'프로젝트 / 할당 코드': '2', '원본 시트': '518행', '컨트롤러 이미지': '0'}


def build():
    boards = []

    boards.append((
        'S1', '기본 · 첫 할당 자동 선택 (개요)', '기본',
        '좌측 메뉴 [서비스 관리 ▸ CasterN ▸ PUI 코드 (페이퍼)]로 진입. '
        '구현은 <b>첫 할당을 자동 선택</b>하고 <b>개요</b> 탭을 연다 — '
        '따라서 "할당 미선택" 상태는 실제로 거의 보이지 않는다. '
        '할당 코드(코드 종류 · Section · Owner)는 <b>원장에서 불러온 값</b>이라 고치지 않는다 '
        '<code>PC-377</code>. 설명은 본문에 두지 않고 <b>ⓘ 말풍선</b>으로 보인다 '
        '<code>PC-184</code>.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O52_아이글 출석부', '개요',
                      tab_overview('PDS3_S3_O52_아이글 출석부'),
                      badges={'프로젝트 / 할당 코드': '0', '원본 시트': '1007행',
                              '컨트롤러 이미지': '0'}), height=860),
        [('상단 요약', '조회', '—', '할당 <b>6</b> · 프로젝트 <b>56</b> · ⓘ'),
         ('왼쪽 할당 항목', '클릭', '오른쪽 상세 교체',
          '이름(없으면 S/O) + 코드 종류 + <b>프로젝트 {n} · 원본 {n}행</b>'),
         ('[이름 입력] · [이름 수정]', '클릭', '입력칸',
          'Enter 저장 · Esc 취소 · 비우면 <b>S/O</b> 를 앞세운다 <code>PC-326</code>'),
         ('할당 코드', '조회', '—', '<b>원장에서 불러온 값</b> — 이 화면에서 고치지 않는다'),
         ('코드 정보', '조회', '—', '원본 시트 <b>첫 칸(머리말)</b> 그대로'),
         ('ⓘ', '클릭', '말풍선', '누른 자리 <b>아래</b>에 5초간 — 본문에 설명을 늘어놓지 않는다'),
         ('탭', '클릭', '탭 전환',
          '개요 · 프로젝트 / 할당 코드 · 원본 시트 · 컨트롤러 이미지 <b>4개</b>')] + NAV))

    boards.append((
        'S2', '프로젝트 / 할당 코드 입력', '기본',
        'PRD §4.5 — 열 모양은 그대로 두고 <b>칸마다 입력</b>한다 <code>PC-377</code>. '
        '[＋ 행 추가]로 빈 행을 더했고, 아직 저장하지 않아 '
        '<b>저장하지 않은 내용이 있습니다</b> 와 [저장]이 살아 있다.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O1011', '프로젝트 / 할당 코드',
                      tab_projects(PROJ_1011, dirty=True, blank_row=True),
                      badges=dict(BADGE_1011, **{'프로젝트 / 할당 코드': '3'})), height=760),
        [('칸', '입력', '표 수정', '프로젝트 · Book · Page · 제품 · 고객사 · 메모/포함기능 · 부서/발급인 · 비고'),
         ('[＋ 행 추가]', '클릭', '빈 행 추가', '맨 아래에 더한다'),
         ('[삭제]', '클릭', '행 제거', ''),
         ('[저장]', '클릭', '브라우저에 저장', '고친 것이 없으면 <b>누를 수 없다</b>'),
         ('[불러온 값으로]', '클릭', '확인창 → 되돌림',
          '<b>불러온 값으로 되돌립니다 — 이 할당에서 고친 프로젝트 / 할당 코드는 사라집니다. '
          '계속할까요?</b>'),
         ('프로젝트 표 없음', '표시', '—',
          '<b>프로젝트 / 할당 코드가 없습니다. ＋ 행 추가 로 넣거나 원본 시트 탭에서 확인하세요.</b>')]
        + NAV))

    boards.append((
        'S3', '저장함 · 수정됨', '변형',
        '저장하면 위에 <b>초록 알림</b>이 4초간 뜨고, 제목 줄에 <b>수정됨</b> 배지가 붙는다. '
        '상태 글은 <b>브라우저에 저장됨</b> 으로 바뀌고 [저장]은 다시 흐려진다. '
        '왼쪽 목록 · 상단 요약의 <b>프로젝트 {n}</b> 도 같이 올라간다.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O1011', '프로젝트 / 할당 코드',
                      tab_projects(PROJ_1011 + (('', '', '', '', '', '', '', ''),), saved=True),
                      projects=57, msg='프로젝트 / 할당 코드를 저장했습니다.', edited=True,
                      badges=dict(BADGE_1011, **{'프로젝트 / 할당 코드': '3'})), height=760),
        [('상단 알림', '표시', '—', '<b>프로젝트 / 할당 코드를 저장했습니다.</b> — 4초 뒤 사라진다'),
         ('수정됨 배지', '표시', '—', '이 할당에서 고쳐 저장한 것이 있을 때'),
         ('저장 위치', '참고', '<b>미결</b>',
          '⚠ §7 — 지금은 <b>브라우저 저장</b>(할당별). 팀 공용 저장은 다음 단계'),
         ('[저장]', '—', '흐림', '고친 것이 없으면 누를 수 없다')] + NAV))

    boards.append((
        'S4', '원본 시트 · 칸 수정', '기본',
        'PRD §4.6 — 배정표(엑셀)를 그대로 두고 <b>누른 칸만 입력칸</b>이 된다(파란 테두리). '
        '<b>Enter</b> 는 아래 칸으로, <b>Esc</b> 는 취소, 다른 곳을 누르면 저장된다. '
        '행 번호 옆 <b>✕</b> 로 그 행을 뺀다. 머리말 · 프로젝트 블록 · 기능 배정 블록이 '
        '한 시트에 이어지며, 기능 매핑 · 좌표는 <b>여기서</b> 본다 <code>PC-377</code>.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O1011', '원본 시트',
                      tab_raw(RAW_1011, dirty=True, edit=(6, 4)),
                      badges=BADGE_1011), height=860),
        [('칸', '클릭', '그 칸만 입력칸', 'Enter 아래 칸 · Esc 취소 · 다른 곳 클릭 = 저장'),
         ('행 번호 옆 [✕]', '클릭', '행 제거', '가로로 길어도 <b>왼쪽에 붙어</b> 따라온다'),
         ('[＋ 행] · [＋ 열]', '클릭', '빈 행 · 열 추가', '끝에 더한다'),
         ('[⬆ 원본 시트 업로드]', '클릭', '파일 선택',
          '<b>.xlsx · .xlsm · .xls · .csv</b> · 최대 <b>2000행 · 60열</b>'),
         ('[저장] · [불러온 원본으로]', '클릭', '브라우저 저장 · 되돌림',
          '되돌리기는 확인창 — <b>…올리거나 고친 원본 시트는 사라집니다…</b>'),
         ('원본 시트 없음', '표시', '—',
          '<b>원본 시트가 없습니다. ⬆ 원본 시트 업로드 로 엑셀을 올리거나 엑셀에서 붙여넣기 로 '
          '넣어주세요.</b>')] + NAV))

    sheets = ''.join(
        '<div style="text-align:left;border:1px solid %s;background:%s;border-radius:9px;'
        'padding:9px 12px;font-size:12.5px;color:%s;font-weight:%s;margin-bottom:4px">%s%s</div>'
        % ('#93c5fd' if n == 'PDS3_S3_O1011' else '#eef0f4',
           '#f5f9ff' if n == 'PDS3_S3_O1011' else '#fff',
           '#1d4ed8' if n == 'PDS3_S3_O1011' else '#374151',
           '700' if n == 'PDS3_S3_O1011' else '400', n,
           ('  ' + tag('이 할당', '#eef6ff', '#2563eb', size=10)) if n == 'PDS3_S3_O1011' else '')
        for n in SHEET_NAMES)
    pick = modal('<div style="display:flex;align-items:center;gap:6px;margin-bottom:4px">'
                 '<b style="font-size:14px">어느 시트를 올릴까요?</b>%s</div>'
                 '<div style="font-size:11.5px;color:#9ca3af;margin-bottom:10px;'
                 'font-family:ui-monospace,monospace">PUI_Ncode_List.xlsx</div>'
                 '<div style="max-height:320px;overflow:auto">%s</div>'
                 '<div style="display:flex;justify-content:flex-end;margin-top:12px">%s</div>'
                 % (info(), sheets, btn('취소', 'ghost')), 460)
    boards.append((
        'S5', '시트 고르기 (업로드)', '분기',
        '올린 파일에 <b>시트가 여러 개</b>면 어느 시트를 올릴지 고른다 <code>PC-377</code>. '
        '이 할당과 <b>이름이 같은 시트</b>는 파랗게 <b>이 할당</b> 칩이 붙어 먼저 눈에 띈다. '
        '시트가 하나면 이 창 없이 바로 들어온다. '
        '<b>병합 셀은 범위의 모든 칸에 좌상단 값을 채운다</b> — db 빌드와 같은 규칙 '
        '<code>PC-328</code>.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O1011', '원본 시트', tab_raw(RAW_1011, saved=False),
                      badges=BADGE_1011), overlay=pick, height=860),
        [('시트 이름', '클릭', '그 시트를 원본 시트로',
          '<b>시트 「{시트명}」 {n}행을 원본 시트로 올렸습니다.</b>'),
         ('이 할당 칩', '표시', '—', '할당 시트명과 같은 이름'),
         ('[취소]', '클릭', '닫기', '올리지 않는다'),
         ('빈 시트', '표시', '—', '<b>빈 시트입니다 — 내용이 있는 시트를 골라주세요.</b>'),
         ('형식 아님', '표시', '—',
          '<b>엑셀 · CSV 파일만 올릴 수 있습니다. (.xlsx · .xls · .csv)</b>')]))

    paste = modal('<div style="display:flex;align-items:center;gap:6px;margin-bottom:8px">'
                  '<b style="font-size:14px">엑셀에서 붙여넣기</b>%s</div>'
                  '<div style="border:1px solid #e5e7eb;border-radius:8px;padding:10px 12px;'
                  'height:200px;font-family:ui-monospace,monospace;font-size:12px;color:#9ca3af">'
                  '엑셀에서 복사한 칸을 그대로 붙여넣으세요.</div>'
                  '<div style="display:flex;justify-content:flex-end;gap:8px;margin-top:10px">'
                  '%s%s</div>' % (info(), btn('취소', 'ghost'), btn('원본 시트로 넣기', 'primary')))
    boards.append((
        'S6', '엑셀에서 붙여넣기', '분기',
        '파일 없이 <b>엑셀에서 복사한 칸</b>을 그대로 붙여넣어 원본 시트로 삼는다 '
        '<code>PC-377</code> — 칸은 Tab, 줄은 줄바꿈으로 나눈다.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O1011', '원본 시트', tab_raw(RAW_1011), badges=BADGE_1011),
              overlay=paste, height=860),
        [('붙여넣기 칸', '입력', '—', 'Ctrl+V 로 엑셀 칸을 그대로'),
         ('[원본 시트로 넣기]', '클릭', '원본 시트 교체 · 저장',
          '<b>붙여넣은 {n}행을 원본 시트로 저장했습니다.</b>'),
         ('내용 없음', '표시', '—', '<b>붙여넣을 내용이 없습니다.</b>'),
         ('[취소] · 바깥 영역', '클릭', '닫기', '')]))

    boards.append((
        'S7', '컨트롤러 이미지 등록됨', '변형',
        'PRD §4.7 — 디자인 시안·인쇄물을 올려 둔다. 카드 격자는 '
        '<code>repeat(auto-fill, minmax(160px, 1fr))</code>이며 클릭하면 확대된다. '
        '⚠ §7 미결 — 보관 위치(현재 브라우저 저장, 용량 제한).',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O1013', '컨트롤러 이미지', tab_images(3),
                      badges={'프로젝트 / 할당 코드': '28', '원본 시트': '209행',
                              '컨트롤러 이미지': '3'}), height=760),
        [('[＋ 이미지 업로드]', '클릭', '파일 선택', '한 번에 최대 <b>8장</b>'),
         ('이미지', '클릭', '확대 보기', ''),
         ('[삭제]', '클릭', '이미지 제거', ''),
         ('이미지 없음', '표시', '—',
          '<b>업로드된 이미지가 없습니다. PUI 컨트롤러 디자인/인쇄 시안을 올려보세요.</b>'),
         ('보관 위치', '—', '<b>미결</b>', '⚠ §7 — 서버 보관 전환 여부')]))

    zoom = ('<div style="position:absolute;inset:0;background:rgba(15,23,42,.75);'
            'display:grid;place-items:center;z-index:60;padding:24px">'
            '<div style="background:#fff;border-radius:12px;padding:12px;max-width:92%;'
            'max-height:92%;overflow:auto">'
            '<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">'
            '<b style="font-size:13px">controller_v3_front.png</b>'
            '<span style="flex:1"></span><span class="btn gho">닫기 ✕</span></div>'
            '<div style="width:520px;height:320px;background:#fafbfc;border:1px solid #eef0f4;'
            'border-radius:8px;display:grid;place-items:center;color:#9ca3af;font-size:12px">'
            '컨트롤러 시안 이미지</div></div></div>')
    boards.append((
        'S8', '컨트롤러 이미지 확대', '분기',
        '이미지를 클릭하면 <b>화면 전체 위에 크게</b> 열린다. '
        '파일명과 <b>[닫기 ✕]</b> 가 함께 나오고, <b>바깥 어두운 영역을 클릭해도 닫힌다</b>.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O1013', '컨트롤러 이미지', tab_images(3),
                      badges={'프로젝트 / 할당 코드': '28', '원본 시트': '209행',
                              '컨트롤러 이미지': '3'}), overlay=zoom, height=760),
        [('이미지', '클릭', '확대', '커서가 <b>돋보기(＋)</b> 로 바뀐다'),
         ('[닫기 ✕] · 바깥 영역', '클릭', '닫힘', ''),
         ('이미지 저장 위치', '참고', '—', '<b>브라우저에 저장</b>된다 — 서버에 올라가지 않는다'),
         ('업로드 개수', '참고', '—', '한 번에 <b>최대 8장</b>')]))

    boards.append((
        'S9', '저장 실패 · 올리기 실패', '오류',
        'PRD §5 메시지 — 브라우저 저장이나 파일 읽기에 실패하면 위에 <b>빨간 알림</b>으로 '
        '알리고 4초 뒤 사라진다. 화면의 내용은 그대로 남는다.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O52_아이글 출석부', '원본 시트',
                      tab_raw(RAW_1011, rown=1007, dirty=True),
                      msg='저장 용량 초과 — 행 수를 줄이거나 나눠 올려주세요.', bad=True,
                      badges={'프로젝트 / 할당 코드': '0', '원본 시트': '1007행',
                              '컨트롤러 이미지': '0'}), height=860),
        [('상단 알림', '표시', '—', '<b>저장 용량 초과 — 행 수를 줄이거나 나눠 올려주세요.</b>'),
         ('이미지 저장 실패', '표시', '—', '<b>저장 용량 초과 — 이미지 수를 줄여주세요.</b>'),
         ('파일 읽기 실패', '표시', '—',
          '<b>파일을 읽지 못했습니다 — 엑셀에서 다시 저장하거나 붙여넣기로 올려주세요.</b>'),
         ('자동 사라짐', '4초 후', '—', '')]))

    led = (('S0/O1', 'neoa-1', False), ('S3/O52', '아이글 출석부-52', True),
           ('S3/O1011', 'PUI-1011', True), ('S3/O1012', '네오노트-1012', True),
           ('S3/O1014', 'JAC유아교육연구소-1014', False), ('S3/O1015', '교원구몬-1015', False))
    rows = ''
    for so, acc, used in led:
        on = (so == 'S3/O1014')
        rows += ('<div style="display:flex;align-items:center;gap:8px;border-bottom:1px solid #f3f4f6;'
                 'background:%s;padding:8px 12px;font-size:12.5px;color:%s;font-weight:%s">'
                 '<span style="font-family:ui-monospace,monospace;font-size:11.5px;color:%s;width:92px">'
                 '%s</span><span style="flex:1">%s</span>%s</div>'
                 % ('#f5f9ff' if on else '#fff', '#1d4ed8' if on else '#374151',
                    '700' if on else '400', '#1d4ed8' if on else '#6b7280', so, acc,
                    tag('이미 쓰는 중', size=10) if used else ''))
    def add_modal(mode='ledger', name='테스트 컨트롤러', note=None):
        if mode == 'ledger':
            body = ('<div style="border:1px solid #e5e7eb;border-radius:8px;padding:8px 10px;'
                    'font-size:12.5px;color:#9ca3af;margin-bottom:8px">'
                    '고객사 이름이나 S3/O1011 · 1011 로 찾기</div>'
                    '<div style="border:1px solid #eef0f4;border-radius:10px;max-height:240px;'
                    'overflow:hidden">%s</div>' % rows)
            foot = ('고른 코드 <b style="color:#111827;font-family:ui-monospace,monospace">'
                    'PDS3 · S3/O1014</b>')
        else:
            body = ('<div style="display:flex;gap:8px;align-items:center">'
                    '<span style="font-size:12px;color:#6b7280">Section</span>%s'
                    '<span style="font-size:12px;color:#6b7280">Owner</span>%s</div>'
                    % (inp('3', 110, mono=True), inp('1011', 110, mono=True)))
            foot = ('고른 코드 <b style="color:#111827;font-family:ui-monospace,monospace">'
                    'PDS3 · S3/O1011</b>')
        seg = ''.join('<span style="border:1px solid %s;background:%s;color:%s;border-radius:7px;'
                      'padding:5px 10px;font-size:12px;font-weight:%s">%s</span>'
                      % ('#93c5fd' if (k == mode) else '#e5e7eb',
                         '#eef6ff' if (k == mode) else '#f3f4f6',
                         '#1d4ed8' if (k == mode) else '#374151',
                         '700' if (k == mode) else '400', l)
                      for k, l in (('ledger', '원장에서 고르기'), ('manual', '직접 입력')))
        return modal('<div style="display:flex;align-items:center;gap:6px;margin-bottom:12px">'
                     '<b style="font-size:14px">PUI 프로젝트 추가</b>%s</div>'
                     '<div style="font-size:12px;color:#6b7280;margin-bottom:6px">프로젝트 이름</div>'
                     '<div style="margin-bottom:14px">%s</div>'
                     '<div style="font-size:12px;color:#6b7280;margin-bottom:6px">할당 코드</div>'
                     '<div style="display:flex;gap:6px;align-items:center;margin-bottom:10px">%s'
                     '<span style="flex:1"></span>%s</div>%s'
                     '<div style="display:flex;align-items:center;gap:8px;margin-top:14px">'
                     '<span style="font-size:12px;color:#6b7280">%s</span>'
                     '<span style="flex:1"></span>%s%s</div>'
                     % (info(), inp(name or '<span style="color:#9ca3af">예) 아이글 출석부 '
                                    '(비우면 S/O 로 보입니다)</span>', 470),
                        seg, inp('PDS3 ▾', 100), body, foot,
                        btn('취소', 'ghost'), btn('추가', 'primary')), 560)

    boards.append((
        'S10', 'PUI 프로젝트 추가 (원장에서 고르기)', '분기',
        '왼쪽 목록 오른쪽 끝 <b>[＋ PUI 프로젝트]</b> 로 새 프로젝트를 만든다 <code>PC-378</code>. '
        '할당 코드는 <b>원장에서 고르는 것이 기본</b> — 고객사 이름 · <code>S3/O1011</code> · '
        '<code>1011</code> 로 찾고, 이미 PUI 프로젝트가 쓰는 코드에는 <b>이미 쓰는 중</b> 이 붙는다. '
        '여기서 <b>코드를 발급하지는 않는다</b>(발급은 <code>SOB-02</code>). '
        '이름은 비워도 된다 — 비우면 목록 · 제목에 S/O 가 나온다.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O52_아이글 출석부', '개요',
                      tab_overview('PDS3_S3_O52_아이글 출석부'),
                      badges={'프로젝트 / 할당 코드': '0', '원본 시트': '1007행',
                              '컨트롤러 이미지': '0'}),
              overlay=add_modal(), height=860),
        [('[＋ PUI 프로젝트]', '클릭', '추가 창', '왼쪽 목록 제목 줄 오른쪽 끝'),
         ('원장 목록', '클릭', '코드 선택',
          '<b>S{n}/O{n} · 고객사-오너</b> · 이미 쓰는 코드는 <b>이미 쓰는 중</b>'),
         ('검색칸', '입력', '목록 거르기', '고객사 이름 · <code>S3/O1011</code> · <code>1011</code>'),
         ('결과 없음', '표시', '—',
          '<b>찾는 코드가 없습니다. 원장에 없는 코드는 직접 입력 으로 넣어주세요.</b>'),
         ('[추가]', '클릭', '목록에 더하고 선택', '코드를 고르기 전에는 <b>흐리다</b>'),
         ('코드 안 고름', '표시', '—', '<b>원장에서 코드를 골라주세요.</b>'),
         ('[취소] · 바깥 영역', '클릭', '닫기', '')]))

    boards.append((
        'S11', '할당 코드 직접 입력 · 같은 S/O', '오류',
        '원장에 없는 코드(개발 · 테스트용 S9999 같은 것)는 <b>직접 입력</b>으로 Section · Owner 를 '
        '적는다 <code>PC-378</code>. 같은 코드에 프로젝트가 여럿일 수 있어(Book 범위로 나뉜 배정) '
        '<b>같은 S/O 는 이름으로 구분</b>한다 — 이름 없이 추가하면 막는다.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content('PDS3_S3_O52_아이글 출석부', '개요',
                      tab_overview('PDS3_S3_O52_아이글 출석부'),
                      msg='같은 S3/O1011 가 이미 있습니다 — 구분할 이름을 넣어주세요.', bad=True,
                      badges={'프로젝트 / 할당 코드': '0', '원본 시트': '1007행',
                              '컨트롤러 이미지': '0'}),
              overlay=add_modal('manual', name=''), height=860),
        [('[직접 입력]', '클릭', '숫자 입력칸', 'Section · Owner'),
         ('숫자가 아님', '표시', '—', '<b>Section · Owner 를 숫자로 넣어주세요.</b>'),
         ('같은 S/O · 이름 없음', '표시', '—',
          '<b>같은 S{n}/O{n} 가 이미 있습니다 — 구분할 이름을 넣어주세요.</b>'),
         ('같은 S/O · 같은 이름', '표시', '—',
          '<b>이미 있는 PUI 프로젝트입니다 — S{n}/O{n} 「{이름}」.</b>'),
         ('코드 종류', '선택', '—', '<b>PDS3</b>(기본) · PDS2')]))

    empty_raw = card(
        ('<div style="display:flex;align-items:center;gap:8px;padding:10px 12px;'
         'border-bottom:1px solid #eef0f4;flex-wrap:wrap">%s%s%s%s%s<span style="flex:1"></span>%s%s</div>'
         % (btn('⬆ 원본 시트 업로드'), btn('엑셀에서 붙여넣기'), btn('＋ 행'), btn('＋ 열'), info(),
            btn('불러온 원본으로', 'ghost_off'), btn('저장', 'primary_off')))
        + ('<div style="padding:16px"><div style="font-size:12.5px;color:#9ca3af;padding:20px;'
           'border:1px dashed #e5e7eb;border-radius:10px;text-align:center">원본 시트가 없습니다. '
           '<b>⬆ 원본 시트 업로드</b> 로 엑셀을 올리거나 <b>엑셀에서 붙여넣기</b> 로 넣어주세요.'
           '</div></div>'))
    boards.append((
        'S12', '추가한 PUI 프로젝트 (원본 시트 비어 있음)', '변형',
        '추가하면 목록 맨 아래에 붙고 <b>그 프로젝트가 선택</b>된다 — '
        '<b>PUI 프로젝트를 추가했습니다 — {이름}.</b> 상단 요약의 <b>할당</b> 수도 올라간다. '
        '새 프로젝트는 <b>원본 시트가 비어 있어</b> 올리라는 안내가 보인다. '
        '개요 탭 아래 <b>[이 PUI 프로젝트 삭제]</b> 는 <b>화면에서 추가한 프로젝트에만</b> 나온다 '
        '— 불러온 할당은 지우지 않는다 <code>PC-378</code>.',
        frame('PRJ-06', 'PUI 코드 (페이퍼)',
              content(NEW[0], '원본 시트', empty_raw, allocs=7, projects=56,
                      msg='PUI 프로젝트를 추가했습니다 — 테스트 컨트롤러.', extra=NEW,
                      badges={'프로젝트 / 할당 코드': '0', '원본 시트': '0행',
                              '컨트롤러 이미지': '0'}), height=800),
        [('상단 알림', '표시', '—', '<b>PUI 프로젝트를 추가했습니다 — {이름 또는 S/O}.</b>'),
         ('원본 시트 없음', '표시', '—',
          '<b>원본 시트가 없습니다. ⬆ 원본 시트 업로드 로 엑셀을 올리거나 엑셀에서 붙여넣기 로 '
          '넣어주세요.</b>'),
         ('[이 PUI 프로젝트 삭제]', '클릭', '확인창 → 삭제',
          '<b>추가한 PUI 프로젝트를 지웁니다 — {이름}. 올린 원본 시트 · 프로젝트 표 · 컨트롤러 '
          '이미지도 함께 사라집니다. 계속할까요?</b> → <b>추가한 PUI 프로젝트를 지웠습니다.</b>'),
         ('불러온 할당', '—', '삭제 없음', '원장에서 불러온 할당에는 삭제가 <b>나오지 않는다</b>'),
         ('저장 위치', '—', '<b>미결</b>', '⚠ §7 — 추가한 프로젝트도 브라우저 저장')] + NAV))

    intro = ('<b>PUI(Paper UI) = 종이 위 컨트롤러</b>에 쓰이는 코드. '
             '할당 코드는 <b>원장에서 불러오고</b>(발급은 <code>SOB-02</code>), 이 화면은 그 할당에 '
             '<b>배정표(원본 시트)를 올리고 고쳐 두는</b> 자리다 <code>PC-377</code>. '
             '구성은 <b>좌 280px 할당 목록 / 우 탭 4개</b> — '
             '<b>개요 · 프로젝트 / 할당 코드 · 원본 시트 · 컨트롤러 이미지</b>. '
             '기능 매핑 · 좌표 상세 탭은 없앴다 — 시트마다 모양이 달라 <b>원본 시트 하나</b>로 둔다. '
             '목록에 없는 코드는 <b>[＋ PUI 프로젝트]</b> 로 만든다 — 할당 코드는 '
             '<b>원장에서 고르거나 직접 적는다</b> <code>PC-378</code>. '
             '고친 값은 <b>브라우저에 저장</b>된다(팀 공용 저장은 미결). · 원장 데이터')
    return page(CODE, NAME, PRD, intro, boards)
