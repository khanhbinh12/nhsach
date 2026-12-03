export default function Cover({ sach, nho = false, co = nho ? "nho" : "vua" }) {
  const tieuDe = sach.tieu_de || "Sách chưa đặt tên";
  const nhan = `Bìa sách ${tieuDe}`;
  const lop = `bia bia--${co}`;
  if (sach.anh_bia) {
    return (
      <div className={`${lop} bia--co-anh`}>
        <img className="bia__anh" src={sach.anh_bia} alt={nhan} loading={co === "lon" ? "eager" : "lazy"} decoding="async" />
      </div>
    );
  }
  const bia = sach.bia;
  const dong = co === "nho" ? tieuDe.split(/\s+/).slice(0, 2) : bia?.dong_tieu_de || [tieuDe];
  const coChu = co === "nho" ? 34 : bia?.co_chu || 23;
  const mauChu = bia?.mau_chu || "#fff";
  return (
    <div className={lop}>
      <svg className="bia__svg" viewBox="0 0 240 360" role="img" aria-label={nhan}>
        <rect width="240" height="360" fill={sach.mau_bia || "#37474f"} />
        <rect width="20" height="360" fill="#000" opacity=".22" />
        <rect x="29" y="19" width="192" height="322" rx="4" fill="none" stroke={mauChu} opacity=".35" />
        <text x="125" y={166 - (dong.length - 1) * (coChu + 8) / 2} textAnchor="middle" fill={mauChu} fontSize={coChu} fontWeight="700">
          {dong.map((chu, i) => <tspan key={i} x="125" dy={i ? coChu + 8 : 0}>{co === "nho" ? chu.slice(0, 10) : chu}</tspan>)}
        </text>
        {co !== "nho" && <text x="125" y="294" textAnchor="middle" fill={mauChu} fontSize="16">{sach.tac_gia?.slice(0, 22)}</text>}
      </svg>
    </div>
  );
}
