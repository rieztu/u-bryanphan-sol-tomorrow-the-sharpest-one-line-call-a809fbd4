"""SOL/USD one-line call untuk Jumat, 11 Desember 2026.

Harga spot live dari CoinGecko; kalau gagal atau di luar $30-$150,
pakai jangkar $59.92 (CoinGecko, 10 Des 2026 ~18:31 WIB).
Level dalam dolar bulat, pembulatan setengah ke atas.

Katalis: memudarnya diskon ketakutan-kuantum. Peringatan NSA 2 Des
soal kriptanalisis berbantuan AI sempat mendorong SOL ke $52,00
pada 4 Des; Anthropic dan OpenAI lalu menyatakan kelemahan itu bukan
ancaman langsung; Solana Foundation menargetkan Maret 2027 untuk
upgrade pasca-kuantum pertamanya (Alpenglow live sejak 21 Okt 2026).
"""
import json
import os
import tempfile
import urllib.request
from decimal import Decimal, ROUND_HALF_UP

ANCHOR = 59.92
URL = ("https://api.coingecko.com/api/v3/simple/price"
       "?ids=solana&vs_currencies=usd")


def rnd(x):
    return int(Decimal(repr(x)).quantize(Decimal("1"),
                                          rounding=ROUND_HALF_UP))


def spot():
    try:
        with urllib.request.urlopen(URL, timeout=10) as resp:
            price = float(json.load(resp)["solana"]["usd"])
        if 30 <= price <= 150:
            return price
    except Exception:
        pass
    return ANCHOR


s = spot()
target = rnd(s * 1.085)   # +8,5%: klaster likuidasi short di $65
trigger = target - 2      # penutupan harian di atas $63: short menutup posisi
invalid = rnd(s)          # support $60 harus bertahan
if trigger <= invalid:    # jaga urutan tangga walau quote-nya aneh
    invalid = trigger - 1
if target <= trigger:
    target = trigger + 1

line = (
    f"SOL closes Friday, December 11, 2026 at ${target} as the "
    f"quantum-scare discount unwinds and a break above ${trigger} "
    f"forces shorts to cover into the liquidation cluster, and the "
    f"call is dead on a daily close below ${invalid}."
)
print(f"spot: ${s:.2f}")
print(line)

out = (os.environ.get("MAKEFUN_OUTPUT_DIR")
       or os.environ.get("OUTPUT_DIR")
       or tempfile.gettempdir())
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "entry.txt"), "w") as f:
    f.write(line + "\n")
