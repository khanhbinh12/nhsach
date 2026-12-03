# Bước 1: build React thành file tĩnh (frontend/dist).
FROM node:22-alpine AS frontend
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Bước 2: chạy Flask bằng gunicorn, phục vụ cả API lẫn bản build React trên một cổng.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000 \
    NHA_SACH_DB=/app/backend/var/nha_sach.db
WORKDIR /app/backend

COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0

COPY backend/ ./
# Flask tìm bản build ở ../frontend/dist so với thư mục backend (xem app/core/paths.py).
COPY --from=frontend /src/frontend/dist /app/frontend/dist

# Chạy bằng user thường. Các thư mục được ghi (CSDL, khóa bí mật, ảnh tải lên) sẽ là volume.
RUN useradd --create-home --uid 1000 nhasach \
    && mkdir -p var instance app/static/uploads \
    && chown -R nhasach:nhasach var instance app/static/uploads
USER nhasach

EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/api/danh-muc', timeout=4)"

# Một tiến trình, nhiều luồng: bộ đếm đăng nhập sai và khóa xử lý đơn tự động nằm trong bộ nhớ tiến trình,
# chạy nhiều worker thì mỗi worker giữ một bản riêng.
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT} --workers 1 --threads 8 --access-logfile - wsgi:app"]
