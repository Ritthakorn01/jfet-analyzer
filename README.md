# FET Analyzer (แยก Lab 05 และ Lab 06)

Repository นี้เก็บงาน **Lab 05** และ **Lab 06** (ต่อเนื่องกัน) โดยแยกเอกสาร/ผลลัพธ์ของแต่ละแลบให้ชัดเจน

## โครงสร้าง (แยก Lab ชัดเจน)
```text
jfet-analyzer/
├── app.py                         # [Lab 06] Flask web app
├── templates/
│   └── index.html                 # [Lab 06] Web UI
├── src/
│   ├── fet_analyzer.py            # [Lab 06] Engine วิเคราะห์ FET/Q-point (EE01-EE09)
│   ├── jfet_model.py              # [Lab 05] Transfer model
│   ├── plot_transfer.py           # [Lab 05] CLI พล็อต transfer curve
│   ├── self_bias.py               # [Lab 05] Self-bias solver
│   └── analyze_bias.py            # [Lab 05] CLI self-bias
├── docs/
│   ├── lab05/
│   │   ├── ideas.md               # Lab 05 Step 1-2
│   │   ├── design.md              # Lab 05 Step 3-4
│   │   └── validation.md          # Lab 05 Step 7
│   └── lab06/
│       └── notes.md               # Lab 06 notes/checklist
├── outputs/
│   └── lab05/
│       ├── transfer_curve.png
│       └── transfer_curve_idss10.png
└── README.md
```

---

## Lab 05 — JFET Project (Python CLI)
งานเดี่ยว: วิเคราะห์ N-channel JFET (Shockley + Self-bias)

### เอกสาร Lab 05
- `docs/lab05/ideas.md`
- `docs/lab05/design.md`
- `docs/lab05/validation.md`
- กราฟตัวอย่าง: `outputs/lab05/transfer_curve.png`

### วิธีรัน Lab 05
ติดตั้ง (ถ้าจำเป็น):
```bash
python -m pip install matplotlib
```

Transfer curve:
```bash
python src/plot_transfer.py --idss 8 --vp -4 --vgs-start -4 --vgs-stop 0 --vgs-step 0.5 --no-show --out outputs/lab05/transfer_curve.png
```

Self-bias Q-point:
```bash
python src/analyze_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python src/analyze_bias.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

---

## Lab 06 — FET Bias & Q-Point Analyzer (Web App)
พัฒนาต่อจาก Lab 05 เป็นเว็บวิเคราะห์ DC Q-point สำหรับ FET 3 ตระกูล

### ความสามารถ Lab 06
- รองรับ `JFET`, `d-MOSFET`, `e-MOSFET` (N-channel)
- รองรับ bias: `Fixed`, `Self`, `Voltage Divider`, `Drain-to-Gate Feedback`
- ครอบคลุมเคส `EE01–EE09`
- คำนวณ `IDQ, VGSQ, VDSQ, VG, VS, VD` + สถานะ/คำเตือน
- กราฟ `Transfer + Bias line` และ `DC Drain Load Line + Q`

### วิธีรัน Lab 06
ติดตั้ง:
```bash
python -m pip install flask matplotlib
```

รันเว็บ:
```bash
python app.py
```

เปิดเบราว์เซอร์:
```text
http://127.0.0.1:5000
```

### เคสอ้างอิง (Lab 06)
- EE02 JFET Self-Bias: `VDD=15, RD=2, RS=1, IDSS=8, VP=-4`
- EE03 JFET Voltage Divider: `VDD=15, RD=1, RS=1, IDSS=8, VP=-4, R1=400, R2=100`
- EE04 d-MOSFET Fixed: `VDD=15, RD=0.5, RS=0, IDSS=8, VP=-4, VG=+1`
- EE06 d-MOSFET Voltage Divider: `VDD=15, RD=0.5, RS=0.2, IDSS=8, VP=-4, R1=400, R2=100`
- EE07 e-MOSFET Fixed: `VDD=15, RD=2, RS=0, VT=2, K=1, VG=+4`
- EE08 e-MOSFET Divider: `VDD=15, RD=2, RS=0.5, VT=2, K=0.5, R1=200, R2=100`
- EE09 e-MOSFET Drain Feedback: `VDD=12, RD=2, RS=0, VT=2, K=1`

## หมายเหตุทางวิศวกรรม
- JFET/d-MOSFET: `ID = IDSS*(1-VGS/VP)^2`
- e-MOSFET: `ID = K*(VGS-VT)^2` เมื่อ `VGS > VT` (ถ้าไม่ถึงเป็น Cutoff)
- ตรวจ physical root และ operating region ก่อนยืนยันผล Q-point
