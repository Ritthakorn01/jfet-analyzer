"""CLI script for Step 5: generate and plot JFET transfer characteristic.

Example:
  python src/plot_transfer.py --idss 8 --vp -4 --vgs-start -4 --vgs-stop 0 --vgs-step 0.5
"""

from __future__ import annotations

import argparse
from pathlib import Path

from jfet_model import format_transfer_table, generate_transfer_curve


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Plot N-channel JFET transfer curve")
    parser.add_argument("--idss", type=float, required=True, help="IDSS in mA (must be > 0)")
    parser.add_argument("--vp", type=float, required=True, help="VP/VGS(off) in V (must be < 0)")
    parser.add_argument("--vgs-start", type=float, required=True, help="VGS start in V")
    parser.add_argument("--vgs-stop", type=float, required=True, help="VGS stop in V")
    parser.add_argument("--vgs-step", type=float, required=True, help="VGS step in V (> 0)")
    parser.add_argument(
        "--out",
        default="outputs/lab05/transfer_curve.png",
        help="Output PNG path (default: outputs/lab05/transfer_curve.png)",
    )
    parser.add_argument("--no-show", action="store_true", help="Do not open plot window")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    points = generate_transfer_curve(
        idss_ma=args.idss,
        vp_v=args.vp,
        vgs_start=args.vgs_start,
        vgs_stop=args.vgs_stop,
        vgs_step=args.vgs_step,
    )

    print("JFET Transfer Characteristic (N-channel, Shockley model)")
    print(f"Input: IDSS={args.idss} mA, VP={args.vp} V")
    print(f"VGS sweep: {args.vgs_start} V to {args.vgs_stop} V, step {args.vgs_step} V")
    print()
    print(format_transfer_table(points))

    # Plot only valid/cutoff numeric points
    xs = [p.vgs_v for p in points if p.id_ma is not None]
    ys = [p.id_ma for p in points if p.id_ma is not None]
    if not xs:
        print("\nNo plottable points (all points were outside model range).")
        return

    try:
        import matplotlib.pyplot as plt
    except Exception as e:
        print("\nmatplotlib is not available, skipping plot.")
        print(f"Import error: {e}")
        return

    plt.figure(figsize=(7, 4.5))
    plt.plot(xs, ys, marker="o", linewidth=1.8, label="Shockley curve (computed points)")
    plt.axhline(0, color="gray", linewidth=0.8)
    plt.axvline(args.vp, color="tab:red", linestyle="--", linewidth=1, label=f"VP = {args.vp} V")
    plt.title("N-channel JFET Transfer Characteristic")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    print(f"\nSaved plot: {out_path}")
    if not args.no_show:
        # In non-interactive environments this may be a no-op; save already done.
        try:
            plt.show()
        except Exception:
            pass


if __name__ == "__main__":
    main()
