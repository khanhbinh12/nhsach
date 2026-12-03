"""Chạy nhà sách trên localhost và nạp dữ liệu mẫu lần đầu."""
import os

from app import create_app
from config import CauHinh


if __name__ == "__main__":
    ung_dung = create_app(CauHinh.tu_moi_truong())
    ung_dung.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
