import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Gọi API Flask qua proxy nên không cần CORS: /api, ảnh bìa và ảnh tải lên đều chuyển sang cổng 5000.
const backend = "http://127.0.0.1:5000";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { "/api": backend, "/static": backend, "/bia-ebook": backend },
  },
});
