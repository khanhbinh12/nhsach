"""Phí giao hàng."""


class ChinhSachGiaoHang:
    PHI = 25000
    NGUONG_MIEN_PHI = 300000

    def con_thieu(self, sau_giam):
        return max(0, self.NGUONG_MIEN_PHI - sau_giam)

    def tinh_phi(self, sau_giam, co_hang=True):
        return self.PHI if co_hang and self.con_thieu(sau_giam) else 0
