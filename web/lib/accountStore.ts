"use client";

// 서비스 계정 + App Key 서비스 DB (목업 · localStorage)
// - 계정: 서비스 로그인용 (회사정보·ID(email)·PWD·NAME·ADDR·HOMEPAGE)
//   한 고객사(companyId)에 계정을 여러 개 등록할 수 있다(개수 제한 없음). ID(email)만 전체에서 유일.
// - App Key: 관리자가 발급 → 이 스토어(서비스 DB)에 등록 + 계정과 연동. 계정 로그인 시 연동된 SOBP로 작업
// - services(사용처): 이 계정이 연동되는 서비스 — 중복 선택 가능.
//   한 계정으로 여러 서비스를 쓸 수 있고, 각 서비스는 자기 계정만 로그인시킨다.
//   (CasterN = Caster U 웹 편집툴 / FORMSOLUTION = 폼솔루션 / SDK = 직접 연동)
// - settings(서비스별 설정): 서비스마다 권한·설정 항목이 다르다.
//   지금 권한 체계가 정의된 서비스는 CasterN 뿐이고, 나머지는 준비중이라 설정 항목이 없다.
import { useSyncExternalStore } from "react";
import { isCasterExcluded } from "./ledgerExclude";
import casterLedger from "@/data/caster-ledger.json";
import { normAppKeyPerms } from "./appKeyPerms";

// 사용처(연동 서비스) — 계정 로그인 허용 범위를 가르는 값
// ── 인증 서비스 `PC-076` ──────────────────────────
// **인증 서비스** = 이 계정이 우리 서비스 어디에 로그인하나(외부 고객사의 사용 인증).
//   고객사 관리의 **사용 서비스**(우리가 그 고객사를 어느 서비스로 다루나)와는 다른 값이다.
// 고르는 값은 2개뿐이고, **아무것도 고르지 않으면 = SDK 연동(코드만 할당)** — App Key 만 발급한다.
export type AccountService = "CASTERN" | "FORMSOLUTION" | "SDK";
// SDK 는 **고르는 값이 아니다** — 옛 데이터 호환용으로만 타입에 남긴다(= 선택 없음).
export const SDK_ONLY_LABEL = "SDK 연동 (코드만 할당)";
// ready=false → 인증 서비스로 선택은 되지만 권한·설정은 아직 정의되지 않음(준비중)
export const ACCOUNT_SERVICES: { v: AccountService; label: string; desc: string; ready: boolean }[] = [
  // 안내문 `PC-104` — 고객사 관리의 casterN(우리가 편집)과 구분한다
  { v: "CASTERN", label: "CasterN", desc: "casterN 서비스를 사용하기 위한 계정과 App Key 를 발급하여, 발급된 계정으로 CasterN 서비스를 직접 사용하는 고객사", ready: true },
  { v: "FORMSOLUTION", label: "폼솔루션", desc: "폼솔루션 서비스 · 계정 로그인", ready: false },
];
export const accountServiceLabel = (v?: string) => ACCOUNT_SERVICES.find((s) => s.v === v)?.label ?? "미지정";
// 고른 인증 서비스 표기 — 비어 있으면 SDK 연동(코드만 할당) `PC-076`
export const authServiceText = (svcs?: AccountService[]) => {
  const s = (svcs ?? []).filter((v) => v === "CASTERN" || v === "FORMSOLUTION");
  return s.length ? s.map(accountServiceLabel).join(" · ") : SDK_ONLY_LABEL;
};
// 권한·설정 화면이 준비된 서비스인지 — false면 등록 화면에서 「준비중」으로 노출한다.
export const accountServiceReady = (v?: string) => ACCOUNT_SERVICES.find((s) => s.v === v)?.ready ?? false;

// CasterN 사용자 권한 6종 — 계정마다 개별 선택 또는 모두 선택한다. (사용처에 CasterN 이 포함될 때만 의미)
//   ※ 「App 페이지 설정」 은 권한 항목에서 뺐다 `PC-058`.
//   ※ `PC-103` 에서 대장의 Web Caster 권한 키 20종으로 바꿨다가 **6종 체크로 되돌렸다** `PC-105` —
//      대장의 키는 아래 LEDGER_TO_PERM 으로 6종에 접어서 넣는다(리소스 Add·Delete·DragDrop 중 하나라도 true → 리소스 편집).
//   ※ 권한 키는 **소문자 snake_case** 이고 화면에는 「라벨 (키)」 로 보인다 `PC-106` — 예: 프로젝트 생성 (project_new)
export type CasterPerm =
  | "project_new" | "symbol_edit" | "resource_edit"
  | "export_ncode_pdf" | "export_ncp2" | "export_app_package";
