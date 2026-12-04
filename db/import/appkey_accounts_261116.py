# -*- coding: utf-8 -*-
"""261116 App Key 계정 정보(계정별 티켓 · 코드 소유 고객사 매칭) — 두 대장 빌드가 함께 쓴다  `PC-323`

원본: db/source/261116_APP KEY 계정 정보.xlsx  시트 「계정별 티켓」
  열: 계정 | 고객사 | 티켓타입 | 티켓영역(S O B) | 만료일 | 오너코드 발급 리스트 매칭 목록 | 구분
  · 계정이 빈 행 = 위 계정의 티켓이 이어진다
  · 「매칭 목록」 = 그 티켓 코드를 가진 고객사(NcodeCenter 고객사 「이름-오너」로 찾는다)
  · 「구분」 = DB 제외 · 삭제 등 — 이 행은 연결에 쓰지 않는다

쓰는 곳
  · build_caster_ledger.py : N Key 만 받은 계정(NKEY_ONLY)은 App Key 대장에서 빼고,
                             나머지 계정은 티켓마다 코드 소유 고객사(coRef)를 달아 여러 고객사에 잇는다
  · build_ticket_ledger.py : NKEY_ONLY 계정의 티켓을 N Key 대장에 더한다
"""
import os
import re

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "source", "261116_APP KEY 계정 정보.xlsx")

# 확인 결과(2026-11-16) — Caster 사용에 필요한 N Key 만 받았고 SDK 를 쓰지 않아 App Key 발급 이력이 없다
#   → App Key 관리에서 빼고 N Key 관리에 더한다 `PC-323`
NKEY_ONLY = {
    "edupresso@gmail.com", "neotest@neolab.net", "sb.son@funcrews.com", "sungkyu.chun@mackerly.com",
    "tuan.pham@iuedu.vn", "vsritharan@scholastic.asia", "yeonwoong.jo@nhnedu.com",
}
NKEY_ONLY_NOTE = "Caster 사용에 필요한 N Key 만 발급 · SDK 미사용으로 App Key 발급 이력 없음(2026-11-16 확인) — App Key 대장에서 옮김"
SKIP_GUBUN = ("DB 제외", "삭제")

# ── 앱키 중복 확인 결정(2026-12-04) `PC-379` ──────────────────────────────
# 대장(Caster)에 없던 App Key 계정을 더한다 — 이 고객사에만 등록(다른 티켓은 아래에서 따로 처리)
ADD_ACCOUNTS = {
    "support@acebiotek.com": "ACE Solution-700",   # ACE Solution (S44 O700 B0) 으로 등록
}
# App Key 가 아니라 N Key 로 볼 티켓 — (계정, Section, Owner) → N Key 고객사
TICKET_TO_NKEY = {
    ("support@acebiotek.com", 3, 28): "엠베스트-28",   # 엠베스트 (S3 O28 B0-2): N Key
}
TICKET_TO_NKEY_NOTE = "앱키 중복 확인(2026-12-04) — App Key 가 아니라 N Key 로 정리"
# 티켓 발급 사유(메일 이력) — (계정, Section, Owner) → 티켓 메모. 두 고객사 모두 등록 유지
TICKET_NOTES = {
    ("liangshishu.service@gmail.com", 3, 27): "네오노트 — Neo studio 노트서버를 이용할 수도 있어 발급(메일 이력)",
    ("liangshishu.service@gmail.com", 3, 111): "Liangshishu 단독 코드 — 추후 자사 앱에서 쓸 예정으로 발급 · Neo studio 서비스 미사용(메일 이력)",
}
# ── 공용코드(네오노트 S3/O27)로 받은 App Key 티켓(2026-12-04) `PC-380` ──────────
# 네오노트 고객사에 바로 발급하지 않고, 네오노트 아래 **하위 고객사**를 만들어 그 고객사에 단다
#   이름 → (코드 타입 k, Section, Owner) — 공통코드 사용 고객사(하위)로 등록 · 고객사 레코드도 만든다
SUB_COMPANIES = {
    "liangshishu(네오노트)": ("N", 3, 27),
    "Mark Singleton": ("N", 3, 27),
}
# (계정, Section, Owner, Book 시작) → 티켓 고객사(하위)
TICKET_COMPANY = {
    ("liangshishu.service@gmail.com", 3, 27, 1239): "liangshishu(네오노트)",
    ("msingleton@notebot.ai", 3, 27, 524): "Mark Singleton",
}
ADD_ACCOUNTS["msingleton@notebot.ai"] = "Mark Singleton"   # 대장(Caster)에 없던 계정 — 하위 고객사 Mark Singleton 으로 등록
# ── Owner 가 범위인 App Key 티켓(2026-12-04) `PC-382` ─────────────────────────
# 적재할 때 Owner 수만큼 티켓을 나눈다 · 나눈 티켓은 기존 티켓 ID 를 잇지 않는다(splitFrom 표시 → 화면에서 수정 막음)
#   대장(Caster)에 없던 계정 — 고객사는 티켓 Owner 마다 매칭 목록으로 찾는다(None). 못 찾으면 「고객사 미연결」
for _em in ("jphan32@postmath.co.kr", "support@icsolutions.pl", "support@inkwrx.com"):
    ADD_ACCOUNTS[_em] = None
