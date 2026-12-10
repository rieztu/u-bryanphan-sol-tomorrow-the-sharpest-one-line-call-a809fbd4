#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest One-Line Call.

Writes exactly one sentence to $MAKEFUN_OUTPUT_DIR/entry.txt
(falling back to $OUTPUT_DIR, then the system temp dir).

The sentence is a single exact SOL/USD price call for Friday,
December 11, 2026: one target level, one catalyst, one
invalidation level.

How the levels are set
----------------------
The program first tries the live SOL spot price from CoinGecko.
If that fetch fails for any reason it falls back to the spot
anchor recorded at build time (SOL $59.92, CoinGecko,
10 December 2026 ~18:31 WIB). Prices far outside the sane band
for this thesis (< $30 or > $150) are also treated as a bad read
and fall back to the anchor, so the sentence never inherits a
garbage quote.

From the resolved price P the sentence levels are computed as
whole dollars (no stray decimals, so the output stays exactly
one sentence):

  target       = round(P * 1.085)   # ~+8.5%: the $65 short-
                                    # liquidation cluster
  trigger      = target - 2         # ~$63: a daily close above
                                    # it forces shorts to cover
  invalidation = round(P)           # ~$60: the support that
                                    # must hold

From the $59.92 anchor this reproduces the tape levels exactly:
target $65, trigger $63, invalidation $60.

The catalyst (one only): the unwinding of the quantum-scare
discount. The NSA's December 2 warning about AI-assisted
cryptanalysis drove SOL to $52.00 on December 4; Anthropic and
OpenAI then said the weaknesses are not an immediate threat,
and the Solana Foundation set a March 2027 target for its first
post-quantum upgrade (Alpenglow already live on mainnet since
October 21, 2026). The discount fades, shorts sitting under
$65 get squeezed.

Standard library only. Python 3.11+.
"""

import json
import os
import sys
import tempfile
import urllib.error
import urllib.request

COINGECKO_URL = (
    "https://api.coingecko.com/api/v3/simple/price"
    "?ids=solana&vs_currencies=usd"
)

# Spot anchor recorded at build time: SOL $59.92 (CoinGecko,
# 10 December 2026 ~18:31 WIB).
ANCHOR_PRICE = 59.92

# Sane band for the thesis; a live quote outside it is treated
# as a bad read and the anchor is used instead.
PRICE_LOW = 30.0
PRICE_HIGH = 150.0

UPSIDE = 1.085          # ~+8.5% to the $65 liquidation cluster
TRIGGER_GAP = 2         # cluster trigger sits $2 under target


def fetch_live_price() -> float | None:
    """Return the live SOL/USD spot price, or None on any failure."""
    request = urllib.request.Request(
        COINGECKO_URL, headers={"User-Agent": "sol-tomorrow-call/1.0"}
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            payload = json.load(response)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None
    try:
        price = float(payload["solana"]["usd"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (0 < price < 10_000):
        return None
    return price


def resolve_price() -> tuple[float, str]:
    """Live price when usable, otherwise the build-time anchor."""
    live = fetch_live_price()
    if live is not None and PRICE_LOW <= live <= PRICE_HIGH:
        return live, "live CoinGecko"
    return ANCHOR_PRICE, "anchor (CoinGecko, 10 Dec 2026 ~18:31 WIB)"


def _round_half_up(value: float) -> int:
    """Whole dollars, halves rounding up (unlike round()'s banker's rounding)."""
    return int(value + 0.5)


def compute_levels(price: float) -> tuple[int, int, int]:
    """Whole-dollar (target, trigger, invalidation) from a spot price."""
    target = _round_half_up(price * UPSIDE)
    trigger = target - TRIGGER_GAP
    invalidation = _round_half_up(price)
    # Keep the ladder ordered even for an odd quote.
    if trigger <= invalidation:
        trigger = invalidation + 1
    if target <= trigger:
        target = trigger + 1
    return target, trigger, invalidation


def build_sentence(price: float) -> str:
    """The one-line call: target, catalyst, invalidation."""
    target, trigger, invalidation = compute_levels(price)
    return (
        f"SOL closes Friday, December 11, 2026 at ${target} as the "
        f"quantum-scare discount unwinds and a break above ${trigger} "
        f"forces shorts to cover into the liquidation cluster, and "
        f"the call is dead on a daily close below ${invalidation}."
    )


def resolve_output_dir() -> str:
    """$MAKEFUN_OUTPUT_DIR, else $OUTPUT_DIR, else the temp dir."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return value
    return tempfile.gettempdir()


def main() -> int:
    price, source = resolve_price()
    sentence = build_sentence(price)

    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(sentence + "\n")

    print(f"spot ${price:.2f} ({source})")
    print(sentence)
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