export const CASTERN_PERMS: { v: CasterPerm; label: string; desc: string }[] = [
  { v: "project_new", label: "프로젝트 생성", desc: "편집 프로젝트를 새로 만든다" },
  { v: "symbol_edit", label: "심볼 편집", desc: "심볼(코드 영역) 편집" },
  { v: "resource_edit", label: "리소스 편집", desc: "음원·이미지 등 리소스 편집" },
  { v: "export_ncode_pdf", label: "Ncode PDF 내보내기", desc: "Ncode가 입혀진 PDF 출력" },
  { v: "export_ncp2", label: "NCP2 내보내기", desc: "NCP2 파일 내보내기" },
  { v: "export_app_package", label: "App용 패키지 내보내기", desc: "App에서 쓰는 패키지 내보내기" },
];
export const ALL_PERMS: CasterPerm[] = CASTERN_PERMS.map((p) => p.v);
/** 화면 표기 — 「라벨 (키)」 `PC-106` */
export const permLabel = (v: string) => { const p = CASTERN_PERMS.find((x) => x.v === v); return p ? `${p.label} (${p.v})` : v; };
// 옛 대문자 키(PROJECT_CREATE …) → 소문자 키 `PC-106`
const OLD_UPPER: Record<string, CasterPerm> = {
  PROJECT_CREATE: "project_new", SYMBOL_EDIT: "symbol_edit", RESOURCE_EDIT: "resource_edit",
  EXPORT_NCODE_PDF: "export_ncode_pdf", EXPORT_NCP2: "export_ncp2", EXPORT_APP_PACKAGE: "export_app_package",
};
// 대장(Web Caster)의 권한 키 → 6종 `PC-105`. 여기 없는 키(Settings·Tool·Ncode·Nproj 등)는 화면에 두지 않는다.
const LEDGER_TO_PERM: Record<string, CasterPerm> = {
  "Project/New/Enabled": "project_new",
  "Edit/Symbol/Enabled": "symbol_edit",
  "Edit/Resource/Add/Enabled": "resource_edit", "Edit/Resource/Delete/Enabled": "resource_edit", "Edit/Resource/DragDrop/Enabled": "resource_edit",
  "Export/NcodePDF/Enabled": "export_ncode_pdf",
  "Export/NCP/Enabled": "export_ncp2",
  "Export/PackageForApp/Enabled": "export_app_package",
};
// 저장된 권한 정리 — 옛 6종은 그대로, `PC-103` 때 저장된 키 형식은 6종으로 접는다
const migratePerms = (ps?: string[]): CasterPerm[] =>
  [...new Set((ps ?? []).map((p) => (ALL_PERMS as string[]).includes(p) ? (p as CasterPerm) : OLD_UPPER[p] ?? LEDGER_TO_PERM[p]).filter(Boolean) as CasterPerm[])];

// 서비스별 설정 — 서비스마다 지정 항목이 다르다.
// CasterN: 사용자 권한 6종. 나머지 서비스는 아직 정의된 항목이 없다(준비중).
export type ServiceSettings = { perms?: CasterPerm[] };
export type AccountSettings = Partial<Record<AccountService, ServiceSettings>>;

export type CasterAccount = {
  id: string;          // = 로그인 ID(email)
  services: AccountService[];   // 사용처 — 이 계정이 연동되는 서비스(중복 선택 가능)
  settings?: AccountSettings;   // 서비스별 권한·설정
  pwd: string;
  name: string;
  companyId: number;
  company: string;     // 회사명
  addr: string;
  homepage: string;
  phone?: string;
  /** @deprecated 사용기간은 **App Key(티켓)별 기간**으로 이동했다 `PC-117` — 계정 속성이 아니다. 옛 데이터 호환용으로만 남긴다(hydrate 에서 App Key.since 로 옮긴다). */
  since?: string;
  /** @deprecated `PC-117` — App Key.until 로 이동. */
  until?: string;
  // 계정 구분 `PC-128` — service = 고객사 관리의 서비스 로그인 계정(사용 서비스 권한) / key = App Key 관리의 키 발급 계정
  //   비어 있으면 key — 개발팀 Caster 대장 시드(seeded)도 App Key 관리 계정이다 `PC-148`
  scope?: AccountScope;
  // 계정 상태 `PC-135` — 비활성이면 서비스에 로그인할 수 없다. 비어 있으면 활성
  active?: boolean;
  lastLoginAt?: string;   // 최근 접속일시 — 서비스(CasterN 등) 로그인 기록. 없으면 「접속 기록 없음」 `PC-135`
  coRef?: number;      // 고객사 관리 고객사 id — App Key 관리에서 고객사를 불러와 만든 계정 `PC-153` (옛 대장 계정은 고객사명으로 잇는다)
  // 함께 연결된 고객사 id — 한 계정(email)이 여러 고객사에 걸쳐 등록된다(옛 대장 · 261116 계정 정보) `PC-323`
  //   본 고객사(coRef · company)는 넣지 않는다. 티켓마다 coRef 로 어느 고객사 티켓인지 가른다
  coRefs?: number[];
  owner?: boolean;     // 고객사 OWNER 계정 — 서비스 계정 중 **고객사당 1명** `PC-159`
  seeded?: boolean;    // 개발팀 대장에서 들어온 계정 — 비밀번호는 저장하지 않았다(「대장 참조」) `PC-103`
  note?: string;       // 대장의 안내문(영업용 테스트 계정 등)
  // 티켓 — **계정에 소속**된다(App Key 소속 아님) `PC-206`. 계정당 여러 개 · SOBP 가 바뀌면 키 대신 티켓을 더 발급한다
  tickets?: KeyRange[];
  // App Key 권한 — Caster 권한 20항목 true / false `PC-207`. 기본 모두 false, 대장 계정은 대장 값
  keyPerms?: Record<string, boolean>;
  // 권한을 한 번 저장하면 확정 — 이후 화면에서 바꿀 수 없다(변경은 DB 직접) · 대장 계정은 대장 값으로 확정 `PC-275`
  keyPermsFixed?: boolean;
  createdAt: string;
  /** @deprecated 단일 사용처 시절 필드 — hydrate 에서 services 로 옮긴다 */
  service?: AccountService;
  /** @deprecated CasterN 권한 — hydrate 에서 settings.CASTERN.perms 로 옮긴다 */
  perms?: CasterPerm[];
};

