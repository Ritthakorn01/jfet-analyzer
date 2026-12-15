"""Self-bias DC analysis for N-channel JFET.

Units contract:
- User input/output: IDSS (mA), VP (V), VDD (V), RD (kΩ), RS (kΩ)
- Internal calculation: SI (A, V, Ω)
"""

from __future__ import annotations

from dataclasses import dataclass

from jfet_model import validate_jfet_params


@dataclass
class SelfBiasResult:
    idq_ma: float
    vgsq_v: float
    vs_v: float
    vd_v: float
    vds_v: float
    status: str
    note: str = ""


def validate_bias_params(vdd_v: float, rd_kohm: float, rs_kohm: float) -> None:
    if vdd_v <= 0:
        raise ValueError(f"Invalid input: VDD must be > 0 V (got {vdd_v})")
    if rd_kohm < 0:
        raise ValueError(f"Invalid input: RD must be >= 0 kΩ (got {rd_kohm})")
    if rs_kohm <= 0:
        raise ValueError(f"Invalid input: RS must be > 0 kΩ (got {rs_kohm})")


def _shockley_id_a(idss_a: float, vp_v: float, vgs_v: float) -> float:
    """Shockley equation in SI (A, V). Assumes VP <= VGS <= 0."""
    return idss_a * (1 - (vgs_v / vp_v)) ** 2


def solve_self_bias_bisection(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
    tol_v: float = 1e-9,
    max_iter: int = 200,
) -> SelfBiasResult:
    """Solve N-channel JFET self-bias Q-point using bisection.

    Equations:
      VGS = -ID * RS
      ID  = IDSS * (1 - VGS/VP)^2   (Shockley, valid when VP <= VGS <= 0)

    We solve f(VGS) = ID_shockley(VGS) - (-VGS/RS_equiv) = 0 in [VP, 0].
    Internal math is done in SI (A, V, Ω).
    """
    validate_jfet_params(idss_ma, vp_v)
    validate_bias_params(vdd_v, rd_kohm, rs_kohm)

    # Convert to SI for internal calculation
    idss_a = idss_ma / 1000.0
    rd_ohm = rd_kohm * 1000.0
    rs_ohm = rs_kohm * 1000.0

    def f(vgs_v: float) -> float:
        # f(VGS) = ID_shockley(VGS) - ID_from_bias_line(VGS)
        # bias line: VGS = -ID*RS => ID = -VGS/RS
        return _shockley_id_a(idss_a, vp_v, vgs_v) - (-vgs_v / rs_ohm)

    lo = vp_v
    hi = 0.0
    f_lo = f(lo)
    f_hi = f(hi)

    # Check sign change; for normal self-bias this should hold.
    if f_lo == 0:
        vgsq = lo
    elif f_hi == 0:
        vgsq = hi
    elif f_lo * f_hi > 0:
        return SelfBiasResult(
            idq_ma=float("nan"),
            vgsq_v=float("nan"),
            vs_v=float("nan"),
            vd_v=float("nan"),
            vds_v=float("nan"),
            status="No physical root",
            note="No sign change in [VP, 0]; cannot find a valid self-bias root in model range",
        )
    else:
        vgsq = lo
        for _ in range(max_iter):
            mid = (lo + hi) / 2.0
            f_mid = f(mid)
            if abs(f_mid) < 1e-12 or (hi - lo) / 2 < tol_v:
                vgsq = mid
                break
            if f_lo * f_mid < 0:
                hi = mid
            else:
                lo = mid
                f_lo = f_mid
            vgsq = (lo + hi) / 2.0

    # Physical range check (must hold)
    if not (vp_v <= vgsq <= 0):
        return SelfBiasResult(
            idq_ma=float("nan"),
            vgsq_v=vgsq,
            vs_v=float("nan"),
            vd_v=float("nan"),
            vds_v=float("nan"),
            status="No physical root",
            note="Bisection result is outside physical range VP <= VGS <= 0",
        )

    idq_a = _shockley_id_a(idss_a, vp_v, vgsq)
    vs_v = idq_a * rs_ohm
    vd_v = vdd_v - idq_a * rd_ohm
    vds_v = vd_v - vs_v  # same as VDD - ID*(RD+RS)

    # Saturation/model validity check for N-channel JFET
    saturation_limit = vgsq - vp_v  # VDS must be >= VGS - VP
    if vds_v < saturation_limit:
        status = "Warning (Model not applicable)"
        note = (
            f"VDS={vds_v:.6g} V < VGS-VP={saturation_limit:.6g} V; "
            "not in saturation region, Shockley Q-point is not reliable"
        )
    else:
        status = "Valid"
        note = f"Saturation check passed: VDS >= VGS-VP ({saturation_limit:.6g} V)"

    return SelfBiasResult(
        idq_ma=round(idq_a * 1000.0, 6),
        vgsq_v=round(vgsq, 6),
        vs_v=round(vs_v, 6),
        vd_v=round(vd_v, 6),
        vds_v=round(vds_v, 6),
        status=status,
        note=note,
    )


def format_self_bias_result(r: SelfBiasResult) -> str:
    return "\n".join([
        f"IDQ  = {r.idq_ma:.6g} mA",
        f"VGSQ = {r.vgsq_v:.6g} V",
        f"VS   = {r.vs_v:.6g} V",
        f"VD   = {r.vd_v:.6g} V",
        f"VDSQ = {r.vds_v:.6g} V",
        f"Status: {r.status}",
        f"Note: {r.note}",
    ])
