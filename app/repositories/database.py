"""Kết nối SQLite và ranh giới giao dịch."""
from contextlib import contextmanager
from datetime import datetime
import sqlite3

from ..models.search import TuKhoaTim
from .schema import SCHEMA, DiChuyenLuocDo


class CoSoDuLieu:
    def __init__(self, duong_dan):
        self.duong_dan = duong_dan

    @contextmanager
    def doc(self):
        conn = sqlite3.connect(self.duong_dan, isolation_level=None, timeout=10)
        try:
            conn.row_factory = sqlite3.Row
            conn.create_function('khoa_tim', 1, TuKhoaTim.chuan_hoa)
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA synchronous = NORMAL")
            yield conn
        finally:
            conn.close()

    def tao_bang(self, luc=None):
        with self.doc() as conn:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.executescript(SCHEMA)
        DiChuyenLuocDo().chay(self, luc if luc is not None else datetime.now())

    @contextmanager
    def giao_dich(self, *, kiem_khoa_ngoai=True):
        with self.doc() as conn:
            if not kiem_khoa_ngoai:
                conn.execute("PRAGMA foreign_keys = OFF")
            # Khóa giao dịch ghi trước khi đọc tồn và lượt giảm giá.
            conn.execute("BEGIN IMMEDIATE")
            try:
                yield conn
                conn.commit()
            except BaseException:
                conn.rollback()
                raise