export type AccountScope = "service" | "key";
export const accountScope = (a: CasterAccount): AccountScope => a.scope ?? "key";   // Caster 대장 시드 = App Key 관리 `PC-148`
export const isActive = (a: CasterAccount) => a.active !== false;   // 계정 상태 `PC-135`
// 계정의 CasterN 권한 — 사용처에 CasterN 이 없으면 빈 배열
export const casternPerms = (a?: CasterAccount): CasterPerm[] =>
  a && a.services?.includes("CASTERN") ? a.settings?.CASTERN?.perms ?? [] : [];
export const hasService = (a: CasterAccount | undefined, s: AccountService) => !!a?.services?.includes(s);
// App Key — **한 계정에 1개**만 발급하고, 그 계정의 **사용처 전체에 공통**으로 쓴다 `PC-050`
//   좌표는 **고객사가 가진 S/O** 안에서 **B·P 영역만 계정마다 다르게** 잡는다 `PC-059`.
// 코드 범위(티켓) — App Key 하나에 **여러 개**를 물릴 수 있다 `PC-103`
//   대장에서 한 계정이 PDS2·PDS3 를 함께 쓰거나(네오랩), 같은 Owner 안에서 Book 구간을 여러 번 받은(tranwisdom) 경우가 있다.
//   S·O 는 대장이 구간(0~1023)으로 준 것도 있어 *End 를 둔다. Book·Page 가 비어 있으면 null.
export type KeyRange = {
  pt: string;
  section: number; sectionEnd?: number | null;
  owner: number; ownerEnd?: number | null;
  bookStart: number | null; bookEnd: number | null; bookVol?: number;
  pageStart: number | null; pageEnd: number | null; pageVol?: number;
  count?: number | null;   // 대장의 수량(권수)
  // 사용기간 — **범위(=티켓)별로 유지되는 기간** `PC-118`. 범위를 추가(=발급)할 때 함께 지정한다.
  //   비어 있으면 App Key 의 since/until 로 대체(대장 시드 호환).
  since?: string;          // 사용기간 시작 (YYYY-MM-DD)
  until?: string;          // 사용기간 끝 (YYYY-MM-DD / "무제한")
  ticketId?: number;       // 원장(Key 발급 목록) 티켓 id — [티켓 삭제] 시 함께 제거 `PC-121`
  coRef?: number;          // 이 티켓의 고객사(코드 소유 고객사) — 비면 계정의 본 고객사 `PC-323`
  splitFrom?: string;      // Owner 범위 레거시 티켓을 나눈 것 — 원래 범위(S/O~/B~). 기존 티켓 ID 미연동 → 수정 불가 `PC-382`
  note?: string;
  info?: string;           // 티켓 Info — 티켓 메모(예: sample) `PC-206`. 없으면 note(대장 안내)
  name?: string;           // 티켓 이름 — 비우면 {고객사}_{S}s_{O}o_{Book Size}b_{Page Size}p_{발급일} `PC-261` `PC-263`
  // 정산 — N Key 와 같은 4종(미정 · 유료 · 무료 · 체험) `PC-177`. 범위(=티켓)마다 둔다
  billing?: "미정" | "유료" | "무료" | "체험";
  amount?: number;
  currency?: "KRW" | "USD";   // 금액 통화 `PC-202`
  fxRate?: number;            // 환율 기록(1 USD = n원 · 수기) `PC-202`
  trialUntil?: string;
  billNote?: string;
  billedAt?: string;
  billedBy?: string;
};
export type AppKey = {
  id: number;
  key: string;         // 발급 App Key — **영문·숫자 29자 난수** `PC-066` · 대장에 키가 없으면 "" (미기재)
  accountId: string;   // 연동 계정(email)
  services: AccountService[];   // 사용처 — 계정의 사용처 전체(공통)
  company: string;
  ranges?: KeyRange[]; // 옛 저장 위치 — 티켓은 계정(tickets)으로 옮겼다 `PC-206`. 남은 값은 불러올 때 옮기고 [] 로 둔다
  seeded?: boolean;    // 대장 시드 `PC-103`
  pt: string; section: number; owner: number; bookStart: number; bookEnd: number;
  bookVol: number;     // Book Volume — 발급 권수 (bookEnd = bookStart + bookVol - 1)
  pageStart: number; pageEnd: number;
  pageVol?: number;    // Page Volume — 발급 페이지 수 (pageEnd = pageStart + pageVol - 1) `PC-059`
  // 사용기간 — **티켓(발급)별로 유지되는 기간** `PC-117`. 계정 속성이 아니다(재발급 시 새 기간).
  since?: string;      // 사용기간 시작 (YYYY-MM-DD)
  until: string;       // 사용기간 끝 (만료 YYYY-MM-DD) / "무제한"
  createdAt: string;
  /** @deprecated 사용처별 키였던 시절 필드 — hydrate 에서 services 로 옮긴다 */
  service?: AccountService;
};
// App Key 값 = **영문 소문자·숫자가 섞인 29자 난수** `PC-066` `PC-207` — 개발팀이 발급하는 키와 같은 모양
//   (예: 32b019140790385d8cb6fa32d9b81). 접두어(ncc_live_ 등)를 붙이지 않는다. 옛 대소문자 키도 그대로 둔다.
export const APP_KEY_LEN = 29;
const APP_KEY_CHARS = "0123456789abcdef";
export function genAppKey(): string {
  const buf = new Uint32Array(APP_KEY_LEN);
  (globalThis.crypto ?? window.crypto).getRandomValues(buf);
  return Array.from(buf, (n) => APP_KEY_CHARS[n % APP_KEY_CHARS.length]).join("");
}
const isAppKey = (v: string) => new RegExp(`^[0-9A-Za-z]{${APP_KEY_LEN}}$`).test(v);

