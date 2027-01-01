# Dibangun dari folder proyek:  docker compose -f aplikasi/compose.yaml up -d --build
FROM node:24-alpine
WORKDIR /app
COPY versi.json ./
COPY template/ template/
COPY skrip/buat-klien/ skrip/buat-klien/
COPY skrip/cek-data/ skrip/cek-data/
COPY alat-internal/ alat-internal/
COPY aplikasi/server.mjs aplikasi/data.mjs aplikasi/audit.mjs aplikasi/masuk.mjs aplikasi/terjemah.mjs aplikasi/contoh.mjs aplikasi/terbit.mjs aplikasi/online.mjs aplikasi/cadangan.mjs aplikasi/
COPY aplikasi/publik/ aplikasi/publik/
ENV DATA=/data PORT=8080
USER node
EXPOSE 8080
CMD ["node", "aplikasi/server.mjs"]
