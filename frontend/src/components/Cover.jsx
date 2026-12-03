// Bìa sách tỉ lệ 2:3: có anh_bia thì dùng ảnh, không thì vẽ SVG theo sach.bia (BiaSach ở backend).
// Bản "nho" (< 80px) giản lược để chữ không nhòe. Mục đơn hàng không có sach.bia thì tự chọn màu/khuôn theo mã.
const BANG_MAU = ["#2e7d32", "#1565c0", "#00695c", "#9a3412", "#4527a0", "#37474f", "#6a1b9a", "#1e3a5f"];
const BANG_KHUON = ["co_dien", "hien_dai", "ky_nang", "thieu_nhi"];
const SERIF = "'Noto Serif', 'Times New Roman', serif";
const SANS = "'Be Vietnam Pro', 'Segoe UI', system-ui, sans-serif";

function thongSo(sach) {
  const id = sach.ma ?? sach.ma_sach ?? 0;
  const tieuDe = sach.tieu_de || "Sách chưa đặt tên";
  const b = sach.bia;
  return {
    id, tieuDe,
    tacGia: sach.tac_gia || "",
    mau: sach.mau_bia || BANG_MAU[id % BANG_MAU.length],
    dong: b?.dong_tieu_de || [tieuDe],
    coChu: b?.co_chu || 23,
    mauChu: b?.mau_chu || "#ffffff",
    mauPhu: b?.mau_phu || "#ffffff",
    khuon: b?.khuon || BANG_KHUON[id % BANG_KHUON.length],
  };
}

function BiaNho({ t }) {
  const tu = t.tieuDe.split(/\s+/);
  const ghep = tu.length > 1 && tu[0].length + tu[1].length <= 9;
  const dong1 = (ghep ? `${tu[0]} ${tu[1]}` : tu[0]).slice(0, 10);
  const daLay = ghep ? 2 : 1;
  const dong2 = tu.length > daLay ? (tu[daLay] + (tu.length > daLay + 1 ? "…" : "")).slice(0, 10) : "";
  const c = t.mauChu;
  return (
    <svg className="bia__svg" viewBox="0 0 240 360" role="img" aria-label={`Bìa sách ${t.tieuDe}`}>
      <rect width="240" height="360" fill={t.mau} />
      <rect width="26" height="360" fill="#000" fillOpacity="0.22" />
      {t.khuon === "co_dien" && <>
        <rect x="32" y="24" width="188" height="312" rx="6" fill="none" stroke={c} strokeOpacity="0.45" strokeWidth="5" />
        <polygon points="128,58 142,72 128,86 114,72" fill={c} fillOpacity="0.55" />
      </>}
      {t.khuon === "hien_dai" && <>
        <polygon points="124,0 240,0 240,124" fill={c} fillOpacity="0.16" />
        <rect x="38" y="88" width="10" height="176" rx="5" fill={c} fillOpacity="0.68" />
      </>}
      {t.khuon === "ky_nang" && <>
        <rect x="26" width="214" height="44" fill={c} fillOpacity="0.16" />
        <path d="M 42 104 L 214 104 M 42 260 L 214 260" stroke={c} strokeOpacity="0.55" strokeWidth="6" />
      </>}
      {t.khuon === "thieu_nhi" && <>
        <rect x="32" y="24" width="188" height="312" rx="26" fill="none" stroke={c} strokeOpacity="0.48" strokeWidth="5" strokeDasharray="14 10" />
        <path d="M 124 62 L 130 46 L 136 62 L 152 68 L 136 74 L 130 90 L 124 74 L 108 68 Z" fill={c} fillOpacity="0.55" />
      </>}
      <text x="130" y={dong2 ? 176 : 198} textAnchor="middle" fill={c} fontFamily={t.khuon === "co_dien" ? SERIF : SANS} fontSize="38" fontWeight="800">
        <tspan x="130" dy="0">{dong1}</tspan>
        {dong2 && <tspan x="130" dy="50">{dong2}</tspan>}
      </text>
    </svg>
  );
}

function Chu({ t, x, y, neo = "middle", font = SANS, co, dam = 800 }) {
  const buoc = t.coChu + 8;
  return (
    <text x={x} y={y} textAnchor={neo} fill={t.mauChu} fontFamily={font} fontSize={co ?? t.coChu} fontWeight={dam}>
      {t.dong.map((d, i) => <tspan key={i} x={x} dy={i ? buoc : 0}>{d}</tspan>)}
    </text>
  );
}