// 계정의 App Key — 1개만 있다
export const appKeyOf = (s: { appKeys: AppKey[] }, accountId: string) =>
  s.appKeys.find((k) => k.accountId === accountId);
// App Key 의 코드 범위 목록 — ranges 가 없으면 낱개 필드를 한 범위로 `PC-103`
export const keyRanges = (k: AppKey): KeyRange[] =>
  Array.isArray(k.ranges) ? k.ranges : [{ pt: k.pt, section: k.section, owner: k.owner, bookStart: k.bookStart, bookEnd: k.bookEnd,
    bookVol: k.bookVol, pageStart: k.pageStart, pageEnd: k.pageEnd, pageVol: k.pageVol }];
const span = (a: number | null | undefined, b?: number | null) =>
  a == null ? "—" : b != null && b !== a ? `${a}~${b}` : `${a}`;
/** 범위 한 줄 표기 — "PDS3 S3/O450/B0~238/P0~511" */
export const rangeText = (r: KeyRange) =>
  `${r.pt} S${span(r.section, r.sectionEnd)}/O${span(r.owner, r.ownerEnd)}/B${span(r.bookStart, r.bookEnd)}/P${span(r.pageStart, r.pageEnd)}`;
export const rangeBooks = (r: KeyRange) =>
  r.count ?? (r.bookStart != null && r.bookEnd != null ? r.bookEnd - r.bookStart + 1 : null);
// 범위(=티켓)의 사용기간 — 범위에 없으면 App Key 의 기간으로 대체(대장 시드) `PC-118`
export const rangePeriod = (k: { since?: string; until?: string } | undefined, r: KeyRange) => ({
  since: r.since ?? k?.since ?? "",
  until: r.until ?? k?.until ?? "무제한",
});
/** 계정의 티켓 — 계정 소속 `PC-206` */
export const accountTickets = (a?: CasterAccount): KeyRange[] => a?.tickets ?? [];
/** 티켓 Type 코드 — Caster 티켓 표기(PDS3 = N3C6 · PDS2 = G3C6 · PDS4 = S1C6) `PC-206` */
export const TYPE_CODE: Record<string, string> = { PDS3: "N3C6", PDS2: "G3C6", PDS4: "S1C6", Scode: "S1C6" };
export const typeCode = (pt: string) => TYPE_CODE[pt] ?? pt;
/** 티켓 Period — YYMMDD. 무제한 = 991231 `PC-206` */
export const periodCode = (until?: string) =>
  !until || until === "무제한" ? "991231" : until.replace(/-/g, "").slice(2, 8);
