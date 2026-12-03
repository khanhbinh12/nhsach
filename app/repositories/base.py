"""Lớp gốc cho mọi kho: giữ kết nối và đọc theo nhiều mã."""


class KhoCoBan:
    def __init__(self, conn):
        self.conn = conn

    def _theo_cac_ma(self, cac_ma, sql):
        # Giới hạn mỗi nhóm để các file SQLite dùng cấu hình cũ vẫn nhận đủ tham số.
        cac_ma = list(dict.fromkeys(cac_ma))
        for dau in range(0, len(cac_ma), 900):
            nhom = cac_ma[dau:dau + 900]
            placeholders = ", ".join("?" for _ in nhom)
            yield from self.conn.execute(f"{sql} IN ({placeholders})", nhom)