function BiaDay({ t, co }) {
  const c = t.mauChu;
  const idGay = `bia-${t.id}-${co}-gay`;
  const yGiua = 152 - ((t.dong.length - 1) * (t.coChu + 8)) / 2;
  const tacGia = t.tacGia.length > 22 ? `${t.tacGia.slice(0, 22)}…` : t.tacGia;
  const gay = <rect width="20" height="360" fill={`url(#${idGay})`} />;
  return (
    <svg className="bia__svg" viewBox="0 0 240 360" role="img" aria-label={`Bìa sách ${t.tieuDe}${t.tacGia ? ` — ${t.tacGia}` : ""}`}>
      <defs>
        <linearGradient id={idGay} x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stopColor="#000" stopOpacity="0.28" />
          <stop offset="65%" stopColor="#000" stopOpacity="0.08" />
          <stop offset="86%" stopColor="#fff" stopOpacity="0.2" />
          <stop offset="100%" stopColor="#fff" stopOpacity="0" />
        </linearGradient>
      </defs>
      <rect width="240" height="360" fill={t.mau} />
      {t.khuon === "co_dien" && <>
        <rect x="26" y="18" width="198" height="324" rx="4" fill="none" stroke={c} strokeOpacity="0.34" strokeWidth="1.2" />
        <rect x="32" y="24" width="186" height="312" rx="2" fill="none" stroke={c} strokeOpacity="0.18" strokeWidth="1" />
        <path d="M 64 48 L 112 48 M 138 48 L 186 48" stroke={c} strokeOpacity="0.38" strokeWidth="1" />
        <polygon points="125,41 131,48 125,55 119,48" fill={c} fillOpacity="0.48" />
        <path d="M 78 248 L 116 248 M 134 248 L 172 248" stroke={c} strokeOpacity="0.38" strokeWidth="1" />
        <polygon points="125,244 129,248 125,252 121,248" fill={c} fillOpacity="0.52" />
        {gay}
        <Chu t={t} x={125} y={Math.trunc(yGiua)} font={SERIF} dam={700} />
        {tacGia && <text x="125" y="294" textAnchor="middle" fill={t.mauPhu} fontFamily={SERIF} fontSize="16" fontWeight="700">{tacGia}</text>}
      </>}
      {t.khuon === "hien_dai" && <>
        <polygon points="130,0 240,0 240,120" fill={c} fillOpacity="0.09" />
        <circle cx="212" cy="312" r="64" fill={c} fillOpacity="0.08" />
        <rect x="32" y="64" width="4" height="156" rx="2" fill={c} fillOpacity="0.62" />
        <path d="M 32 256 L 216 256" stroke={c} strokeOpacity="0.36" strokeWidth="1.5" />
        <rect x="196" y="282" width="18" height="18" rx="3" fill="none" stroke={c} strokeOpacity="0.4" strokeWidth="1.5" />
        {gay}
        <Chu t={t} x={46} y={Math.trunc(yGiua - 4)} neo="start" co={t.coChu - 1} />
        {tacGia && <text x="46" y="296" textAnchor="start" fill={t.mauPhu} fontFamily={SANS} fontSize="16" fontWeight="600">
          {tacGia.length > 19 ? `${tacGia.slice(0, 19)}…` : tacGia}</text>}
      </>}
      {t.khuon === "ky_nang" && <>
        <rect x="20" width="220" height="32" fill={c} fillOpacity="0.1" />
        <g fill={c} fillOpacity="0.28">
          {[52, 64, 76].flatMap((y) => [190, 202, 214].map((x) => <circle key={`${x}-${y}`} cx={x} cy={y} r="2.2" />))}
        </g>
        <path d="M 34 88 L 216 88" stroke={c} strokeOpacity="0.48" strokeWidth="2.4" />
        <path d="M 34 236 L 216 236" stroke={c} strokeOpacity="0.48" strokeWidth="2.4" />
        <rect x="34" y="272" width="182" height="44" rx="10" fill={c} fillOpacity="0.1" />
        {gay}
        <Chu t={t} x={125} y={Math.trunc(yGiua + 8)} />
        {tacGia && <text x="125" y="300" textAnchor="middle" fill={t.mauPhu} fontFamily={SANS} fontSize="16" fontWeight="600">{tacGia}</text>}
      </>}
      {t.khuon === "thieu_nhi" && <>
        <path d="M 34 252 L 34 114 A 91 91 0 0 1 216 114 L 216 252 Z" fill={c} fillOpacity="0.09" />
        <rect x="26" y="18" width="198" height="324" rx="18" fill="none" stroke={c} strokeOpacity="0.34" strokeWidth="1.6" strokeDasharray="6 5" />
        <path d="M 56 54 L 59 46 L 62 54 L 70 57 L 62 60 L 59 68 L 56 60 L 48 57 Z" fill={c} fillOpacity="0.44" />
        <path d="M 190 48 L 192 42 L 194 48 L 200 50 L 194 52 L 192 58 L 190 52 L 184 50 Z" fill={c} fillOpacity="0.38" />
        <circle cx="176" cy="64" r="3" fill={c} fillOpacity="0.35" />
        <path d="M 48 256 Q 86 244 125 256 T 202 256" fill="none" stroke={c} strokeOpacity="0.42" strokeWidth="2" strokeLinecap="round" />
        {gay}
        <Chu t={t} x={125} y={Math.trunc(yGiua + 4)} />
        {tacGia && <text x="125" y="296" textAnchor="middle" fill={t.mauPhu} fontFamily={SANS} fontSize="16.5" fontWeight="600">{tacGia}</text>}
      </>}
    </svg>
  );
}

export default function Cover({ sach, nho = false, co = nho ? "nho" : "vua" }) {
  const t = thongSo(sach);
  if (sach.anh_bia) {
    return (
      <div className={`bia bia--${co} bia--co-anh`}>
        <img className="bia__anh" src={sach.anh_bia} alt={`Bìa sách ${t.tieuDe}`} loading={co === "lon" ? "eager" : "lazy"} decoding="async" />
      </div>
    );
  }
  return <div className={`bia bia--${co}`}>{co === "nho" ? <BiaNho t={t} /> : <BiaDay t={t} co={co} />}</div>;
}