export const ticketInfo = (r: KeyRange) => r.info ?? r.note ?? "";
// App Key 티켓 이름 — .nkey 파일명과 같은 규칙(파일이 아니라 이름일 뿐) `PC-221` `PC-261` `PC-263`
//   {고객사}_{S}s_{O}o_{Book Size}b_{Page Size}p_{발급일 YYYYMMDD} — B · P 자리는 Start 가 아니라 볼륨
export function appTicketName(o: { co: string; section: number; owner: number; bookVolume: number; pageVolume: number; date: string }) {
  const safe = (x: string) => x.replace(/[\/:*?"<>|]/g, "_");
  return `${safe(o.co)}_${o.section}s_${o.owner}o_${o.bookVolume}b_${o.pageVolume}p_${o.date.replace(/\D/g, "")}`;
}
type State = { accounts: CasterAccount[]; appKeys: AppKey[] };

const KEY = "ncc-caster-v1";
const kstNow = () => new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 19).replace("T", " ");

let state: State = { accounts: [], appKeys: [] };
let hydrated = false;
const subs = new Set<() => void>();
let seq = 1;

function persist() { if (typeof window !== "undefined") { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* */ } } }
function commit(next: State) { state = next; persist(); subs.forEach((f) => f()); }
// 단일 사용처(service·perms) 로 저장된 기존 데이터를 다중 사용처(services·settings) 로 옮긴다.
// 옛 데이터의 "SDK" 선택값 → **선택 없음**(= SDK 연동) `PC-076`
const dropSdk = (v?: AccountService[]) => (v ?? []).filter((x) => x !== "SDK");
function migrate(s: State): State {
  // 대장 제외 시트(영신사 — 기록만 있고 App Key 미발급)의 시드 계정 · 키는 지운다 `PC-205`
  const gone = new Set(s.accounts.filter((a) => a.seeded && isCasterExcluded(a.company)).map((a) => a.id));
  s = { ...s, accounts: s.accounts.filter((a) => !gone.has(a.id)), appKeys: s.appKeys.filter((k) => !gone.has(k.accountId)) };
  const accounts = s.accounts.map((a) => {
    // 권한 키는 옛 6종 → Web Caster 20종으로 `PC-103`
    if (a.settings?.CASTERN?.perms) a = { ...a, settings: { ...a.settings, CASTERN: { ...a.settings.CASTERN, perms: migratePerms(a.settings.CASTERN.perms) } } };
    if (a.perms) a = { ...a, perms: migratePerms(a.perms) };
    if (a.services?.length && a.settings) return { ...a, services: dropSdk(a.services) };
    const services = dropSdk(a.services?.length ? a.services : a.service ? [a.service] : []);
    const settings: AccountSettings = { ...a.settings };
    if (services.includes("CASTERN") && !settings.CASTERN) settings.CASTERN = { perms: a.perms ?? [] };
    const { service: _drop, perms: _dropPerms, ...rest } = a;
    return { ...rest, services, settings };
  });
  // App Key: 사용처별(service) → 계정 공통(services) `PC-050`
  const appKeys = s.appKeys.map((k) => {
    // 사용기간을 계정 → App Key(티켓)로 이관 `PC-117` (옛 데이터: 계정에만 since 가 있던 경우)
    if (k.since === undefined) {
      const acc0 = s.accounts.find((a) => a.id === k.accountId);
      if (acc0?.since) k = { ...k, since: acc0.since };
    }
    if (k.seeded) return k;                                   // 대장 시드는 키 값을 다시 만들지 않는다 `PC-103`
    if (k.services?.length && isAppKey(k.key)) return { ...k, services: dropSdk(k.services) };
    if (k.services?.length) return { ...k, key: genAppKey(), services: dropSdk(k.services) };   // 키 형식만 갱신 `PC-066`
    const acc = accounts.find((a) => a.id === k.accountId);
    const services = dropSdk(acc?.services?.length ? acc.services : (k.service ? [k.service] : []));
    const vol = k.bookVol ?? Math.max(1, (k.bookEnd ?? 0) - (k.bookStart ?? 0) + 1);
    const { service: _drop, ...rest } = k;
    // 옛 형식(ncc_live_…)으로 발급된 키는 새 규칙(영문·숫자 29자)으로 다시 만든다 `PC-066`
    const key = isAppKey(k.key) ? k.key : genAppKey();
    return { ...rest, key, services, bookVol: vol };
  });
  // 티켓을 App Key → 계정으로 옮긴다 `PC-206` — 계정에 tickets 가 아직 없을 때 1회
  // App Key 권한 `PC-207` — 없으면 대장 계정은 대장 값, 그 밖은 모두 false
  const ledgerPerms = new Map((casterLedger.accounts as { id: string; company: string; perms: Record<string, boolean> }[])
    .map((r) => [r.id || `${r.company} (계정 미기재)`, r.perms]));
  const accs2 = accounts.map((a0) => {
    const a = a0.keyPerms ? a0 : { ...a0, keyPerms: normAppKeyPerms(a0.seeded ? ledgerPerms.get(a0.id) : undefined) };
    if (a.tickets) return a;
    const mine = appKeys.filter((k) => k.accountId === a.id).flatMap((k) => keyRanges(k));
    return { ...a, tickets: mine };
  });
  const keys2 = appKeys.map((k) => ({ ...k, ranges: [] as KeyRange[] }));
  return { ...s, accounts: accs2, appKeys: keys2 };
}

