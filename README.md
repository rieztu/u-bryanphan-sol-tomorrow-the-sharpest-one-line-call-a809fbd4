# SOL Tomorrow — The Sharpest One-Line Call

Satu kalimat call harga SOL/USD untuk Jumat, 11 Desember 2026:
satu level target, satu katalis, satu level pembatalan.

## Cara jalan

```sh
python3 main.py
```

Program menulis kalimat ke `entry.txt` di direktori output
(`MAKEFUN_OUTPUT_DIR`, kalau kosong `OUTPUT_DIR`, kalau kosong
direktori temp sistem), dan mencetak harga spot yang dipakai plus
kalimatnya ke stdout.

## Cara kerja

- Harga spot live dari CoinGecko (simple price API). Kalau gagal
  atau di luar $30–$150, pakai jangkar $59.92 (10 Des 2026 ~18:31 WIB).
- Level dalam dolar bulat, pembulatan setengah ke atas:
  target = spot × 1,085; pemicu = target − 2; pembatalan = spot
  dibulatkan. Urutan tangga dijaga (pemicu > pembatalan,
  target > pemicu).
- Dari jangkar $59.92: target **$65**, pemicu **$63**,
  pembatalan **$60**.

## Katalis

Memudarnya diskon ketakutan-kuantum: peringatan NSA 2 Desember
soal kriptanalisis berbantuan AI sempat mendorong SOL ke $52,00
pada 4 Desember; Anthropic dan OpenAI lalu menyatakan kelemahan
itu bukan ancaman langsung; Solana Foundation menargetkan Maret
2027 untuk upgrade pasca-kuantum pertamanya (Alpenglow sudah live
di mainnet sejak 21 Oktober 2026).

## Lisensi

MIT — lihat `LICENSE`.
