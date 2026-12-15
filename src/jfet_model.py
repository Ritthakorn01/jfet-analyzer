"""JFET transfer characteristic model (N-channel, Shockley equation).

Units contract:
- User input/output: IDSS in mA, VP in V, VGS in V, ID in mA
- Internal calculation: SI (A, V)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class TransferPoint:
    vgs_v: float
    id_ma: float | None
    status: str
    note: str = ""


def validate_jfet_params(idss_ma: float, vp_v: float) -> None:
    """Validate JFET parameters. Raises ValueError on invalid input."""
    if idss_ma <= 0:
        raise ValueError(f"Invalid input: IDSS must be > 0 mA (got {idss_ma})")
    if vp_v >= 0:
        raise ValueError(
            f"Invalid input: VP must be < 0 V for N-channel JFET (got {vp_v})"
        )


def validate_sweep(vgs_start: float, vgs_stop: float, vgs_step: float) -> None:
    """Validate user-defined VGS sweep settings."""
    if vgs_step <= 0:
        raise ValueError(f"Invalid input: VGS step must be > 0 V (got {vgs_step})")
    if vgs_start > vgs_stop:
        raise ValueError(
            f"Invalid input: VGS start must be <= VGS stop (got {vgs_start}..{vgs_stop})"
        )


def _frange(start: float, stop: float, step: float) -> List[float]:
    """Generate float range inclusive of stop when it lands on a step."""
    values: List[float] = []
    x = start
    # Guard for floating point accumulation by using index-based generation.
    n = int(round((stop - start) / step))
    if n < 0:
        return values
    for i in range(n + 1):
        values.append(round(start + i * step, 10))
    # Include stop if slightly missed due to rounding and within one step.
    if values and values[-1] < stop and (stop - values[-1]) <= step + 1e-9:
        values.append(round(stop, 10))
    return values


def shockley_id_ma(idss_ma: float, vp_v: float, vgs_v: float) -> TransferPoint:
    """Calculate drain current using Shockley equation.

    Shockley: ID = IDSS * (1 - VGS/VP)^2, valid for VP <= VGS <= 0.
    Internal calculation uses SI (A, V), then converts back to mA for output.
    """
    # Model limit checks
    if vgs_v > 0:
        return TransferPoint(
            vgs_v=vgs_v,
            id_ma=None,
            status="Invalid/Out of model range",
            note="VGS > 0 is outside this lab's N-channel Shockley model scope",
        )
    if vgs_v < vp_v:
        # Cutoff region: current is approximately zero.
        return TransferPoint(
            vgs_v=vgs_v,
            id_ma=0.0,
            status="Cutoff",
            note="VGS <= VP, ID approximated as 0 mA",
        )

    # Internal SI calculation
    idss_a = idss_ma / 1000.0
    id_a = idss_a * (1 - (vgs_v / vp_v)) ** 2
    id_ma = id_a * 1000.0
    return TransferPoint(vgs_v=vgs_v, id_ma=round(id_ma, 6), status="Valid")


def generate_transfer_curve(
    idss_ma: float,
    vp_v: float,
    vgs_start: float,
    vgs_stop: float,
    vgs_step: float,
) -> List[TransferPoint]:
    """Generate transfer curve points over a user-defined VGS range."""
    validate_jfet_params(idss_ma, vp_v)
    validate_sweep(vgs_start, vgs_stop, vgs_step)

    points: List[TransferPoint] = []
    for vgs_v in _frange(vgs_start, vgs_stop, vgs_step):
        points.append(shockley_id_ma(idss_ma, vp_v, vgs_v))
    return points


def format_transfer_table(points: List[TransferPoint]) -> str:
    """Format transfer points as a plain-text table."""
    lines = ["VGS (V)      ID (mA)      Status                          Note"]
    lines.append("-" * 88)
    for p in points:
        id_text = "-" if p.id_ma is None else f"{p.id_ma:.6g}"
        lines.append(f"{p.vgs_v:>7.4g}      {id_text:>10}   {p.status:<30} {p.note}")
    return "\n".join(lines)