// ── 개발팀 대장 시드 `PC-103` ─────────────────────────────
//   web/data/caster-ledger.json (db/import/build_caster_ledger.py) 의 계정·권한·코드 범위를 **1회** 넣는다.
//   이미 같은 ID 가 있으면 건너뛴다. 지운 계정은 다시 들어오지 않는다(표식 SEED_KEY).
//   비밀번호는 대장에 있어도 **저장하지 않는다** — pwd "" · 화면에는 「대장 참조」.
const SEED_KEY = "ncc-caster-seeded-v1";
type LedgerAccount = {
  sheet: string; company: string; companyId: number; id: string; name: string; since: string; until: string;
  appKey: string; perms: Record<string, boolean>; ranges: KeyRange[]; note: string; addr: string; phone: string; homepage: string;
  coRefs?: number[];   // 함께 연결된 고객사 `PC-323`
  rev?: number;        // 이 결정 차수에 더하거나 고친 계정 `PC-379`
};
// 계정 중복 안내 — 이메일(ID)은 계정 하나 `PC-324`
//   · App Key 계정만 여러 고객사에 걸칠 수 있다(같은 계정을 함께 등록 — App Key 관리 [계정 추가])
//   · 서비스 계정은 이메일당 고객사 하나 — 다른 고객사에 같은 이메일로 만들 수 없다
export function dupAccountMsg(id: string, extra: { id: string; company?: string; scope?: AccountScope }[] = [], forScope: AccountScope = "service"): string {
  const x = [...state.accounts, ...extra].find((a) => a.id.toLowerCase() === id.trim().toLowerCase());
  if (!x) return "";
  const xs = x.scope ?? "key", co = x.company || "다른 고객사";
  if (xs === "service")
    return forScope === "service"
      ? `이미 ${co}에 등록된 서비스 계정입니다. 서비스 계정은 이메일당 고객사 하나만 등록할 수 있습니다.`
      : `이미 ${co}의 서비스 계정 이메일입니다. App Key 계정은 다른 이메일로 등록하세요.`;
  return forScope === "service"
    ? `이미 App Key 계정으로 등록된 이메일입니다(${co}). 서비스 계정은 다른 이메일로 등록하세요.`
    : `이미 등록된 App Key 계정입니다(${co}).`;   // App Key 관리 [계정 추가]는 함께 등록으로 처리한다
}
// N Key 대장으로 옮긴 계정 — 이미 시드된 브라우저에서도 지운다 `PC-323`
const MOVED_TO_NKEY = new Set(((casterLedger as { movedToNKey?: { id: string }[] }).movedToNKey ?? []).map((m) => m.id.toLowerCase()));
const sameRange = (a: KeyRange, b: KeyRange) => a.section === b.section && a.owner === b.owner && (a.bookStart ?? 0) === (b.bookStart ?? 0);
// 대장(261116 반영)을 이미 시드된 계정에 맞춘다 — 옮긴 계정 지우기 · 함께 연결된 고객사 · 티켓 고객사 · 빠진 티켓 `PC-323`
function syncLedger(s: State): State {
  const rows = casterLedger.accounts as LedgerAccount[];
  const gone = new Set(s.accounts.filter((a) => a.seeded && MOVED_TO_NKEY.has(a.id.toLowerCase())).map((a) => a.id));
  const accounts = s.accounts.filter((a) => !gone.has(a.id)).map((a) => {
    const r = a.seeded ? rows.find((x) => (x.id || "").toLowerCase() === a.id.toLowerCase()) : undefined;
    if (!r) return a;
    const tickets = [...(a.tickets ?? [])];
    for (const lr of r.ranges) {
      const i = tickets.findIndex((t) => sameRange(t, lr));
      if (i < 0) tickets.push({ ...lr, since: lr.since ?? r.since ?? "", until: lr.until ?? r.until ?? "무제한" });
      else if (lr.coRef && tickets[i].coRef == null) tickets[i] = { ...tickets[i], coRef: lr.coRef };
    }
    const coRefs = [...new Set([...(a.coRefs ?? []), ...(r.coRefs ?? [])])];
    return { ...a, tickets, ...(coRefs.length ? { coRefs } : {}) };
  });
  return { accounts, appKeys: s.appKeys.filter((k) => !gone.has(k.accountId)) };
}
// 앱키 중복 확인 · 공용코드 하위 고객사 결정(2026-12-04) 1회 반영 `PC-379` `PC-380`
//   · 대장에 새로 더한 계정(ACE Solution 의 support@acebiotek.com · 하위 고객사 Mark Singleton 의 msingleton@notebot.ai)을 넣는다
//   · N Key 로 정리한 티켓(extraNKey)은 App Key 계정 티켓에서 뺀다 · 메일 이력 메모는 비어 있을 때만 적는다
//   · 공용코드(네오노트) 티켓의 고객사를 대장대로 하위 고객사로 바꾼다
const SYNC_REV = (casterLedger as { syncRev?: number }).syncRev ?? 0;
const EXTRA_NKEY = ((casterLedger as { extraNKey?: { id: string; ranges: KeyRange[] }[] }).extraNKey ?? []);
function syncLedgerRev(s: State): State {
  const rows = (casterLedger.accounts as LedgerAccount[]).filter((r) => r.rev === SYNC_REV);
  const have = new Set(s.accounts.map((a) => a.id.toLowerCase()));
  const added = seedFromLedger({ accounts: [], appKeys: [] }, rows.filter((r) => !have.has((r.id || "").toLowerCase())));
  const accounts = s.accounts.map((a) => {
    const lid = a.id.toLowerCase();
    let tickets = a.tickets ?? [];
    const nk = EXTRA_NKEY.filter((m) => m.id.toLowerCase() === lid).flatMap((m) => m.ranges);
    if (nk.length) tickets = tickets.filter((t) => !nk.some((r) => t.section === r.section && t.owner === r.owner));
    const r = a.seeded ? rows.find((x) => (x.id || "").toLowerCase() === lid) : undefined;
    if (r) tickets = tickets.map((t) => {
      const lr = r.ranges.find((x) => sameRange(t, x));
      if (!lr) return t;
      const x = lr.note && !t.note ? { ...t, note: lr.note } : t;
      return lr.coRef && lr.coRef !== t.coRef ? { ...x, coRef: lr.coRef } : x;
    });
    if (r) return { ...a, tickets, coRefs: r.coRefs ?? [] };
    return tickets === a.tickets ? a : { ...a, tickets };
  });
  for (const k of added.appKeys) k.id = seq++;
  return { accounts: [...accounts, ...added.accounts], appKeys: [...s.appKeys, ...added.appKeys] };
}
function seedFromLedger(s: State, only?: LedgerAccount[]): State {
  const rows = only ?? (casterLedger.accounts as LedgerAccount[]);
  const have = new Set(s.accounts.map((a) => a.id.toLowerCase()));
  const accounts = [...s.accounts];
  const appKeys = [...s.appKeys];
  for (const r of rows) {
    if (isCasterExcluded(r.company)) continue;               // 대장 제외 시트 `PC-205`
    const id = r.id || `${r.company} (계정 미기재)`;          // 대장에 계정이 비어 있는 시트
    if (have.has(id.toLowerCase())) continue;
    have.add(id.toLowerCase());
    const permKeys = Object.keys(r.perms);
    const on = migratePerms(permKeys.filter((k) => r.perms[k]));   // 대장 키 → 6종 `PC-105`
    // Web Caster 권한이 적혀 있으면 CasterN 계정, 아니면 App Key 만 받는 SDK 연동(선택 없음)
    const services: AccountService[] = permKeys.length ? ["CASTERN"] : [];
    accounts.push({
      id, services, settings: permKeys.length ? { CASTERN: { perms: on } } : {},
      pwd: "", name: r.name || "", companyId: r.companyId, company: r.company,
      addr: r.addr || "", homepage: r.homepage || "", phone: r.phone || "",
      seeded: true, note: r.note || "",   // 사용기간은 App Key(티켓)로 옮겼다 `PC-117`
      ...(r.coRefs?.length ? { coRefs: r.coRefs } : {}),   // 함께 연결된 고객사 `PC-323`
      createdAt: r.since ? `${r.since} 00:00:00` : "대장",
      keyPerms: normAppKeyPerms(r.perms),   // App Key 권한 = 대장 값 `PC-207`
      tickets: r.ranges.map((x) => ({ ...x, since: x.since ?? r.since ?? "", until: x.until ?? r.until ?? "무제한" })),   // 티켓 = 계정 소속 `PC-206`
    });
    if (r.ranges.length || r.appKey) {
      const f = r.ranges[0];
      appKeys.push({
        id: seq++, key: r.appKey || "", accountId: id, services, company: r.company,
        ranges: [], seeded: true,   // 티켓은 계정에 `PC-206`
        pt: f?.pt ?? "PDS3", section: f?.section ?? 0, owner: f?.owner ?? 0,
        bookStart: f?.bookStart ?? 0, bookEnd: f?.bookEnd ?? 0, bookVol: rangeBooks(f ?? { pt: "", section: 0, owner: 0, bookStart: null, bookEnd: null, pageStart: null, pageEnd: null }) ?? 0,
        pageStart: f?.pageStart ?? 0, pageEnd: f?.pageEnd ?? 0,
        since: r.since || "", until: r.until || "무제한", createdAt: r.since ? `${r.since} 00:00:00` : "대장",   // 사용기간=티켓 기간 `PC-117`
      });
    }
  }
  return { accounts, appKeys };
}

