"use client";

// PUI 코드(페이퍼) — 종이 위 컨트롤러(Paper UI) 프로젝트 할당 코드
// 할당된 코드는 **원장에서 불러오고**(여기서 발급·추가하지 않는다 `SOB-02`),
// 화면은 **올리고 고치는 형태로만** 둔다 `PC-377`
//   탭 4개: 개요 · 프로젝트 / 할당 코드 · 원본 시트 · 컨트롤러 이미지
//   기능 매핑 · 좌표 상세 탭은 없앴다 — 원본 시트에서 보고 고친다 `PC-377` (`PC-326` ③ 폐기)
//   프로젝트 / 할당 코드 = 열 모양 그대로 입력칸 · 원본 시트 = 엑셀 업로드 · 붙여넣기 · 셀 수정
//   PUI 프로젝트는 **추가**할 수 있다 — 할당 코드는 원장에서 고르거나 직접 적는다(발급은 `SOB-02`) `PC-378`
//   고친 값은 **브라우저에 저장**된다(팀 공용 저장은 pui-data.json 정본으로 다음 단계)

import { useEffect, useMemo, useState } from "react";
import type { WorkBook } from "xlsx";
import { S } from "./ui";
import { WsTabs, InfoTip } from "./KeyWorkspaceUI";   // 다른 화면과 같은 탭·ⓘ 조각 `PC-154` `PC-184`
import data from "@/data/pui-data.json";
import ledger from "@/data/ownership-data.json";   // 원장(이미 할당된 코드) — 새 PUI 프로젝트가 고른다 `PC-378`

type Proj = { project: string; page: string; book: string; product: string; customer: string; memo: string; dept: string; note: string };
type Func = { cat: string; sub: string; name: string; summary: string; desc: string; book: number | null; page: number | null; params: string };
type Alloc = { sheet: string; pds: string; section: number; owner: number; label: string; projects: Proj[]; funcs: Func[]; raw: string[][] };
const D = data as unknown as { allocations: Alloc[]; summary: { sheets: number; projects: number; funcs: number } };

type Img = { id: number; name: string; url: string };
type Added = { sheet: string; pds: string; section: number; owner: number; label: string };
const ADDED = "ncc-pui-added";                       // 화면에서 추가한 PUI 프로젝트 `PC-378`

// 원장에서 고를 코드 — 고객사(계정)-Owner 로 묶인 S/O
type LedCode = { section: number; owner: number; account: string };
const LEDGER: LedCode[] = Object.values(
  (ledger as { sections: { section: number; records: { account: string; owner: number }[] }[] })
    .sections.flatMap((s) => s.records.map((r) => ({ section: s.section, owner: r.owner, account: r.account })))
    // 같은 S/O 가 Book 범위별로 여러 줄일 수 있다 — 코드 하나로 묶는다
    .reduce((m, c) => { const k = `${c.section}-${c.owner}`; if (!m[k]) m[k] = c; return m; }, {} as Record<string, LedCode>))
  .sort((a, b) => a.section - b.section || a.owner - b.owner);
const imgKey = (sheet: string) => `ncc-pui-img-${sheet}`;
const nameKey = (sheet: string) => `ncc-pui-name-${sheet}`;
const projKey = (sheet: string) => `ncc-pui-proj-${sheet}`;
const rawKey = (sheet: string) => `ncc-pui-raw-${sheet}`;
const RAWLEN = "ncc-pui-rawlen";                     // 할당별 원본 시트 행 수(왼쪽 목록 표시용)

const MAX_ROW = 2000, MAX_COL = 60;                  // 원본 시트 읽기 한도 — db 빌드와 같다 `PC-328`
const EMPTY_PROJ: Proj = { project: "", book: "", page: "", product: "", customer: "", memo: "", dept: "", note: "" };
const PCOLS: [keyof Proj, string, number][] = [      // 열 모양은 그대로 둔다 `PC-377`
  ["project", "프로젝트", 180], ["book", "Book", 80], ["page", "Page", 80], ["product", "제품", 140],
  ["customer", "고객사", 120], ["memo", "메모/포함기능", 200], ["dept", "부서/발급인", 110], ["note", "비고", 140],
];
const TABS = ["개요", "프로젝트 / 할당 코드", "원본 시트", "컨트롤러 이미지"] as const;
type Tab = typeof TABS[number];

const PDS = ["PDS3", "PDS2"];                        // PUI 는 PDS3(N) 가 기본
const jread = <T,>(k: string): T | null => { try { const r = localStorage.getItem(k); return r ? (JSON.parse(r) as T) : null; } catch { return null; } };

/** 시트 표를 다듬는다 — 글자로 바꾸고, 한도까지 자르고, 끝의 빈 행을 떼낸다 */
function tidy(rows: unknown[][]): string[][] {
  const out = rows.slice(0, MAX_ROW).map((r) => (r ?? []).slice(0, MAX_COL).map((c) => (c == null ? "" : String(c))));
  while (out.length && out[out.length - 1].every((c) => !c.trim())) out.pop();
  const w = Math.max(1, ...out.map((r) => r.length));
  return out.map((r) => [...r, ...Array(w - r.length).fill("")]);
}

