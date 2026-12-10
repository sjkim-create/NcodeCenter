"use client";

// 교재(편집 프로젝트) 소유 고객사 `PC-392`
// - 서비스 티켓과 교재는 서로 연결하지 않는다 — casterN 은 서비스 티켓을 쓰지 않는다(서비스 티켓 메뉴는 그대로 둔다).
//   (`PC-289` · `PC-290` · `PC-291` ③~⑥ · `PC-292` 의 「서비스 티켓 = 하위 고객사」 연결 폐기)
// - 새 편집 데이터는 nproj 코드를 할당받은 고객사에 교재가 생긴다 `PC-284`.
// - 공용(커먼) 코드: 교재 등록 때 고른 **사용 고객사(하위 고객사)** 가 교재 소유 고객사다.
//   사용 고객사가 없으면 **상위 고객사**(공용 코드 보유 고객사) 소유다.
// - 예전에 시스템이 자동으로 만든 casterN 서비스 티켓(`PC-292` 테스트 티켓)은 한 번 지운다.
import { EDIT_CUSTOMERS } from "./editingData";
import { loadCustomCustomers } from "./editingCustomers";
import { commonCodeOf } from "./commonCodes";
import { removeServiceTickets } from "./serviceTicketStore";
import { EDIT_BOOKS } from "./codeUsage";
import { overridesMap } from "./editOverrides";

export type EditBook = { cust: string; k: string; s: number; o: number; b: number; t: string; cu?: string; d?: string };

const EDIT_KEY = (name: string) => `ncc-edit14-${name}`;   // EditingDetailView 와 같은 키

/** 모든 편집 프로젝트의 교재 — 브라우저 저장분이 있으면 그것, 없으면 시드 */
export function allEditBooks(): EditBook[] {
  const out: EditBook[] = [];
  const names = [...EDIT_CUSTOMERS.map((c) => c.customer), ...loadCustomCustomers().map((c) => c.customer)];
  for (const name of [...new Set(names)]) {
    let rows: Partial<EditBook>[] | undefined;
    try { const raw = typeof window !== "undefined" ? localStorage.getItem(EDIT_KEY(name)) : null; if (raw) rows = JSON.parse(raw); } catch { /* */ }
    if (!rows) rows = (EDIT_CUSTOMERS.find((c) => c.customer === name)?.bookRows ?? []) as Partial<EditBook>[];
    for (const r of rows) {
      if (r.s == null || r.o == null || r.b == null) continue;
      out.push({ cust: name, k: r.k ?? "N", s: r.s, o: r.o, b: r.b, t: r.t ?? "", cu: (r.cu ?? "").trim() || undefined, d: r.d });
    }
  }
  return out;
}

/** 편집에서 쓴 Book — 키 발급 「빈 구간」에서 뺀다 `PC-383`
 *  ① 코드 원장의 편집 교재(편집 상태 · 교재명 있음) ② 편집 프로젝트 교재(브라우저 편집분 포함) ③ 편집으로 표시한 Book(ea=1)
 *  PDS2 · PDS3 · PDS4 는 Book 자리를 함께 쓰므로 코드 종류를 가리지 않는다 · OID(index 전용)는 뺀다 */
export function editedBooksIn(section: number, owner: number, lo: number, hi: number): number[] {
  const oid = (k: string) => k === "O" || k === "A";
  const set = new Set<number>();
  const hit = (k: string, s: number, o: number, b: number) => { if (!oid(k) && s === section && o === owner && b >= lo && b <= hi) set.add(b); };
  for (const r of EDIT_BOOKS) if (!r.nb && !r.fromProject && (r.status === "편집" || (r.title || "").trim() !== "")) hit(r.k, r.sec, r.owner, r.book);
  for (const bk of allEditBooks()) hit(bk.k, bk.s, bk.o, bk.b);
  for (const [key, v] of Object.entries(overridesMap())) {
    if (v.ea !== 1) continue;
    const [k, s, o, b] = key.split("/");
    hit(k, Number(s), Number(o), Number(b));
  }
  return [...set].sort((a, b) => a - b);
}

/** 교재 소유 고객사 — 공용 코드면 교재에 등록한 사용 고객사(하위) → 없으면 공용 코드 보유(상위) 고객사 → 그 밖은 편집 프로젝트 고객사 `PC-392` */
export function ownerOfBook(bk: EditBook): { name: string; by: "book" | "parent" | "project" } {
  const cc = commonCodeOf(bk.k === "O" ? "A" : bk.k, bk.s, bk.o);
  if (!cc) return { name: bk.cust, by: "project" };
  const cu = (bk.cu ?? "").trim();
  if (cu && cu !== cc.company) return { name: cu, by: "book" };
  return { name: cc.company, by: "parent" };
}

// ── 예전 자동 발급 casterN 서비스 티켓 정리(1회) `PC-392` ─────────────────
//   `PC-292` 에서 시스템이 기존 공용 코드 교재의 사용 고객사에 자동으로 만든 티켓(발급자 「시스템」 · 테스트 티켓)만 지운다.
//   담당자가 직접 지정한 서비스 티켓은 그대로 둔다.
const PURGE_KEY = "ncc-svc-purge-auto-v1";
export function purgeAutoServiceTickets(): number | null {
  if (typeof window === "undefined") return null;
  try { if (localStorage.getItem(PURGE_KEY)) return null; } catch { return null; }
  const n = removeServiceTickets((t) => t.by === "시스템" && !!t.test && t.service === "CASTERN");
  try { localStorage.setItem(PURGE_KEY, new Date().toISOString()); localStorage.removeItem("ncc-svc-align-v2"); } catch { /* */ }
  return n;
}
