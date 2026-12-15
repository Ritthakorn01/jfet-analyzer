# JFET Analyzer (Lab 5)

โปรเจกต์ Python สำหรับวิเคราะห์ **N-channel JFET (DC)** ตามโจทย์ Lab 5:
- คำนวณและพล็อต **Transfer Characteristic** (`I_D` vs `V_GS`) ด้วยสมการ Shockley
- คำนวณ **Self-Bias Q-point** (`I_DQ, V_GSQ, V_D, V_S, V_DS`) ด้วยวิธี **Bisection**
- ตรวจ validation และแสดง warning เมื่อผลลัพธ์อยู่นอกช่วงที่โมเดลใช้ได้

> ขอบเขต: N-channel JFET, DC analysis เท่านั้น (ไม่รวม GUI/MOSFET/AC/SPICE)

## โครงสร้างโปรเจกต์
```text
jfet-analyzer/
├── README.md
├── .gitignore
├── src/
│   ├── jfet_model.py      # Transfer model + validation + ตารางข้อมูล
│   ├── plot_transfer.py   # CLI สำหรับคำนวณ/พล็อตกราฟ Transfer
│   ├── self_bias.py       # Self-bias solver (bisection) + saturation check
│   └── analyze_bias.py    # CLI สำหรับคำนวณ Q-point
├── docs/
│   ├── ideas.md           # Step 1-2: ไอเดียก่อน AI + AI review
│   ├── design.md          # Step 3-4: requirements + data flow + approval
│   └── validation.md      # Step 7: manual comparison / test cases
└── outputs/
    └── transfer_curve.png # กราฟตัวอย่างที่สร้างจากโปรแกรม
```

## Requirements
- Python 3.10+ (แนะนำ)
- `matplotlib` (สำหรับพล็อตกราฟ)

ตรวจสอบ:
```bash
python --version
python -c "import matplotlib; print(matplotlib.__version__)"
```

ติดตั้ง matplotlib (ถ้ายังไม่มี):
```bash
python -m pip install matplotlib
```

## วิธีรัน

### 1) Transfer Characteristic (Step 5)
ตัวอย่างตามใบงาน (`IDSS=8 mA, VP=-4 V`, สวีป `VGS` จาก -4 ถึง 0):

```bash
python src/plot_transfer.py --idss 8 --vp -4 --vgs-start -4 --vgs-stop 0 --vgs-step 0.5 --no-show
```

ผลลัพธ์ที่ได้:
- แสดงตาราง `VGS (V), ID (mA), Status`
- บันทึกกราฟที่ `outputs/transfer_curve.png`

ตัวอย่างผลลัพธ์ (ย่อ):
```text
JFET Transfer Characteristic (N-channel, Shockley model)
Input: IDSS=8.0 mA, VP=-4.0 V
VGS sweep: -4.0 V to 0.0 V, step 0.5 V

VGS (V)      ID (mA)      Status
     -4               0   Valid
   -3.5           0.125   Valid
     -2               2   Valid
      0               8   Valid

Saved plot: outputs\transfer_curve.png
```

### 2) Self-Bias Q-Point (Step 6)
กรณีปกติ (ตามใบงาน):
```bash
python src/analyze_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
```

ตัวอย่างผลลัพธ์:
```text
JFET Self-Bias Analysis (N-channel, Shockley + Bisection)
Input: VDD=15.0 V, RD=2.0 kΩ, RS=1.0 kΩ, IDSS=8.0 mA, VP=-4.0 V

IDQ  = 2 mA
VGSQ = -2 V
VS   = 2 V
VD   = 11 V
VDSQ = 9 V
Status: Valid
Note: Saturation check passed: VDS >= VGS-VP (2 V)
```

กรณีเตือน (ลด `VDD` เป็น 6 V):
```bash
python src/analyze_bias.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

ตัวอย่างผลลัพธ์:
```text
IDQ  = 2 mA
VGSQ = -2 V
VS   = 2 V
VD   = 2 V
VDSQ = 0 V
Status: Warning (Model not applicable)
Note: VDS=0 V < VGS-VP=2 V; not in saturation region, Shockley Q-point is not reliable
```

## สมการ/เงื่อนไขที่ใช้
- Shockley: `I_D = I_DSS * (1 - V_GS/V_P)^2` สำหรับ `V_P <= V_GS <= 0`
- Cutoff: `V_GS <= V_P` => `I_D ≈ 0`
- Self-bias: `V_G = 0`, `V_S = I_D*R_S`, `V_GS = -I_D*R_S`, `V_D = V_DD - I_D*R_D`, `V_DS = V_DD - I_D*(R_D+R_S)`
- เลือก physical root เฉพาะช่วง `V_P <= V_GS <= 0`
- ตรวจ saturation: `V_DS >= V_GS - V_P` (ถ้าไม่ผ่านให้ Warning)

## หมายเหตุเรื่องหน่วย
- รับเข้า/แสดงผลเป็น `mA, kΩ, V`
- ภายในโปรแกรมแปลงเป็น SI (`A, Ω, V`) ก่อนคำนวณ แล้วแปลงกลับมาแสดงผล

## Validation
ดูรายละเอียดการตรวจสอบและการคำนวณมือใน `docs/validation.md` (มีกรณี J1, J3, J4, J5 และอธิบายการเลือก physical root)
