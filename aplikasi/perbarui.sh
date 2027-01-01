#!/usr/bin/env bash
# Memperbarui aplikasi Panduan Tamu dari GitHub, langsung di server.
#   bash perbarui.sh [cabang]      bawaan: main
# Data di ~/panduan-tamu-data dan kunci di aplikasi/.env tidak disentuh.
# Repo privat: jalankan dengan GH_TOKEN berisi token GitHub yang hanya boleh membaca repo ini.
set -euo pipefail
CABANG="${1:-main}"; REPO="${REPO:-nugugautomation-prog/Buku-Panduan-Tamu}"; APP="$HOME/panduan-tamu"; LAMA="$HOME/panduan-tamu-lama"; DATA="$HOME/panduan-tamu-data"
berhenti() { echo "BERHENTI: $*" >&2; exit 1; }
command -v docker >/dev/null || berhenti "Docker tidak ada di server ini."
docker info >/dev/null 2>&1 || berhenti "Docker tidak bisa dipakai. Pastikan Docker jalan, atau jalankan dengan pengguna yang biasa Anda pakai."
[ -f "$APP/aplikasi/.env" ] || berhenti "Tidak ada $APP/aplikasi/.env. Aplikasi belum dipasang di folder itu."
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
echo "1/4 Mengunduh cabang $CABANG"
KEPALA=(); [ -n "${GH_TOKEN:-}" ] && KEPALA=(-H "Authorization: Bearer $GH_TOKEN")
curl -fsSL ${KEPALA[@]+"${KEPALA[@]}"} "https://api.github.com/repos/$REPO/tarball/$CABANG" -o "$TMP/baru.tar.gz" || berhenti "Gagal mengunduh. Periksa internet, nama cabang, dan apakah reponya privat."
mkdir "$TMP/baru"; tar -xzf "$TMP/baru.tar.gz" -C "$TMP/baru" --strip-components=1
[ -f "$TMP/baru/aplikasi/server.mjs" ] || berhenti "Isi unduhan tidak dikenal."
cp -p "$APP/aplikasi/.env" "$TMP/baru/aplikasi/.env"
echo "2/4 Mencadangkan data"
if [ -d "$DATA" ]; then C="$HOME/panduan-tamu-cadangan-$(date +%Y%m%d-%H%M%S).tar.gz"; (umask 077; tar -czf "$C" -C "$HOME" panduan-tamu-data); echo "    $C"; fi
echo "3/4 Memasang"
rm -rf "$LAMA"; mv "$APP" "$LAMA"; mv "$TMP/baru" "$APP"
nyala() { (cd "$1" && UID_SAYA="$(id -u)" GID_SAYA="$(id -g)" docker compose -f aplikasi/compose.yaml up -d --build); }
siap() { for _ in $(seq 1 ${TUNGGU:-30}); do curl -fsS -o /dev/null http://127.0.0.1:8080/manifest.webmanifest 2>/dev/null && return 0; sleep 1; done; return 1; }
echo "4/4 Menyalakan"
if nyala "$APP" && siap; then echo "SELESAI. Versi: $(grep -o '"template": *"[^"]*"' "$APP/versi.json"). Aplikasi lama disimpan di $LAMA"; exit 0; fi
echo "Yang baru tidak mau jalan. Mengembalikan yang lama." >&2
rm -rf "$APP"; mv "$LAMA" "$APP"; nyala "$APP" && siap && berhenti "Sudah kembali ke aplikasi lama. Data aman."
berhenti "Aplikasi lama juga belum jalan. Lihat: docker compose -f $APP/aplikasi/compose.yaml logs"
