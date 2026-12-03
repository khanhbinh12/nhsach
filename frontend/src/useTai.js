import { useCallback, useEffect, useState } from "react";

// Gọi một hàm API khi `phuThuoc` đổi; trả dữ liệu, trạng thái tải, lỗi và hàm tải lại.
export default function useTai(ham, phuThuoc) {
  const [trangThai, setTrangThai] = useState({ duLieu: null, dangTai: true, loi: null });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const tai = useCallback(ham, phuThuoc);

  const taiLai = useCallback(() => {
    let huy = false;
    setTrangThai((cu) => ({ ...cu, dangTai: true, loi: null }));
    tai()
      .then((duLieu) => !huy && setTrangThai({ duLieu, dangTai: false, loi: null }))
      .catch((e) => !huy && setTrangThai({ duLieu: null, dangTai: false, loi: e.message }));
    return () => { huy = true; };
  }, [tai]);

  useEffect(taiLai, [taiLai]);
  return { ...trangThai, taiLai };
}
