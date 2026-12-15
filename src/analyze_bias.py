"""CLI script for Step 6: N-channel JFET self-bias Q-point analysis.

Example:
  python src/analyze_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
"""

from __future__ import annotations

import argparse

from self_bias import format_self_bias_result, solve_self_bias_bisection


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="N-channel JFET self-bias Q-point solver")
    parser.add_argument("--vdd", type=float, required=True, help="VDD in V")
    parser.add_argument("--rd", type=float, required=True, help="RD in kΩ")
    parser.add_argument("--rs", type=float, required=True, help="RS in kΩ")
    parser.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    parser.add_argument("--vp", type=float, required=True, help="VP/VGS(off) in V (negative for N-channel)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print("JFET Self-Bias Analysis (N-channel, Shockley + Bisection)")
    print(
        "Input: "
        f"VDD={args.vdd} V, RD={args.rd} kΩ, RS={args.rs} kΩ, "
        f"IDSS={args.idss} mA, VP={args.vp} V"
    )
    print("Assumptions: IG≈0, VG≈0, VGS=-ID*RS, units input/display mA,kΩ,V (internal SI)")
    print()

    result = solve_self_bias_bisection(
        vdd_v=args.vdd,
        rd_kohm=args.rd,
        rs_kohm=args.rs,
        idss_ma=args.idss,
        vp_v=args.vp,
    )
    print(format_self_bias_result(result))


if __name__ == "__main__":
    main()