function hydrate() {
  if (hydrated || typeof window === "undefined") return;
  hydrated = true;
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      state = migrate(JSON.parse(raw));
      seq = Math.max(0, ...state.appKeys.map((k) => k.id)) + 1;
    }
    if (!localStorage.getItem(SEED_KEY)) {                 // 대장 시드 1회 `PC-103`
      state = seedFromLedger(state);
      seq = Math.max(0, ...state.appKeys.map((k) => k.id)) + 1;
      localStorage.setItem(SEED_KEY, "1");
    }
    // 261116 계정 정보 반영 1회 `PC-323` — 매번 하면 고친 티켓(Book 시작 변경 등)을 대장 값으로 다시 더하게 된다
    if (!localStorage.getItem("ncc-caster-sync-322")) { state = syncLedger(state); localStorage.setItem("ncc-caster-sync-322", "1"); }
    if (SYNC_REV && !localStorage.getItem(`ncc-caster-sync-${SYNC_REV}`)) {   // 대장 결정 차수 1회 `PC-379` `PC-380`
      state = syncLedgerRev(state);
      seq = Math.max(0, ...state.appKeys.map((k) => k.id)) + 1;
      localStorage.setItem(`ncc-caster-sync-${SYNC_REV}`, "1");
    }
    persist();
    subs.forEach((f) => f());
  } catch { /* */ }
}

