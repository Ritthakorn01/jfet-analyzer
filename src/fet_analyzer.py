"""General FET DC bias analyzer for Lab 06.

Supports N-channel JFET, D-MOSFET, E-MOSFET with bias methods:
fixed, self, voltage_divider, feedback_drain_gate.

Input/output units:
- IDSS, ID: mA
- V, VGS, VDS, VDD, VT, VP: V
- R: kOhm
- K: mA/V^2
Internal calculations use SI (A, V, Ohm, A/V^2).
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from math import isfinite
from typing import Dict, List, Optional


DEVICES = ["jfet", "dmosfet", "emosfet"]
BIAS_METHODS = ["fixed", "self", "voltage_divider", "feedback_drain_gate"]

# EE case mapping (for UI/reference)
EE_CASES = {
    "EE01": {"device": "jfet", "bias": "fixed"},
    "EE02": {"device": "jfet", "bias": "self"},
    "EE03": {"device": "jfet", "bias": "voltage_divider"},
    "EE04": {"device": "dmosfet", "bias": "fixed"},
    "EE05": {"device": "dmosfet", "bias": "self"},
    "EE06": {"device": "dmosfet", "bias": "voltage_divider"},
    "EE07": {"device": "emosfet", "bias": "fixed"},
    "EE08": {"device": "emosfet", "bias": "voltage_divider"},
    "EE09": {"device": "emosfet", "bias": "feedback_drain_gate"},
}


def _f(v: float) -> float:
    return float(round(v, 6))


@dataclass
class AnalysisResult:
    ok: bool
    device: str
    bias_method: str
    case_id: str = ""
    idq_ma: Optional[float] = None
    vgsq_v: Optional[float] = None
    vdsq_v: Optional[float] = None
    vg_v: Optional[float] = None
    vs_v: Optional[float] = None
    vd_v: Optional[float] = None
    status: str = ""
    message: str = ""
    warnings: List[str] = None
    equations: List[str] = None
    transfer_curve: List[Dict[str, float]] = None
    bias_line: List[Dict[str, float]] = None
    load_line: List[Dict[str, float]] = None
    q_transfer: Optional[Dict[str, float]] = None
    q_load: Optional[Dict[str, float]] = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d["warnings"] = self.warnings or []
        d["equations"] = self.equations or []
        d["transfer_curve"] = self.transfer_curve or []
        d["bias_line"] = self.bias_line or []
        d["load_line"] = self.load_line or []
        return d


def _err(device: str, bias: str, case_id: str, msg: str) -> AnalysisResult:
    return AnalysisResult(ok=False, device=device, bias_method=bias, case_id=case_id, status="Input Invalid", message=msg, warnings=[msg])


def _validate_common(vdd: float, rd: float, rs: float) -> Optional[str]:
    if not isfinite(vdd) or vdd <= 0:
        return "VDD must be > 0 V"
    if not isfinite(rd) or rd < 0:
        return "RD must be >= 0 kOhm"
    if not isfinite(rs) or rs < 0:
        return "RS must be >= 0 kOhm"
    return None


def _validate_shockley(idss_ma: float, vp_v: float) -> Optional[str]:
    if not isfinite(idss_ma) or idss_ma <= 0:
        return "IDSS must be > 0 mA"
    if not isfinite(vp_v) or vp_v >= 0:
        return "VP (VGS(off)) must be < 0 V for N-channel JFET/d-MOSFET"
    return None


def _validate_emos(vt_v: float, k_mav2: float) -> Optional[str]:
    if not isfinite(vt_v) or vt_v <= 0:
        return "VT must be > 0 V for N-channel enhancement MOSFET"
    if not isfinite(k_mav2) or k_mav2 <= 0:
        return "K must be > 0 mA/V^2"
    return None


def _id_shockley_ma(vgs: float, idss_ma: float, vp_v: float) -> float:
    # Assumes in valid region VP <= VGS (and for JFET also <=0 ideally)
    return idss_ma * (1.0 - (vgs / vp_v)) ** 2


def _id_square_ma(vgs: float, vt_v: float, k_mav2: float) -> float:
    if vgs <= vt_v:
        return 0.0
    return k_mav2 * (vgs - vt_v) ** 2


def _bisection(f, lo: float, hi: float, tol: float = 1e-9, max_iter: int = 300) -> Optional[float]:
    flo = f(lo)
    fhi = f(hi)
    if not (isfinite(flo) and isfinite(fhi)):
        return None
    if abs(flo) < tol:
        return lo
    if abs(fhi) < tol:
        return hi
    if flo * fhi > 0:
        return None
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        fmid = f(mid)
        if not isfinite(fmid):
            return None
        if abs(fmid) < 1e-10 or (hi - lo) / 2 < tol:
            return mid
        if flo * fmid < 0:
            hi = mid
            fhi = fmid
        else:
            lo = mid
            flo = fmid
    return (lo + hi) / 2.0


def _vg_divider(vdd: float, r1: float, r2: float) -> Optional[float]:
    if r1 + r2 == 0:
        return None
    return vdd * r2 / (r1 + r2)


def _build_transfer_curve(device: str, params: dict, vgs_min: float, vgs_max: float, n: int = 160) -> List[Dict[str, float]]:
    pts = []
    if n < 2:
        n = 2
    step = (vgs_max - vgs_min) / (n - 1)
    for i in range(n):
        vgs = vgs_min + i * step
        if device in ("jfet", "dmosfet"):
            idss = params["idss_ma"]
            vp = params["vp_v"]
            if device == "jfet" and vgs > 0:
                # JFET reverse-biased gate: do not use shockley beyond 0 for this lab model
                idm = None
            elif vgs < vp:
                idm = 0.0
            else:
                idm = _id_shockley_ma(vgs, idss, vp)
        else:
            vt = params["vt_v"]
            k = params["k_mav2"]
            if vgs <= vt:
                idm = 0.0
            else:
                idm = _id_square_ma(vgs, vt, k)
        if idm is not None and isfinite(idm):
            pts.append({"vgs": _f(vgs), "id": _f(max(idm, 0.0))})
    return pts


def _build_bias_line(bias: str, params: dict, vgs_min: float, vgs_max: float, n: int = 80) -> List[Dict[str, float]]:
    pts = []
    rs = params.get("rs_kohm", 0.0)
    rd = params.get("rd_kohm", 0.0)
    vdd = params.get("vdd_v", 0.0)
    vg = params.get("vg_v", 0.0)
    if n < 2:
        n = 2
    step = (vgs_max - vgs_min) / (n - 1)

    def id_for_vgs(vgs: float) -> Optional[float]:
        if bias == "fixed":
            return None  # vertical line handled separately
        if bias in ("self", "voltage_divider"):
            if rs == 0:
                return None
            # VGS = VG - ID*RS => ID = (VG - VGS)/RS
            return (vg - vgs) / rs
        if bias == "feedback_drain_gate":
            if rd == 0:
                return None
            # VGS = VDD - ID*RD => ID = (VDD - VGS)/RD
            return (vdd - vgs) / rd
        return None

    if bias == "fixed":
        # vertical line at vgs = vg, sample IDs across visible range later; caller will set y range
        # We'll return two points with sentinel IDs; UI will draw vertical line.
        return [{"vgs": _f(vg), "id": -1.0}, {"vgs": _f(vg), "id": -1.0}]

    for i in range(n):
        vgs = vgs_min + i * step
        idm = id_for_vgs(vgs)
        if idm is None or not isfinite(idm):
            continue
        # keep line even if negative for plotting context? better clamp to visible but keep a bit
        pts.append({"vgs": _f(vgs), "id": _f(idm)})
    return pts


def _build_load_line(vdd: float, rd: float, rs: float, n: int = 60) -> List[Dict[str, float]]:
    # VDS = VDD - ID*(RD+RS) => ID = (VDD - VDS)/(RD+RS)
    rtot = rd + rs
    pts = []
    if rtot <= 0:
        # vertical/degenerate load line at VDS=VDD
        return [{"vds": _f(vdd), "id": 0.0}, {"vds": _f(vdd), "id": _f(vdd)}]
    id_max = vdd / rtot
    for i in range(n):
        vds = vdd * i / (n - 1)
        idm = (vdd - vds) / rtot
        pts.append({"vds": _f(vds), "id": _f(max(idm, 0.0))})
    # ensure endpoints
    if not pts:
        pts = [{"vds": 0.0, "id": _f(id_max)}, {"vds": _f(vdd), "id": 0.0}]
    return pts


def _required(params: dict, keys: List[str]) -> Optional[str]:
    for k in keys:
        if k not in params or params[k] is None:
            return f"Missing required parameter: {k}"
        try:
            float(params[k])
        except Exception:
            return f"Invalid numeric parameter: {k}"
    return None


def analyze(params: dict) -> AnalysisResult:
    """Analyze one FET bias case.

    params keys (depending on case):
      case_id, device, bias_method, vdd_v, rd_kohm, rs_kohm, r1_kohm, r2_kohm,
      rg_kohm, vg_v, vgg_v, idss_ma, vp_v, vt_v, k_mav2
    """
    case_id = str(params.get("case_id", "")).upper().strip()
    device = str(params.get("device", "")).lower().strip()
    bias = str(params.get("bias_method", "")).lower().strip()

    # Allow case_id to fill device/bias
    if case_id in EE_CASES:
        device = device or EE_CASES[case_id]["device"]
        bias = bias or EE_CASES[case_id]["bias"]

    if device not in DEVICES:
        return _err(device, bias, case_id, f"Unsupported device '{device}'. Use: {', '.join(DEVICES)}")
    if bias not in BIAS_METHODS:
        return _err(device, bias, case_id, f"Unsupported bias method '{bias}'. Use: {', '.join(BIAS_METHODS)}")

    # Required common params
    req = ["vdd_v", "rd_kohm", "rs_kohm"]
    if device in ("jfet", "dmosfet"):
        req += ["idss_ma", "vp_v"]
    else:
        req += ["vt_v", "k_mav2"]

    if bias == "fixed":
        # accept vg_v or vgg_v
        if params.get("vg_v") is None and params.get("vgg_v") is not None:
            params = {**params, "vg_v": params.get("vgg_v")}
        req += ["vg_v"]
    elif bias == "voltage_divider":
        req += ["r1_kohm", "r2_kohm"]
    elif bias == "feedback_drain_gate":
        # no extra required except common
        pass
    elif bias == "self":
        pass

    miss = _required(params, req)
    if miss:
        return _err(device, bias, case_id, miss)

    vdd = float(params["vdd_v"])
    rd = float(params["rd_kohm"])
    rs = float(params["rs_kohm"])
    rg = float(params.get("rg_kohm", 1000.0) or 1000.0)
    r1 = float(params.get("r1_kohm", 0.0) or 0.0)
    r2 = float(params.get("r2_kohm", 0.0) or 0.0)
    vg_input = float(params.get("vg_v", 0.0) or 0.0)

    msg = _validate_common(vdd, rd, rs)
    if msg:
        return _err(device, bias, case_id, msg)
    if rg < 0 or not isfinite(rg):
        return _err(device, bias, case_id, "RG must be >= 0 kOhm")
    if bias == "voltage_divider":
        if r1 <= 0 or r2 <= 0 or not isfinite(r1) or not isfinite(r2):
            return _err(device, bias, case_id, "R1 and R2 must be > 0 kOhm for voltage divider bias")
        vg = _vg_divider(vdd, r1, r2)
        if vg is None:
            return _err(device, bias, case_id, "Invalid voltage divider (R1+R2 must not be 0)")
    elif bias == "fixed":
        vg = vg_input
    elif bias == "self":
        vg = 0.0
    else:  # feedback_drain_gate
        vg = None  # determined by VD

    if device in ("jfet", "dmosfet"):
        idss = float(params["idss_ma"])
        vp = float(params["vp_v"])
        msg = _validate_shockley(idss, vp)
        if msg:
            return _err(device, bias, case_id, msg)
        vt = None
        k = None
    else:
        vt = float(params["vt_v"])
        k = float(params["k_mav2"])
        msg = _validate_emos(vt, k)
        if msg:
            return _err(device, bias, case_id, msg)
        idss = None
        vp = None

    warnings: List[str] = []
    equations: List[str] = []

    # Device equation string
    if device in ("jfet", "dmosfet"):
        equations.append(f"Device: ID = IDSS*(1 - VGS/VP)^2, IDSS={idss} mA, VP={vp} V")
    else:
        equations.append(f"Device: ID = K*(VGS - VT)^2 (for VGS>VT), K={k} mA/V^2, VT={vt} V")

    # Bias equation / solve
    idq = None
    vgsq = None

    def dev_id(vgs: float) -> float:
        if device in ("jfet", "dmosfet"):
            if vgs < vp:
                return 0.0
            # JFET: VGS > 0 not allowed in this model
            if device == "jfet" and vgs > 0:
                return float('nan')
            return _id_shockley_ma(vgs, idss, vp)
        else:
            return _id_square_ma(vgs, vt, k)

    if bias == "fixed":
        vgsq = vg - 0.0 * rs  # source grounded assumption unless RS given (general form)
        # More general: VGS = VG - ID*RS, but fixed means VG fixed; still depends on ID if RS>0
        if rs == 0:
            idq = dev_id(vgsq)
            equations.append(f"Bias (fixed): VGS = VG = {vg} V")
        else:
            # solve VGS = VG - ID(VGS)*RS
            equations.append(f"Bias (fixed with RS): VGS = VG - ID*RS = {vg} - ID*{rs}")
            if device in ("jfet", "dmosfet"):
                lo, hi = vp, (0.0 if device == "jfet" else max(0.0, abs(vp)))
                # extend hi a bit for dmos
                if device == "dmosfet":
                    hi = max(hi, vg)
            else:
                lo, hi = -vdd, max(vdd, vg, vt + 10)
            def ffix(x):
                idx = dev_id(x)
                return idx - (vg - x) / rs
            # choose search range
            if device == "emosfet":
                lo2, hi2 = min(-1.0, vt - 5), max(vg, vt + 10, vdd)
            elif device == "jfet":
                lo2, hi2 = vp, 0.0
            else:
                lo2, hi2 = vp, max(1.0, abs(vp) + 2.0, vg)
            vgsq = _bisection(ffix, lo2, hi2)
            if vgsq is None:
                # try to detect cutoff
                vgs_try = vg
                id_try = dev_id(vgs_try)
                if device == "emosfet" and vgs_try <= vt:
                    vgsq = vgs_try
                    idq = 0.0
                else:
                    return AnalysisResult(False, device, bias, case_id, status="No physical root", message="No valid VGS root found for fixed bias with RS.", warnings=["No physical root found"], equations=equations)
            if idq is None:
                idq = dev_id(vgsq)
    elif bias == "self":
        # VG=0, VGS = -ID*RS
        equations.append("Bias (self): VG=0 V, VGS = -ID*RS")
        if rs <= 0:
            return _err(device, bias, case_id, "RS must be > 0 kOhm for self-bias")
        if device in ("jfet", "dmosfet"):
            lo2, hi2 = vp, 0.0
        else:
            # not typical, but handle
            lo2, hi2 = -vdd, 0.0
        def fself(x):
            idx = dev_id(x)
            return idx - (-x) / rs
        vgsq = _bisection(fself, lo2, hi2)
        if vgsq is None:
            # cutoff check
            if device == "emosfet":
                # self-bias gives VGS negative, so eMOS will be cutoff
                vgsq = 0.0
                idq = 0.0
            else:
                return AnalysisResult(False, device, bias, case_id, status="No physical root", message="No valid root found for self-bias in model range.", warnings=["No physical root found"], equations=equations)
        if idq is None:
            idq = dev_id(vgsq)
    elif bias == "voltage_divider":
        equations.append(f"Bias (voltage divider): VG = VDD*R2/(R1+R2) = {vdd}*{r2}/({r1}+{r2}) = {_f(vg)} V")
        equations.append("VGS = VG - ID*RS")
        if device == "jfet":
            lo2, hi2 = vp, 0.0
        elif device == "dmosfet":
            lo2, hi2 = vp, max(1.0, abs(vp) + 1.0, vg + 1.0)
        else:
            lo2, hi2 = min(-1.0, vt - 5), max(vg, vt + 10, vdd)
        def fdiv(x):
            idx = dev_id(x)
            if rs == 0:
                return x - vg
            return idx - (vg - x) / rs
        if rs == 0:
            vgsq = vg
            idq = dev_id(vgsq)
        else:
            vgsq = _bisection(fdiv, lo2, hi2)
            if vgsq is None:
                # check cutoff for eMOS
                if device == "emosfet" and vg <= vt:
                    vgsq = vg
                    idq = 0.0
                else:
                    return AnalysisResult(False, device, bias, case_id, status="No physical root", message="No valid Q-point root found for voltage-divider bias in search range.", warnings=["No physical root found"], equations=equations)
            if idq is None:
                idq = dev_id(vgsq)
    elif bias == "feedback_drain_gate":
        # drain-to-gate feedback, source grounded: VGS = VD = VDD - ID*RD
        equations.append("Bias (drain-to-gate feedback): IG≈0 => VG=VD, VS=0 => VGS = VDD - ID*RD")
        if rd <= 0:
            return _err(device, bias, case_id, "RD must be > 0 kOhm for drain-feedback bias")
        if device in ("jfet", "dmosfet"):
            lo2, hi2 = vp, max(vdd, abs(vp) + vdd)
        else:
            lo2, hi2 = min(-1.0, vt - 5), vdd
        def ffb(x):
            idx = dev_id(x)
            return idx - (vdd - x) / rd
        vgsq = _bisection(ffb, lo2, hi2)
        if vgsq is None:
            if device == "emosfet":
                # maybe cutoff
                vgs_try = vdd  # would mean ID=0
                if vgs_try <= vt:
                    vgsq = vgs_try
                    idq = 0.0
                else:
                    return AnalysisResult(False, device, bias, case_id, status="No physical root", message="No valid root found for drain-feedback bias.", warnings=["No physical root found"], equations=equations)
            else:
                return AnalysisResult(False, device, bias, case_id, status="No physical root", message="No valid root found for drain-feedback bias.", warnings=["No physical root found"], equations=equations)
        if idq is None:
            idq = dev_id(vgsq)

    if vgsq is None or idq is None or not isfinite(vgsq) or not isfinite(idq):
        return AnalysisResult(False, device, bias, case_id, status="No physical root", message="Could not compute a finite Q-point.", warnings=["No finite physical root"], equations=equations)

    # Node voltages
    vs = idq * rs
    vd = vdd - idq * rd
    if bias == "voltage_divider":
        vg_node = vg
    elif bias == "fixed":
        vg_node = vg
    elif bias == "self":
        vg_node = 0.0
    else:  # feedback
        vg_node = vd  # VG ~ VD
    vds = vd - vs

    # Status / validity checks
    status = "Valid"
    result_warnings: List[str] = []

    # Device-specific model checks
    if device == "jfet":
        if vgsq > 0:
            status = "Input/Model Invalid"
            result_warnings.append("JFET N-channel: VGS > 0 is not valid for this reverse-biased gate Shockley model.")
        elif vgsq < vp:
            # cutoff
            if abs(idq) < 1e-6:
                status = "Cutoff"
                result_warnings.append("VGS <= VP: JFET is in cutoff (ID ~ 0).")
            else:
                status = "Model Invalid"
                result_warnings.append("VGS < VP but ID is non-zero; outside valid Shockley region.")
        else:
            # saturation check
            if vds < (vgsq - vp):
                status = "Warning (Region not satisfied)"
                result_warnings.append(f"Saturation condition failed: VDS ({_f(vds)} V) < VGS-VP ({_f(vgsq-vp)} V). Q-point not reliable for Shockley saturation model.")
    elif device == "dmosfet":
        if vgsq < vp:
            status = "Cutoff"
            result_warnings.append("VGS < VP: depletion MOSFET is in cutoff (ID ~ 0).")
        else:
            # dmos can have VGS > 0 (enhancement mode) - allowed
            if vds < (vgsq - vp):
                status = "Warning (Region not satisfied)"
                result_warnings.append(f"Saturation condition failed: VDS ({_f(vds)} V) < VGS-VP ({_f(vgsq-vp)} V). Q-point not reliable for Shockley saturation model.")
            if vgsq > 0:
                result_warnings.append("Note: d-MOSFET operating with VGS > 0 (depletion-mode device in enhancement region) is allowed by model.")
    else:  # emosfet
        if vgsq <= vt:
            status = "Cutoff"
            result_warnings.append(f"VGS ({_f(vgsq)} V) <= VT ({_f(vt)} V): E-MOSFET is OFF (cutoff), ID ~ 0.")
            idq = 0.0
            vs = idq * rs
            vd = vdd - idq * rd
            vds = vd - vs
            if bias == "feedback_drain_gate":
                vg_node = vd
        else:
            if vds < (vgsq - vt):
                status = "Warning (Region not satisfied)"
                result_warnings.append(f"Saturation condition failed: VDS ({_f(vds)} V) < VGS-VT ({_f(vgsq-vt)} V). Q-point not reliable for square-law saturation model.")

    # Physical sanity
    if idq < -1e-6:
        status = "No physical root"
        result_warnings.append("Computed ID is negative; not a physical operating point.")
    if vds < -1e-6 and status == "Valid":
        status = "Warning (Region not satisfied)"
        result_warnings.append("VDS is negative; check bias/resistor values.")

    # Build graph data
    if device in ("jfet", "dmosfet"):
        vgs_min = min(vp - 0.5, vgsq - 1.0, -abs(vp) - 1)
        vgs_max = max(0.5, vgsq + 1.0, abs(vp) * 0.25)
        if device == "jfet":
            vgs_max = max(0.5, min(vgs_max, 1.0))  # show a bit past 0 but curve stops at 0
        else:
            vgs_max = max(1.5, abs(vp) * 0.8, vgsq + 1.0)
        curve_params = {"idss_ma": idss, "vp_v": vp}
    else:
        vgs_min = min(0.0, vt - 1.0, vgsq - 1.0)
        vgs_max = max(vt + 5.0, vgsq + 2.0, vdd)
        curve_params = {"vt_v": vt, "k_mav2": k}

    transfer_curve = _build_transfer_curve(device, curve_params, vgs_min, vgs_max)
    bias_params = {"rs_kohm": rs, "rd_kohm": rd, "vdd_v": vdd, "vg_v": vg if vg is not None else vg_node}
    bias_line = _build_bias_line(bias, bias_params, vgs_min, vgs_max)
    load_line = _build_load_line(vdd, rd, rs)

    # For fixed bias, provide vertical line y-range based on transfer curve
    if bias == "fixed":
        max_id = max([p["id"] for p in transfer_curve] + [idq if idq is not None else 0, 1.0])
        bias_line = [{"vgs": _f(vgsq), "id": 0.0}, {"vgs": _f(vgsq), "id": _f(max_id * 1.05)}]

    # clamp bias line to visible positive IDs for nicer plot
    bias_line = [p for p in bias_line if p["id"] >= -0.5 and p["id"] <= max([pt["id"] for pt in transfer_curve] + [idq, 1.0]) * 1.5]

    q_transfer = {"vgs": _f(vgsq), "id": _f(idq)}
    q_load = {"vds": _f(vds), "id": _f(idq)}

    return AnalysisResult(
        ok=(status in ("Valid", "Cutoff", "Warning (Region not satisfied)")),
        device=device,
        bias_method=bias,
        case_id=case_id,
        idq_ma=_f(idq),
        vgsq_v=_f(vgsq),
        vdsq_v=_f(vds),
        vg_v=_f(vg_node),
        vs_v=_f(vs),
        vd_v=_f(vd),
        status=status,
        message="; ".join(result_warnings) if result_warnings else "Q-point computed successfully.",
        warnings=result_warnings,
        equations=equations,
        transfer_curve=transfer_curve,
        bias_line=bias_line,
        load_line=load_line,
        q_transfer=q_transfer,
        q_load=q_load,
    )
