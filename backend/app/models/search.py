"""Chuẩn hóa chữ để tìm kiếm không dấu, không phân biệt hoa thường."""
import unicodedata


class TuKhoaTim:
    @staticmethod
    def chuan_hoa(chu):
        chu = unicodedata.normalize("NFD", chu.casefold().replace("đ", "d"))
        return "".join(c for c in chu if not unicodedata.combining(c))