export default function PuiView() {
  const [sel, setSel] = useState(D.allocations[0]?.sheet ?? "");
  const [tab, setTab] = useState<Tab>("개요");
  const [imgs, setImgs] = useState<Img[]>([]);
  const [names, setNames] = useState<Record<string, string>>({});
  const [editName, setEditName] = useState<string | null>(null);   // 이름 편집 중인 값
  const [projs, setProjs] = useState<Record<string, Proj[]>>({});  // 고쳐 저장한 프로젝트 표(할당별)
  const [rawLens, setRawLens] = useState<Record<string, number>>({});
  const [proj, setProj] = useState<Proj[]>([]);                    // 지금 보고 있는 프로젝트 표(편집 중)
  const [raw, setRaw] = useState<string[][]>([]);                  // 지금 보고 있는 원본 시트(편집 중)
  const [rawSaved, setRawSaved] = useState("[]");                  // 저장된 원본 시트(고친 내용 비교용)
  const [rawStored, setRawStored] = useState(false);               // 이 할당의 원본 시트를 올리거나 고쳐 저장했는가
  const [cell, setCell] = useState<{ r: number; c: number } | null>(null);
  const [draft, setDraft] = useState("");
  const [paste, setPaste] = useState<string | null>(null);         // 붙여넣기 창 내용
  const [pick, setPick] = useState<{ wb: WorkBook; file: string } | null>(null);   // 시트 고르기 창
  const [added, setAdded] = useState<Added[]>([]);                 // 화면에서 추가한 PUI 프로젝트 `PC-378`
  const [adding, setAdding] = useState(false);                     // PUI 프로젝트 추가 창
  const [aName, setAName] = useState("");
  const [aMode, setAMode] = useState<"ledger" | "manual">("ledger");
  const [aQuery, setAQuery] = useState("");
  const [aPick, setAPick] = useState<LedCode | null>(null);
  const [aPds, setAPds] = useState(PDS[0]);
  const [aSec, setASec] = useState("");
  const [aOwn, setAOwn] = useState("");
  const [zoom, setZoom] = useState<Img | null>(null);
  const [toast, setToast] = useState<{ m: string; bad: boolean } | null>(null);

  // 왼쪽 목록 = 불러온 할당(원장 데이터) + 화면에서 추가한 PUI 프로젝트 `PC-378`
  const allocs = useMemo<Alloc[]>(
    () => [...D.allocations, ...added.map((x) => ({ ...x, projects: [], funcs: [], raw: [] }))], [added]);
  const a = allocs.find((x) => x.sheet === sel);
  const isAdded = added.some((x) => x.sheet === sel);
  const baseProj = useMemo(() => a?.projects ?? [], [a]);
  const baseRaw = useMemo(() => a?.raw ?? [], [a]);
  const overview = raw[0]?.[0] ?? "";                              // 코드 정보 메모(시트 머리말 설명)

  const flash = (m: string, bad = false) => { setToast({ m, bad }); setTimeout(() => setToast(null), 4000); };

  // 이름: 입력값 → 없으면 label → 없으면 "" (S/O 를 내세운다)
  const nameOf = (x: Alloc) => (names[x.sheet] ?? x.label ?? "").trim();
  const projOf = (x: Alloc) => projs[x.sheet] ?? x.projects;
  const rawLenOf = (x: Alloc) => rawLens[x.sheet] ?? x.raw.length;

  useEffect(() => {
    setNames(jread<Record<string, string>>("ncc-pui-names") ?? {});
    setRawLens(jread<Record<string, number>>(RAWLEN) ?? {});
    const ps: Record<string, Proj[]> = {};
    const ad = jread<Added[]>(ADDED) ?? [];
    setAdded(ad);
    [...D.allocations, ...ad].forEach((x) => { const v = jread<Proj[]>(projKey(x.sheet)); if (v) ps[x.sheet] = v; });
    setProjs(ps);
  }, []);

  useEffect(() => {
    if (!a) return;
    setTab("개요"); setEditName(null); setCell(null); setPaste(null);
    setProj(jread<Proj[]>(projKey(sel)) ?? a.projects);
    const st = jread<string[][]>(rawKey(sel));
    setRaw(st ?? a.raw); setRawStored(!!st); setRawSaved(JSON.stringify(st ?? a.raw));
    setImgs(jread<Img[]>(imgKey(sel)) ?? []);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sel]);

  const projDirty = JSON.stringify(proj) !== JSON.stringify(projs[sel] ?? baseProj);
  const rawDirty = JSON.stringify(raw) !== rawSaved;
  const projEdited = !!projs[sel];
  const rawEdited = rawStored;

  // ── 저장 ────────────────────────────────────────────────────────────────
  const saveImgs = (next: Img[]) => {
    setImgs(next);
    try { localStorage.setItem(imgKey(sel), JSON.stringify(next)); } catch { flash("저장 용량 초과 — 이미지 수를 줄여주세요.", true); }
  };
  const saveName = () => {
    if (editName == null || !a) return;
    const next = { ...names, [a.sheet]: editName.trim() };
    if (!editName.trim()) delete next[a.sheet];
    setNames(next); setEditName(null);
    try { localStorage.setItem(nameKey(a.sheet), editName.trim()); localStorage.setItem("ncc-pui-names", JSON.stringify(next)); } catch { /* */ }
  };
  /** PUI 프로젝트 추가 — 할당 코드는 원장에서 고르거나 직접 적는다(발급은 `SOB-02`) `PC-378` */
  const openAdd = () => { setAdding(true); setAName(""); setAMode("ledger"); setAQuery(""); setAPick(null); setAPds(PDS[0]); setASec(""); setAOwn(""); };
  const addSO = aMode === "ledger"
    ? (aPick ? { pds: aPds, section: aPick.section, owner: aPick.owner } : null)
    : (/^\d+$/.test(aSec.trim()) && /^\d+$/.test(aOwn.trim()) ? { pds: aPds, section: Number(aSec), owner: Number(aOwn) } : null);

  const addProject = () => {
    if (!addSO) { flash(aMode === "ledger" ? "원장에서 코드를 골라주세요." : "Section · Owner 를 숫자로 넣어주세요.", true); return; }
    const { pds, section, owner } = addSO;
    const name = aName.trim();
    const same = allocs.filter((x) => x.pds === pds && x.section === section && x.owner === owner);
    if (same.length && !name) {
      flash(`같은 S${section}/O${owner} 가 이미 있습니다 — 구분할 이름을 넣어주세요.`, true); return;
    }
    if (same.some((x) => (names[x.sheet] ?? x.label ?? "").trim() === name)) {
      flash(`이미 있는 PUI 프로젝트입니다 — S${section}/O${owner}${name ? ` 「${name}」` : ""}.`, true); return;
    }
    const base = `${pds}_S${section}_O${owner}`;
    let sheet = same.length ? `${base}_${name}` : base;
    while (allocs.some((x) => x.sheet === sheet)) sheet += "_1";
    const next = [...added, { sheet, pds, section, owner, label: name }];
    setAdded(next); setAdding(false); setSel(sheet);
    try { localStorage.setItem(ADDED, JSON.stringify(next)); } catch { flash("저장 용량 초과 — 내용을 줄여주세요.", true); }
    flash(`PUI 프로젝트를 추가했습니다 — ${name || `S${section}/O${owner}`}.`);
  };

  /** 추가한 PUI 프로젝트만 지운다 — 불러온 할당은 지우지 않는다 `PC-378` */
  const delProject = () => {
    if (!a || !isAdded) return;
    if (!confirm(`추가한 PUI 프로젝트를 지웁니다 — ${nameOf(a) || `S${a.section}/O${a.owner}`}. 올린 원본 시트 · 프로젝트 표 · 컨트롤러 이미지도 함께 사라집니다. 계속할까요?`)) return;
    const next = added.filter((x) => x.sheet !== sel);
    const nm = { ...names }; delete nm[sel];
    const ps = { ...projs }; delete ps[sel];
    const lens = { ...rawLens }; delete lens[sel];
    [projKey(sel), rawKey(sel), imgKey(sel), nameKey(sel)].forEach((k) => localStorage.removeItem(k));
    try {
      localStorage.setItem(ADDED, JSON.stringify(next));
      localStorage.setItem("ncc-pui-names", JSON.stringify(nm));
      localStorage.setItem(RAWLEN, JSON.stringify(lens));
    } catch { /* */ }
    setAdded(next); setNames(nm); setProjs(ps); setRawLens(lens);
    setSel(D.allocations[0]?.sheet ?? ""); flash("추가한 PUI 프로젝트를 지웠습니다.");
  };

  const saveProj = () => {
    try {
      localStorage.setItem(projKey(sel), JSON.stringify(proj));
      setProjs({ ...projs, [sel]: proj }); flash("프로젝트 / 할당 코드를 저장했습니다.");
    } catch { flash("저장 용량 초과 — 내용을 줄여주세요.", true); }
  };
  const resetProj = () => {
    if (!confirm("불러온 값으로 되돌립니다 — 이 할당에서 고친 프로젝트 / 할당 코드는 사라집니다. 계속할까요?")) return;
    const next = { ...projs }; delete next[sel];
    localStorage.removeItem(projKey(sel)); setProjs(next); setProj(baseProj); flash("불러온 값으로 되돌렸습니다.");
  };
  const saveRaw = (rows = raw, msg = "원본 시트를 저장했습니다.") => {
    try {
      localStorage.setItem(rawKey(sel), JSON.stringify(rows));
      const lens = { ...rawLens, [sel]: rows.length };
      localStorage.setItem(RAWLEN, JSON.stringify(lens)); setRawLens(lens);
      setRawSaved(JSON.stringify(rows)); setRawStored(true); flash(msg);
    } catch { flash("저장 용량 초과 — 행 수를 줄이거나 나눠 올려주세요.", true); }
  };
  const resetRaw = () => {
    if (!confirm("불러온 원본으로 되돌립니다 — 이 할당에서 올리거나 고친 원본 시트는 사라집니다. 계속할까요?")) return;
    const lens = { ...rawLens }; delete lens[sel];
    localStorage.removeItem(rawKey(sel)); localStorage.setItem(RAWLEN, JSON.stringify(lens));
    setRawLens(lens); setRaw(baseRaw); setRawSaved(JSON.stringify(baseRaw)); setRawStored(false);
    setCell(null); flash("불러온 원본으로 되돌렸습니다.");
  };

  // ── 원본 시트 업로드 (엑셀 · CSV) ──────────────────────────────────────
  const onSheet = async (f: File | null | undefined) => {
    if (!f) return;
    if (!/\.(xlsx|xlsm|xls|csv)$/i.test(f.name)) { flash("엑셀 · CSV 파일만 올릴 수 있습니다. (.xlsx · .xls · .csv)", true); return; }
    try {
      const XLSX = await import("xlsx");
      const wb = XLSX.read(new Uint8Array(await f.arrayBuffer()), { type: "array" });
      if (!wb.SheetNames.length) { flash("빈 파일입니다 — 내용이 있는 파일을 올려주세요.", true); return; }
      // 시트가 여러 개면 어느 시트를 읽을지 고른다(이 할당과 이름이 같은 시트를 먼저 보여준다)
      if (wb.SheetNames.length > 1) { setPick({ wb, file: f.name }); return; }
      await takeSheet(wb, wb.SheetNames[0]);
    } catch { flash("파일을 읽지 못했습니다 — 엑셀에서 다시 저장하거나 붙여넣기로 올려주세요.", true); }
  };

  /** 고른 시트를 원본 시트로 들인다 — 병합 셀은 범위의 모든 셀에 좌상단 값을 채운다 `PC-328` */
  const takeSheet = async (wb: WorkBook, name: string) => {
    const XLSX = await import("xlsx");
    const ws = wb.Sheets[name];
    const rows = tidy(XLSX.utils.sheet_to_json<unknown[]>(ws, { header: 1, raw: false, defval: "" }));
    (ws["!merges"] ?? []).forEach((m) => {
      const v = rows[m.s.r]?.[m.s.c] ?? "";
      for (let r = m.s.r; r <= Math.min(m.e.r, rows.length - 1); r++)
        for (let c = m.s.c; c <= Math.min(m.e.c, (rows[r]?.length ?? 0) - 1); c++) rows[r][c] = v;
    });
    if (!rows.length) { flash("빈 시트입니다 — 내용이 있는 시트를 골라주세요.", true); return; }
    setRaw(rows); setCell(null); setPick(null); setTab("원본 시트");
    saveRaw(rows, `시트 「${name}」 ${rows.length}행을 원본 시트로 올렸습니다.`);
  };

  const onPaste = () => {
    const rows = tidy((paste ?? "").replace(/\r/g, "").split("\n").map((l) => l.split("\t")));
    if (!rows.length) { flash("붙여넣을 내용이 없습니다.", true); return; }
    setRaw(rows); setCell(null); setPaste(null); saveRaw(rows, `붙여넣은 ${rows.length}행을 원본 시트로 저장했습니다.`);
  };

  // ── 셀 편집 ────────────────────────────────────────────────────────────
  const openCell = (r: number, c: number) => { setCell({ r, c }); setDraft(raw[r]?.[c] ?? ""); };
  const commitCell = (move = false) => {
    if (!cell) return;
    const next = raw.map((row) => [...row]);
    next[cell.r][cell.c] = draft;
    setRaw(next);
    if (move && cell.r + 1 < next.length) { setCell({ r: cell.r + 1, c: cell.c }); setDraft(next[cell.r + 1][cell.c] ?? ""); } else setCell(null);
  };
  const addRow = () => setRaw([...raw, Array(raw[0]?.length ?? 1).fill("")]);
  const addCol = () => setRaw(raw.length ? raw.map((r) => [...r, ""]) : [[""]]);
  const delRow = (i: number) => setRaw(raw.filter((_, k) => k !== i));

  const onUpload = (files: FileList | null) => {
    if (!files) return;
    const arr = Array.from(files).slice(0, 8);
    const done: Img[] = []; let left = arr.length;
    arr.forEach((f, i) => {
      const rd = new FileReader();
      rd.onload = () => { done.push({ id: Date.now() + i, name: f.name, url: String(rd.result) }); if (--left === 0) saveImgs([...imgs, ...done]); };
      rd.readAsDataURL(f);
    });
  };
  const delImg = (id: number) => saveImgs(imgs.filter((x) => x.id !== id));

  const totalProj = allocs.reduce((n, x) => n + projOf(x).length, 0);
  const badge: Partial<Record<Tab, string>> = {
    "프로젝트 / 할당 코드": String(proj.length), "원본 시트": `${raw.length}행`, "컨트롤러 이미지": String(imgs.length),
  };

  return (
    <div style={{ padding: "18px 20px" }}>
      <div style={{ display: "flex", gap: 16, alignItems: "center", flexWrap: "wrap", marginBottom: 12, fontSize: 12.5, color: "#6b7280" }}>
        <b style={{ fontSize: 14, color: "#111827" }}>PUI 코드 관리</b>
        <span>종이 위 컨트롤러(Paper UI) 프로젝트 할당 코드</span>
        <span>할당 <b style={{ color: "#111827" }}>{allocs.length}</b></span>
        <span>프로젝트 <b style={{ color: "#111827" }}>{totalProj}</b></span>
        <InfoTip title="PUI 코드 관리" width={330}>
          할당된 코드는 <b>원장에서 불러옵니다</b> — 이 화면에서는 코드를 발급하지 않습니다(발급은 SOBP 맵 ▸ 직접 코드 할당).
          프로젝트 / 할당 코드와 원본 시트는 여기서 올리고 고칩니다.
        </InfoTip>
      </div>

      {toast && (
        <div style={{ ...S.toast, ...(toast.bad ? { background: "#fef2f2", border: "1px solid #fecaca", color: "#991b1b" } : {}) }}>{toast.m}</div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 12, alignItems: "start" }}>
        {/* 코드 프로젝트 목록 (왼쪽) — 불러온 할당 */}
        <div style={{ ...S.card, padding: 8 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 4, padding: "2px 4px 6px" }}>
            <span style={{ fontSize: 11, color: "#9ca3af", fontWeight: 700 }}>PUI 할당 (코드 프로젝트)</span>
            <InfoTip title="PUI 프로젝트 추가" width={320}>
              새 PUI 프로젝트를 만들어 원본 시트를 올릴 수 있습니다. 할당 코드는 <b>원장에서 고르거나</b> 직접 적습니다 —
              이 화면에서 코드를 발급하지는 않습니다(발급은 SOBP 맵 ▸ 직접 코드 할당).
            </InfoTip>
            <span style={{ flex: 1 }} />
            <button onClick={openAdd} style={{ ...S.smallBtn, padding: "4px 9px", fontSize: 11.5 }}>＋ PUI 프로젝트</button>
          </div>
          {allocs.map((x) => {
            const on = x.sheet === sel; const nm = nameOf(x);
            return (
              <button key={x.sheet} onClick={() => setSel(x.sheet)} style={{ display: "block", width: "100%", textAlign: "left", border: `1px solid ${on ? "#93c5fd" : "#eef0f4"}`, borderLeft: `3px solid ${on ? "#2563eb" : "transparent"}`, background: on ? "#f5f9ff" : "#fff", borderRadius: 9, padding: "8px 10px", margin: "2px 0", cursor: "pointer" }}>
                {/* 이름이 있으면 이름을 앞세우고, 없으면 S/O 를 앞세운다 `PC-326` */}
                {nm ? (
                  <>
                    <div style={{ fontWeight: 700, fontSize: 13, color: on ? "#1d4ed8" : "#111827" }}>{nm}</div>
                    <div style={{ display: "flex", alignItems: "center", gap: 6, marginTop: 2 }}>
                      <span style={{ fontFamily: "ui-monospace,monospace", fontSize: 11, color: "#6b7280" }}>S{x.section}/O{x.owner}</span>
                      <span style={{ ...S.tag, fontSize: 9 }}>{x.pds}</span>
                    </div>
                  </>
                ) : (
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <b style={{ fontFamily: "ui-monospace,monospace", fontSize: 12.5, color: on ? "#1d4ed8" : "#111827" }}>S{x.section}/O{x.owner}</b>
                    <span style={{ ...S.tag, fontSize: 9 }}>{x.pds}</span>
                  </div>
                )}
                <div style={{ fontSize: 10.5, color: "#9ca3af", marginTop: 2 }}>프로젝트 {projOf(x).length} · 원본 {rawLenOf(x)}행</div>
              </button>
            );
          })}
        </div>

        {/* 상세 (오른쪽) — 탭 */}
        <div style={{ minWidth: 0 }}>
          {!a ? <div style={{ ...S.card, padding: 20, color: "#9ca3af" }}>왼쪽에서 코드 프로젝트를 선택하세요.</div> : (
            <>
              {/* 제목 줄 — 이름(없으면 S/O) */}
              <div style={{ ...S.card, padding: "12px 14px", marginBottom: 10, display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                <div style={{ fontSize: 15, fontWeight: 700 }}>
                  {nameOf(a) || <span>S{a.section} / O{a.owner}</span>}
                  {nameOf(a) && <span style={{ fontWeight: 400, color: "#9ca3af", fontSize: 12.5, marginLeft: 8 }}>S{a.section}/O{a.owner}</span>}
                </div>
                <span style={{ ...S.tag }}>{a.pds}</span>
                {(projEdited || rawEdited) && <span style={{ ...S.tag, background: "#eef6ff", color: "#2563eb", fontWeight: 700 }}>수정됨</span>}
                <span style={{ flex: 1 }} />
                <span style={{ fontSize: 11, color: "#9ca3af", fontFamily: "ui-monospace,monospace" }}>{a.sheet}</span>
              </div>

              <WsTabs items={TABS.map((t) => ({ v: t, label: t }))} tab={tab} onTab={setTab} badge={badge} />

              {/* 개요 */}
              {tab === "개요" && (
                <div style={{ ...S.card, padding: 16, display: "flex", flexDirection: "column", gap: 14 }}>
                  <div>
                    <div style={{ display: "flex", alignItems: "center", gap: 4, fontSize: 12, color: "#6b7280", marginBottom: 6 }}>
                      프로젝트 이름
                      <InfoTip title="프로젝트 이름" width={300}>
                        이름을 넣으면 목록과 제목에 이름이 앞에 나옵니다. 비우면 <b>S/O</b> 가 앞에 나옵니다.
                        이름은 브라우저에 저장됩니다.
                      </InfoTip>
                    </div>
                    {editName === null ? (
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        <span style={{ fontSize: 14, fontWeight: 700 }}>{nameOf(a) || <span style={{ color: "#9ca3af", fontWeight: 400 }}>(이름 없음 · S{a.section}/O{a.owner})</span>}</span>
                        <button onClick={() => setEditName(nameOf(a))} style={S.smallBtn}>{nameOf(a) ? "이름 수정" : "이름 입력"}</button>
                      </div>
                    ) : (
                      <div style={{ display: "flex", alignItems: "center", gap: 8, maxWidth: 420 }}>
                        <input autoFocus style={{ ...S.input, flex: 1 }} value={editName} placeholder={`예) 아이글 출석부 (비우면 S${a.section}/O${a.owner})`}
                          onChange={(e) => setEditName(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter") saveName(); if (e.key === "Escape") setEditName(null); }} />
                        <button onClick={saveName} style={S.primary}>저장</button>
                        <button onClick={() => setEditName(null)} style={S.ghost}>취소</button>
                      </div>
                    )}
                  </div>
                  <div>
                    <div style={{ display: "flex", alignItems: "center", gap: 4, fontSize: 12, color: "#6b7280", marginBottom: 6 }}>
                      할당 코드
                      <InfoTip title="할당 코드" width={300}>
                        원장에서 <b>불러온 값</b>이라 이 화면에서는 고치지 않습니다. 코드 발급·할당은 SOBP 맵 ▸ 직접 코드 할당에서 합니다.
                      </InfoTip>
                    </div>
                    <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 10 }}>
                      {[["코드 종류", a.pds], ["Section", `S${a.section}`], ["Owner", `O${a.owner}`]].map(([l, v]) => (
                        <div key={l} style={{ border: "1px solid #eef0f4", borderRadius: 10, padding: "10px 12px", background: "#fafbfc" }}>
                          <div style={{ fontSize: 10.5, color: "#6b7280" }}>{l}</div>
                          <div style={{ fontSize: 15, fontWeight: 700, fontFamily: "ui-monospace,monospace" }}>{v}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                  <div>
                    <div style={{ display: "flex", alignItems: "center", gap: 4, fontSize: 12, color: "#6b7280", marginBottom: 6 }}>
                      코드 정보
                      <InfoTip title="코드 정보" width={300}>원본 시트 첫 칸(머리말)을 그대로 보여줍니다. 고치려면 <b>원본 시트</b> 탭에서 그 칸을 누르세요.</InfoTip>
                    </div>
                    <div style={{ border: "1px solid #eef0f4", borderRadius: 10, padding: "10px 12px", fontSize: 12.5, color: "#374151", lineHeight: 1.75, background: "#fafbfc", whiteSpace: "pre-wrap" }}>
                      {overview || <span style={{ color: "#9ca3af" }}>머리말 설명이 없습니다.</span>}
                    </div>
                  </div>
                  <div style={{ display: "flex", alignItems: "center", gap: 14, fontSize: 12, color: "#6b7280" }}>
                    <span>프로젝트 <b style={{ color: "#111827" }}>{proj.length}</b></span>
                    <span>원본 시트 <b style={{ color: "#0f766e" }}>{raw.length}</b>행</span>
                    <span>컨트롤러 이미지 <b style={{ color: "#111827" }}>{imgs.length}</b></span>
                    <span style={{ flex: 1 }} />
                    {/* 추가한 PUI 프로젝트만 지운다 — 불러온 할당은 지우지 않는다 `PC-378` */}
                    {isAdded && <button onClick={delProject} style={{ ...S.linkBtn, color: "#dc2626" }}>이 PUI 프로젝트 삭제</button>}
                  </div>
                </div>
              )}

              {/* 프로젝트 / 할당 코드 — 열 모양 그대로 입력칸 `PC-377` */}
              {tab === "프로젝트 / 할당 코드" && (
                <div style={{ ...S.card, padding: 0 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, padding: "10px 12px", borderBottom: "1px solid #eef0f4", flexWrap: "wrap" }}>
                    <button onClick={() => setProj([...proj, { ...EMPTY_PROJ }])} style={S.smallBtn}>＋ 행 추가</button>
                    <InfoTip title="프로젝트 / 할당 코드" width={320}>
                      불러온 표를 그대로 고칩니다. 칸을 눌러 입력하고 <b>[저장]</b> 을 누르면 브라우저에 저장됩니다.
                      <b>[불러온 값으로]</b> 는 고친 내용을 버리고 원장 값으로 돌립니다.
                    </InfoTip>
                    <span style={{ flex: 1 }} />
                    {projDirty && <span style={{ fontSize: 11.5, color: "#b45309" }}>저장하지 않은 내용이 있습니다</span>}
                    {projEdited && !projDirty && <span style={{ fontSize: 11.5, color: "#6b7280" }}>브라우저에 저장됨</span>}
                    <button onClick={resetProj} disabled={!projEdited && !projDirty} style={{ ...S.ghost, padding: "6px 12px", fontSize: 12.5, opacity: !projEdited && !projDirty ? .5 : 1 }}>불러온 값으로</button>
                    <button onClick={saveProj} disabled={!projDirty} style={{ ...S.primary, padding: "6px 14px", fontSize: 12.5, opacity: projDirty ? 1 : .5 }}>저장</button>
                  </div>
                  <div style={{ overflowX: "auto" }}>
                    <table style={{ ...S.table, textAlign: "left", minWidth: 1000 }}>
                      <thead><tr>{PCOLS.map(([k, h]) => <th key={k} style={S.th}>{h}</th>)}<th style={{ ...S.th, width: 56 }} /></tr></thead>
                      <tbody>
                        {proj.map((p, i) => (
                          <tr key={i} style={{ borderTop: "1px solid #eef0f4" }}>
                            {PCOLS.map(([k, , w]) => (
                              <td key={k} style={{ padding: "6px 8px" }}>
                                <input value={p[k] ?? ""} style={{ ...S.input, width: w, padding: "6px 8px", fontSize: 12.5 }}
                                  onChange={(e) => setProj(proj.map((q, j) => (j === i ? { ...q, [k]: e.target.value } : q)))} />
                              </td>
                            ))}
                            <td style={{ padding: "6px 8px", whiteSpace: "nowrap" }}>
                              <button onClick={() => setProj(proj.filter((_, j) => j !== i))} style={{ ...S.linkBtn, color: "#dc2626", fontSize: 11.5 }}>삭제</button>
                            </td>
                          </tr>
                        ))}
                        {!proj.length && (
                          <tr><td colSpan={PCOLS.length + 1} style={{ padding: 20, fontSize: 12.5, color: "#9ca3af" }}>
                            프로젝트 / 할당 코드가 없습니다. <b>＋ 행 추가</b> 로 넣거나 <b>원본 시트</b> 탭에서 확인하세요.
                          </td></tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {/* 원본 시트 — 업로드 · 붙여넣기 · 셀 수정 `PC-377` */}
              {tab === "원본 시트" && (
                <div style={{ ...S.card, padding: 0 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, padding: "10px 12px", borderBottom: "1px solid #eef0f4", flexWrap: "wrap" }}>
                    <label style={{ ...(S.smallBtn as React.CSSProperties), display: "inline-block", cursor: "pointer" }}>
                      ⬆ 원본 시트 업로드
                      <input type="file" accept=".xlsx,.xlsm,.xls,.csv" style={{ display: "none" }} onChange={(e) => { onSheet(e.target.files?.[0]); e.target.value = ""; }} />
                    </label>
                    <button onClick={() => setPaste("")} style={S.smallBtn}>엑셀에서 붙여넣기</button>
                    <button onClick={addRow} style={S.smallBtn}>＋ 행</button>
                    <button onClick={addCol} style={S.smallBtn}>＋ 열</button>
                    <InfoTip title="원본 시트" width={340}>
                      엑셀(.xlsx · .xls) · CSV 파일을 올리면 그대로 읽습니다 — 시트가 여러 개면 <b>어느 시트를 올릴지 고릅니다</b>(병합 셀은 같은 값으로 채웁니다 · 최대 {MAX_ROW}행 · {MAX_COL}열).
                      칸을 누르면 바로 고칠 수 있고, Enter 는 아래 칸으로, Esc 는 취소입니다. 올리거나 고친 내용은 브라우저에 저장됩니다.
                    </InfoTip>
                    <span style={{ flex: 1 }} />
                    {rawDirty && <span style={{ fontSize: 11.5, color: "#b45309" }}>저장하지 않은 내용이 있습니다</span>}
                    {rawEdited && !rawDirty && <span style={{ fontSize: 11.5, color: "#6b7280" }}>브라우저에 저장됨</span>}
                    <button onClick={resetRaw} disabled={!rawEdited && !rawDirty} style={{ ...S.ghost, padding: "6px 12px", fontSize: 12.5, opacity: !rawEdited && !rawDirty ? .5 : 1 }}>불러온 원본으로</button>
                    <button onClick={() => saveRaw()} disabled={!rawDirty} style={{ ...S.primary, padding: "6px 14px", fontSize: 12.5, opacity: rawDirty ? 1 : .5 }}>저장</button>
                  </div>
                  <div style={{ overflow: "auto", maxHeight: "calc(100vh - 340px)", padding: "6px 10px" }}>
                    {raw.length ? (
                      <table style={{ ...S.table, textAlign: "left", fontSize: 11.5 }}>
                        <tbody>
                          {raw.map((row, i) => (
                            <tr key={i} style={{ borderTop: "1px solid #f3f4f6" }}>
                              <td style={{ padding: "2px 4px", color: "#cbd5e1", fontSize: 10, textAlign: "right", userSelect: "none", whiteSpace: "nowrap", position: "sticky", left: 0, background: "#fff" }}>
                                {i + 1}
                                <button onClick={() => delRow(i)} title="행 삭제" style={{ ...S.linkBtn, color: "#f87171", fontSize: 11, padding: "0 2px", marginLeft: 2 }}>✕</button>
                              </td>
                              {row.map((c, j) => (
                                cell && cell.r === i && cell.c === j ? (
                                  <td key={j} style={{ padding: 1 }}>
                                    <input autoFocus value={draft} onFocus={(e) => e.currentTarget.select()} onChange={(e) => setDraft(e.target.value)} onBlur={() => commitCell()}
                                      onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); commitCell(true); } if (e.key === "Escape") setCell(null); }}
                                      style={{ ...S.input, width: 180, padding: "3px 6px", fontSize: 11.5, border: "1px solid #2563eb" }} />
                                  </td>
                                ) : (
                                  <td key={j} onClick={() => openCell(i, j)} title="눌러서 고치기"
                                    style={{ padding: "4px 8px", whiteSpace: "nowrap", maxWidth: 220, overflow: "hidden", textOverflow: "ellipsis", color: "#374151", cursor: "text" }}>{c}</td>
                                )
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    ) : (
                      <div style={{ fontSize: 12.5, color: "#9ca3af", padding: 20, border: "1px dashed #e5e7eb", borderRadius: 10, textAlign: "center", margin: 8 }}>
                        원본 시트가 없습니다. <b>⬆ 원본 시트 업로드</b> 로 엑셀을 올리거나 <b>엑셀에서 붙여넣기</b> 로 넣어주세요.
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* 컨트롤러 이미지 */}
              {tab === "컨트롤러 이미지" && (
                <div style={{ ...S.card, padding: 16 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <label style={{ ...(S.smallBtn as React.CSSProperties), display: "inline-block", cursor: "pointer" }}>
                      ＋ 이미지 업로드
                      <input type="file" accept="image/*" multiple style={{ display: "none" }} onChange={(e) => onUpload(e.target.files)} />
                    </label>
                    <InfoTip title="컨트롤러 이미지" width={310}>
                      컨트롤러 디자인 시안·인쇄물 이미지를 한 번에 최대 <b>8장</b>까지 올립니다. 이미지를 누르면 크게 보고, 브라우저에 저장됩니다.
                    </InfoTip>
                  </div>
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(160px, 1fr))", gap: 10, marginTop: 12 }}>
                    {imgs.map((im) => (
                      <div key={im.id} style={{ border: "1px solid #eef0f4", borderRadius: 10, overflow: "hidden", background: "#fff" }}>
                        {/* eslint-disable-next-line @next/next/no-img-element */}
                        <img src={im.url} alt={im.name} onClick={() => setZoom(im)} style={{ width: "100%", height: 120, objectFit: "contain", background: "#fafbfc", cursor: "zoom-in", display: "block" }} />
                        <div style={{ display: "flex", alignItems: "center", gap: 6, padding: "6px 8px" }}>
                          <span style={{ fontSize: 10.5, color: "#6b7280", flex: 1, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{im.name}</span>
                          <button onClick={() => delImg(im.id)} style={{ ...S.linkBtn, color: "#dc2626", fontSize: 11 }}>삭제</button>
                        </div>
                      </div>
                    ))}
                    {imgs.length === 0 && <div style={{ fontSize: 12, color: "#9ca3af", padding: 14, border: "1px dashed #e5e7eb", borderRadius: 10, gridColumn: "1/-1", textAlign: "center" }}>업로드된 이미지가 없습니다. PUI 컨트롤러 디자인/인쇄 시안을 올려보세요.</div>}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* PUI 프로젝트 추가 `PC-378` */}
      {adding && (
        <div style={S.overlay} onClick={() => setAdding(false)}>
          <div style={{ ...S.modal, width: 560 }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 12 }}>
              <b style={{ fontSize: 14 }}>PUI 프로젝트 추가</b>
              <InfoTip title="PUI 프로젝트 추가" width={320}>
                이름은 비워도 됩니다 — 비우면 목록과 제목에 <b>S/O</b> 가 나옵니다.
                할당 코드는 원장에 있는 코드를 고르는 것이 기본이고, 원장에 없는 코드(개발·테스트용)는 직접 적습니다.
              </InfoTip>
            </div>

            <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 6 }}>프로젝트 이름</div>
            <input autoFocus value={aName} onChange={(e) => setAName(e.target.value)} style={{ ...S.input, marginBottom: 14 }}
              placeholder="예) 아이글 출석부 (비우면 S/O 로 보입니다)" />

            <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 6 }}>할당 코드</div>
            <div style={{ display: "flex", gap: 6, marginBottom: 10 }}>
              {([["ledger", "원장에서 고르기"], ["manual", "직접 입력"]] as const).map(([v, l]) => (
                <button key={v} onClick={() => setAMode(v)} style={{ ...S.smallBtn, ...(aMode === v ? { background: "#eef6ff", borderColor: "#93c5fd", color: "#1d4ed8", fontWeight: 700 } : {}) }}>{l}</button>
              ))}
              <span style={{ flex: 1 }} />
              <select value={aPds} onChange={(e) => setAPds(e.target.value)} style={{ ...S.input, width: 110, padding: "5px 8px", fontSize: 12 }}>
                {PDS.map((k) => <option key={k} value={k}>{k}</option>)}
              </select>
            </div>

            {aMode === "ledger" ? (
              <>
                <input value={aQuery} onChange={(e) => setAQuery(e.target.value)} style={{ ...S.input, marginBottom: 8 }}
                  placeholder="고객사 이름이나 S3/O1011 · 1011 로 찾기" />
                <div style={{ maxHeight: 240, overflow: "auto", border: "1px solid #eef0f4", borderRadius: 10 }}>
                  {LEDGER.filter((c) => {
                    const q = aQuery.trim().toLowerCase();
                    return !q || c.account.toLowerCase().includes(q) || `s${c.section}/o${c.owner}`.includes(q) || String(c.owner).includes(q);
                  }).slice(0, 80).map((c) => {
                    const on = aPick?.section === c.section && aPick?.owner === c.owner;
                    const used = allocs.some((x) => x.section === c.section && x.owner === c.owner);
                    return (
                      <button key={`${c.section}-${c.owner}`} onClick={() => setAPick(c)}
                        style={{ display: "flex", alignItems: "center", gap: 8, width: "100%", textAlign: "left", border: 0, borderBottom: "1px solid #f3f4f6", background: on ? "#f5f9ff" : "#fff", padding: "8px 12px", fontSize: 12.5, cursor: "pointer", color: on ? "#1d4ed8" : "#374151", fontWeight: on ? 700 : 400 }}>
                        <span style={{ fontFamily: "ui-monospace,monospace", fontSize: 11.5, color: on ? "#1d4ed8" : "#6b7280", width: 92 }}>S{c.section}/O{c.owner}</span>
                        <span style={{ flex: 1, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{c.account}</span>
                        {used && <span style={{ ...S.tag, fontSize: 10 }}>이미 쓰는 중</span>}
                      </button>
                    );
                  })}
                  {!LEDGER.some((c) => {
                    const q = aQuery.trim().toLowerCase();
                    return !q || c.account.toLowerCase().includes(q) || `s${c.section}/o${c.owner}`.includes(q) || String(c.owner).includes(q);
                  }) && <div style={{ padding: 18, fontSize: 12.5, color: "#9ca3af", textAlign: "center" }}>찾는 코드가 없습니다. 원장에 없는 코드는 <b>직접 입력</b> 으로 넣어주세요.</div>}
                </div>
              </>
            ) : (
              <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <span style={{ fontSize: 12, color: "#6b7280" }}>Section</span>
                <input value={aSec} onChange={(e) => setASec(e.target.value)} style={{ ...S.input, width: 110, fontFamily: "ui-monospace,monospace" }} placeholder="3" />
                <span style={{ fontSize: 12, color: "#6b7280" }}>Owner</span>
                <input value={aOwn} onChange={(e) => setAOwn(e.target.value)} style={{ ...S.input, width: 110, fontFamily: "ui-monospace,monospace" }} placeholder="1014" />
              </div>
            )}

            <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 14 }}>
              <span style={{ fontSize: 12, color: "#6b7280" }}>
                {addSO ? <>고른 코드 <b style={{ color: "#111827", fontFamily: "ui-monospace,monospace" }}>{addSO.pds} · S{addSO.section}/O{addSO.owner}</b></> : <span style={{ color: "#9ca3af" }}>코드를 고르거나 적어주세요.</span>}
              </span>
              <span style={{ flex: 1 }} />
              <button onClick={() => setAdding(false)} style={S.ghost}>취소</button>
              <button onClick={addProject} style={{ ...S.primary, opacity: addSO ? 1 : .5 }}>추가</button>
            </div>
          </div>
        </div>
      )}

      {/* 올린 파일의 시트 고르기 — 시트가 여러 개일 때 */}
      {pick && (
        <div style={S.overlay} onClick={() => setPick(null)}>
          <div style={{ ...S.modal, width: 460 }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 4 }}>
              <b style={{ fontSize: 14 }}>어느 시트를 올릴까요?</b>
              <InfoTip title="시트 고르기" width={300}>올린 파일에 시트가 여러 개입니다. 이 할당과 이름이 같은 시트는 파랗게 보입니다.</InfoTip>
            </div>
            <div style={{ fontSize: 11.5, color: "#9ca3af", marginBottom: 10, fontFamily: "ui-monospace,monospace" }}>{pick.file}</div>
            <div style={{ maxHeight: 320, overflow: "auto", display: "flex", flexDirection: "column", gap: 4 }}>
              {pick.wb.SheetNames.map((n) => {
                const same = n === sel;
                return (
                  <button key={n} onClick={() => takeSheet(pick.wb, n)}
                    style={{ textAlign: "left", border: `1px solid ${same ? "#93c5fd" : "#eef0f4"}`, background: same ? "#f5f9ff" : "#fff", borderRadius: 9, padding: "9px 12px", fontSize: 12.5, cursor: "pointer", color: same ? "#1d4ed8" : "#374151", fontWeight: same ? 700 : 400 }}>
                    {n}{same && <span style={{ ...S.tag, marginLeft: 6, fontSize: 10, background: "#eef6ff", color: "#2563eb" }}>이 할당</span>}
                  </button>
                );
              })}
            </div>
            <div style={{ display: "flex", justifyContent: "flex-end", marginTop: 12 }}>
              <button onClick={() => setPick(null)} style={S.ghost}>취소</button>
            </div>
          </div>
        </div>
      )}

      {/* 엑셀에서 붙여넣기 */}
      {paste !== null && (
        <div style={S.overlay} onClick={() => setPaste(null)}>
          <div style={{ ...S.modal, width: 640 }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 8 }}>
              <b style={{ fontSize: 14 }}>엑셀에서 붙여넣기</b>
              <InfoTip title="붙여넣기" width={300}>엑셀에서 칸을 골라 복사(Ctrl+C)한 뒤 아래에 붙여넣으면(Ctrl+V) 칸 모양 그대로 원본 시트가 됩니다.</InfoTip>
            </div>
            <textarea autoFocus value={paste} onChange={(e) => setPaste(e.target.value)} rows={12}
              placeholder={"엑셀에서 복사한 칸을 그대로 붙여넣으세요."}
              style={{ ...S.input, fontFamily: "ui-monospace,monospace", fontSize: 12, lineHeight: 1.6, resize: "vertical" }} />
            <div style={{ display: "flex", justifyContent: "flex-end", gap: 8, marginTop: 10 }}>
              <button onClick={() => setPaste(null)} style={S.ghost}>취소</button>
              <button onClick={onPaste} style={S.primary}>원본 시트로 넣기</button>
            </div>
          </div>
        </div>
      )}

      {/* 이미지 확대 */}
      {zoom && (
        <div onClick={() => setZoom(null)} style={{ position: "fixed", inset: 0, background: "rgba(15,23,42,.75)", display: "grid", placeItems: "center", zIndex: 60, padding: 24, cursor: "zoom-out" }}>
          <div onClick={(e) => e.stopPropagation()} style={{ background: "#fff", borderRadius: 12, padding: 12, maxWidth: "92vw", maxHeight: "92vh", overflow: "auto" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 8 }}>
              <b style={{ fontSize: 13 }}>{zoom.name}</b><span style={{ flex: 1 }} />
              <button onClick={() => setZoom(null)} style={S.ghost}>닫기 ✕</button>
            </div>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={zoom.url} alt={zoom.name} style={{ maxWidth: "88vw", maxHeight: "80vh", display: "block" }} />
          </div>
        </div>
      )}
    </div>
  );
}
