@echo off
title Panduan Tamu
rem Membuka halaman isian Panduan Tamu: coba WiFi rumah dulu, lalu Tailscale.
for %%A in (http://192.168.1.191:8080 http://100.127.134.45:8080) do (
  curl.exe -s -o nul --max-time 4 %%A && (start "" %%A & exit /b 0)
)
echo.
echo  Halaman isian tidak bisa dihubungi.
echo.
echo  Periksa: 1. home server menyala
echo           2. komputer ini tersambung ke WiFi rumah, atau Tailscale menyala
echo.
pause
