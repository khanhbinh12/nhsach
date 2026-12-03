"""Điểm vào WSGI cho máy chủ production (gunicorn trong Docker): `gunicorn wsgi:app`."""
from app import create_app
from config import CauHinh

app = create_app(CauHinh.tu_moi_truong())