export const caster = {
  subscribe(cb: () => void) { subs.add(cb); hydrate(); return () => { subs.delete(cb); }; },
  snapshot() { return state; },
  serverSnapshot() { return EMPTY; },

  // 이미 있는 계정을 다른 고객사에도 함께 등록 — 한 계정이 여러 고객사에 걸친다 `PC-323`
  linkCompany(id: string, coId: number) {
    commit({ ...state, accounts: state.accounts.map((a) => (a.id.toLowerCase() === id.toLowerCase()
      ? { ...a, coRefs: [...new Set([...(a.coRefs ?? []), coId])] } : a)) });
  },
  addAccount(a: Omit<CasterAccount, "createdAt">): { ok: boolean; msg: string } {
    const m = dupAccountMsg(a.id, [], a.scope ?? "key");
    if (m) return { ok: false, msg: m };
    // 인증 서비스는 **0개도 정상** — 아무것도 고르지 않으면 SDK 연동(코드만 할당) `PC-076`
    // App Key 권한 기본값 = 모두 false `PC-207`
    commit({ ...state, accounts: [{ ...a, keyPerms: normAppKeyPerms(a.keyPerms), createdAt: kstNow() }, ...state.accounts] });
    return { ok: true, msg: "계정 등록됨" };
  },
  // 계정 수정 — ID(email)·고객사는 바꾸지 않는다(키 연동 기준값).
  // 사용처를 빼도 해당 App Key 는 지우지 않는다. 계정에 없는 사용처의 키는 연동이 끊긴 상태로 남고
  // canLogin 이 막는다. (키 삭제는 상세 화면에서 담당자가 직접 판단)
  updateAccount(id: string, patch: Partial<Omit<CasterAccount, "id" | "companyId" | "company" | "createdAt">>) {
    const accounts = state.accounts.map((a) => (a.id === id ? { ...a, ...patch } : a));
    commit({ ...state, accounts });
    return { ok: true, msg: "계정 정보가 저장되었습니다." };
  },
  accountById(id: string) { return state.accounts.find((a) => a.id === id); },
  removeAccount(id: string) {
    commit({ ...state, accounts: state.accounts.filter((a) => a.id !== id), appKeys: state.appKeys.filter((k) => k.accountId !== id) });
  },
  // 한 계정에 App Key 는 1개다 `PC-050` — 이미 있으면 발급하지 않는다(삭제 후 재발급).
  addAppKey(k: Omit<AppKey, "id" | "createdAt">) {
    if (state.appKeys.some((x) => x.accountId === k.accountId)) return undefined;
    const rec: AppKey = { ...k, id: seq++, createdAt: kstNow() };
    commit({ ...state, appKeys: [rec, ...state.appKeys] });
    return rec;
  },
  removeAppKey(id: number) { commit({ ...state, appKeys: state.appKeys.filter((k) => k.id !== id) }); },
  /** App Key 권한 저장 — 20항목 true / false `PC-207`. 저장하면 확정(다시 바꿀 수 없음) `PC-275` */
  setKeyPerms(accountId: string, perms: Record<string, boolean>) {
    commit({ ...state, accounts: state.accounts.map((a) => (a.id === accountId && !a.seeded && !a.keyPermsFixed ? { ...a, keyPerms: normAppKeyPerms(perms), keyPermsFixed: true } : a)) });
  },
  // 티켓 — **계정 소속** `PC-206`. 계정당 여러 개, 삭제 없이 정보만 고친다 `PC-192`
  addAccountTicket(accountId: string, r: KeyRange) {
    const accounts = state.accounts.map((a) => (a.id === accountId ? { ...a, tickets: [...accountTickets(a), r] } : a));
    commit({ ...state, accounts });
  },
  updateAccountTicket(accountId: string, idx: number, patch: Partial<KeyRange>) {
    const accounts = state.accounts.map((a) => (a.id === accountId
      ? { ...a, tickets: accountTickets(a).map((r, i) => (i === idx ? { ...r, ...patch } : r)) } : a));
    commit({ ...state, accounts });
  },
  /** 티켓 정산 등록 — 티켓마다 `PC-177` */
  setTicketBilling(accountId: string, idx: number, patch: Pick<KeyRange, "billing" | "amount" | "currency" | "fxRate" | "trialUntil" | "billNote" | "billedBy">) {
    const accounts = state.accounts.map((a) => (a.id === accountId
      ? { ...a, tickets: accountTickets(a).map((r, i) => (i === idx ? { ...r, ...patch, billedAt: kstNow() } : r)) } : a));
    commit({ ...state, accounts });
  },

  // 고객사별 계정 목록 — 한 고객사에 여러 계정을 둘 수 있다(제한 없음).
  accountsOfCompany(companyId: number) { return state.accounts.filter((a) => a.companyId === companyId); },
  // 서비스별 계정 목록 — 각 서비스는 자기 계정만 로그인 대상으로 본다.
  // 한 계정이 여러 서비스에 연동돼 있으면 각 서비스 목록에 모두 잡힌다.
  accountsOfService(service: AccountService) { return state.accounts.filter((a) => a.services?.includes(service)); },
  // 서비스 로그인 허용 판정 — 계정 사용처에 그 서비스가 있고, 그 서비스용 App Key가 있어야 한다.
  //   App Key 는 계정당 1개이고 사용처 전체에 공통이다 `PC-050`.
  canLogin(service: AccountService, accountId: string) {
    const acc = state.accounts.find((a) => a.id.toLowerCase() === accountId.toLowerCase());
    if (!acc || !acc.services?.includes(service)) return false;
    if (acc.active === false) return false;          // 비활성 계정은 로그인 불가 `PC-135`
    return state.appKeys.some((k) => k.accountId === acc.id);
  },
};
const EMPTY: State = { accounts: [], appKeys: [] };

export function useCaster(): State {
  return useSyncExternalStore(caster.subscribe, caster.snapshot, caster.serverSnapshot);
}
