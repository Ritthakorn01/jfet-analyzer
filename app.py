from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from src.fet_analyzer import EE_CASES, analyze

app = Flask(__name__)


DEFAULTS = {
    "EE01": {"case_id":"EE01","device":"jfet","bias_method":"fixed","vdd_v":16,"rd_kohm":2,"rs_kohm":0,"rg_kohm":1000,"vg_v":-2,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
    "EE02": {"case_id":"EE02","device":"jfet","bias_method":"self","vdd_v":15,"rd_kohm":2,"rs_kohm":1,"rg_kohm":1000,"vg_v":0,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
    "EE03": {"case_id":"EE03","device":"jfet","bias_method":"voltage_divider","vdd_v":15,"rd_kohm":1,"rs_kohm":1,"rg_kohm":1000,"vg_v":0,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
    "EE04": {"case_id":"EE04","device":"dmosfet","bias_method":"fixed","vdd_v":15,"rd_kohm":0.5,"rs_kohm":0,"rg_kohm":1000,"vg_v":1,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
    "EE05": {"case_id":"EE05","device":"dmosfet","bias_method":"self","vdd_v":15,"rd_kohm":2,"rs_kohm":1,"rg_kohm":1000,"vg_v":0,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
    "EE06": {"case_id":"EE06","device":"dmosfet","bias_method":"voltage_divider","vdd_v":15,"rd_kohm":0.5,"rs_kohm":0.2,"rg_kohm":1000,"vg_v":0,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
    "EE07": {"case_id":"EE07","device":"emosfet","bias_method":"fixed","vdd_v":15,"rd_kohm":2,"rs_kohm":0,"rg_kohm":1000,"vg_v":4,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
    "EE08": {"case_id":"EE08","device":"emosfet","bias_method":"voltage_divider","vdd_v":15,"rd_kohm":2,"rs_kohm":0.5,"rg_kohm":1000,"vg_v":0,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":0.5,"r1_kohm":200,"r2_kohm":100},
    "EE09": {"case_id":"EE09","device":"emosfet","bias_method":"feedback_drain_gate","vdd_v":12,"rd_kohm":2,"rs_kohm":0,"rg_kohm":1000,"vg_v":0,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_mav2":1,"r1_kohm":400,"r2_kohm":100},
}


@app.get("/")
def index():
    return render_template("index.html", defaults=DEFAULTS, ee_cases=EE_CASES)


@app.post("/api/analyze")
def api_analyze():
    data = request.get_json(force=True) or {}
    # Convert numeric strings
    cleaned = {}
    for k, v in data.items():
        if k in ("case_id", "device", "bias_method"):
            cleaned[k] = v
        else:
            try:
                cleaned[k] = float(v)
            except Exception:
                cleaned[k] = v
    result = analyze(cleaned)
    return jsonify(result.to_dict())


if __name__ == "__main__":
    app.run(debug=True)
