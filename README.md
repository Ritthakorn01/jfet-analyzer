# FET Analyzer (Lab 5 + Lab 06)

โปรเจกต์นี้พัฒนาต่อจาก Lab 5 (JFET) เป็น **Lab 06: FET Bias & Q-Point Analyzer**  
รองรับ N-channel **JFET / d-MOSFET / e-MOSFET** และวงจรไบอัส **EE01–EE09** พร้อม Web UI สำหรับคำนวณ Q-point และแสดงกราฟ

## ความสามารถ (Lab 06)
- เลือกชนิด FET: `JFET`, `d-MOSFET`, `e-MOSFET`
- เลือกวงจรไบอัส: `Fixed`, `Self`, `Voltage Divider`, `Drain-to-Gate Feedback`
- รองรับเคสอ้างอิง `EE01–EE09`
- คำนวณ `IDQ, VGSQ, VDSQ, VG, VS, VD` พร้อมสถานะ (`Valid/Cutoff/Warning/...`)
- กราฟ: `Transfer Characteristic + Bias Line` และ `DC Drain Load Line + Q-point`
- ปรับพารามิเตอร์แล้วคำนวณใหม่ได้ทันที (ผลอิง input ปัจจุบัน)

## โครงสร้างโปรเจกต์
```text
jfet-analyzer/
├── app.py                 # Flask web app (Lab 06)
├── templates/
│   └── index.html         # Web UI
├── src/
│   ├── fet_analyzer.py    # Engine คำนวณ FET bias/Q-point (EE01-EE09)
│   ├── jfet_model.py      # Lab 5 transfer model
│   ├── plot_transfer.py   # Lab 5 CLI transfer
│   ├── self_bias.py       # Lab 5 self-bias solver
│   └── analyze_bias.py    # Lab 5 CLI self-bias
├── docs/
│   ├── ideas.md
│   ├── design.md
│   └── validation.md
├── outputs/
│   └── transfer_curve.png
└── README.md
```

## Requirements
- Python 3.10+
- `flask` (สำหรับเว็บ Lab 06)
- `matplotlib` (สำหรับสคริปต์กราฟ Lab 5)

ติดตั้ง:
```bash
python -m pip install flask matplotlib
```

## วิธีรัน Lab 06 (Web App)
1. เปิด terminal ที่โฟลเดอร์โปรเจกต์
```bash
cd C:\Users\B6807153\Documents\jfet-analyzer
```

2. รัน Flask app
```bash
python app.py
```

3. เปิดเว็บเบราว์เซอร์ไปที่
```text
http://127.0.0.1:5000
```

4. เลือกเคส `EE01–EE09` หรือเลือก FET/Bias เอง ปรับพารามิเตอร์ แล้วกด **คำนวณ Q-point และวาดกราฟ**

## ตัวอย่างเคสอ้างอิง (Lab 06)
- EE02 JFET Self-Bias: `VDD=15, RD=2, RS=1, IDSS=8, VP=-4` → `IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V` (Valid)
- EE03 JFET Voltage Divider: `VDD=15, RD=1, RS=1, IDSS=8, VP=-4, R1=400, R2=100`
- EE04 d-MOSFET Fixed: `VDD=15, RD=0.5, RS=0, IDSS=8, VP=-4, VG=+1`
- EE06 d-MOSFET Voltage Divider: `VDD=15, RD=0.5, RS=0.2, IDSS=8, VP=-4, R1=400, R2=100`
- EE07 e-MOSFET Fixed: `VDD=15, RD=2, RS=0, VT=2, K=1, VG=+4`
- EE08 e-MOSFET Divider: `VDD=15, RD=2, RS=0.5, VT=2, K=0.5, R1=200, R2=100`
- EE09 e-MOSFET Drain Feedback: `VDD=12, RD=2, RS=0, VT=2, K=1`

## วิธีรัน Lab 5 (CLI เดิม)
Transfer curve:
```bash
python src/plot_transfer.py --idss 8 --vp -4 --vgs-start -4 --vgs-stop 0 --vgs-step 0.5 --no-show
```

Self-bias Q-point:
```bash
python src/analyze_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python src/analyze_bias.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

## หมายเหตุทางวิศวกรรม
- JFET/d-MOSFET ใช้ Shockley: `ID = IDSS*(1-VGS/VP)^2`
- e-MOSFET ใช้ square-law: `ID = K*(VGS-VT)^2` (เมื่อ `VGS>VT`, มิฉะนั้น Cutoff)
- ระบบเลือกเฉพาะคำตอบที่อยู่ในช่วงฟิสิกส์ (physical root) และตรวจเงื่อนไข operating region
- ถ้าเงื่อนไขไม่ผ่าน จะขึ้น Warning/Invalid แทนการยืนยันผลผิดว่าใช้งานได้