SYNC_REV = 382   # 이미 시드된 브라우저에 한 번 더 맞출 때의 표시 — 이 값이 바뀌면 다시 맞춘다


def _cell(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def _span(tok, key):
    """'O300-301' → (300, 301) · 'B0' → (0, 0)"""
    m = re.search(key + r"\s*(\d+)(?:\s*-\s*(\d+))?", tok)
    if not m:
        return None, None
    a = int(m.group(1))
    return a, int(m.group(2)) if m.group(2) else a


def parse_area(txt):
    s0, _ = _span(txt, "S")
    o0, o1 = _span(txt, "O")
    b0, b1 = _span(txt, "B")
    if s0 is None or o0 is None:
        return None
    return {"section": s0, "owner": o0, "ownerEnd": o1 if o1 != o0 else None, "bookStart": b0, "bookEnd": b1}


def match_name(v):
    """매칭 목록 → 고객사 이름(없으면 '') — 「미입력 고객사 ==> X」 는 X, 괄호 설명은 뺀다"""
    s = _cell(v)
    if "==>" in s:
        s = s.split("==>", 1)[1]
    s = re.sub(r"\((?:고객사|추가)[^)]*\)", "", s).strip()   # 「(고객사 추가 등록)」 같은 설명만 뺀다 — (주) 는 둔다
    if not s or s in ("미입력 고객사", "전 범위 할당", "퇴사자 계정"):
        return ""
    return s


def rows():
    """[{id, company, pt, area, until, match, gubun}] — 계정이 빈 행은 위 계정으로 채운다"""
    wb = openpyxl.load_workbook(SRC, data_only=True)
    ws = wb.worksheets[0]
    out, cur_id, cur_co = [], "", ""
    for r in ws.iter_rows(min_row=2, values_only=True):
        r = list(r) + [None] * 8
        if _cell(r[0]):
            cur_id, cur_co = _cell(r[0]), _cell(r[1])
        if not cur_id:
            continue
        area = parse_area(_cell(r[3])) if _cell(r[3]) else None
        until = ""
        if r[4] is not None:
            try:
                until = r[4].date().isoformat()
            except Exception:
                until = _cell(r[4])[:10]
        out.append({"id": cur_id, "company": cur_co, "pt": _cell(r[2]), "area": area,
                    "until": "무제한" if until.startswith("2099") else until,
                    "match": match_name(r[5]), "gubun": _cell(r[6])})
    return out


def resolve_company(companies, name, section, owner):
    """매칭 이름 + Section · Owner → 고객사 관리 고객사 — 「이름-S-O」 → 「이름-O」 → 이름 그대로"""
    if not name:
        return None
    norm = lambda s: re.sub(r"[\s()（）\-_.,]", "", str(s or "").lower())
    for want in (f"{name}-{section}-{owner}", f"{name}-{owner}"):
        hit = next((c for c in companies if norm(c["name"]) == norm(want)), None)
        if hit:
            return hit
    return next((c for c in companies if norm(c["name"]) == norm(name)), None)
