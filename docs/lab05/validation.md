# Validation (Step 7)

เป้าหมาย: ตรวจว่าโปรแกรมคำนวณ JFET Transfer และ Self-Bias ได้ถูกต้องตามสมการ และแจ้งเตือนเมื่ออยู่นอกช่วงที่โมเดลใช้ได้

## วิธีตรวจ
- เปรียบเทียบผลจากโปรแกรม (Observed) กับการคำนวณมือ/สมการอ้างอิง (Expected)
- บันทึกผลเป็น `PASS/FAIL` ตามผลจริง
- กรณีที่ควรเตือนต้องได้สถานะ Warning/Invalid (ไม่ใช่ผลสำเร็จหลอก)

## กรณีทดสอบ (อย่างน้อย 4 cases)

| Case | Input / เงื่อนไข | Expected (จากสมการ/เหตุผล) | Observed (จากโปรแกรม) | PASS/FAIL |
|---|---|---|---|---|
| J1 (Transfer) | `IDSS=8 mA, VP=-4 V, VGS=0 V` | `I_D = IDSS*(1-VGS/VP)^2 = 8*(1-0)^2 = 8 mA` | ตาราง Transfer แสดง `VGS=0 -> ID=8 mA, Status=Valid` | PASS |
| J3 (Transfer) | `IDSS=8 mA, VP=-4 V, VGS=-2 V` | `I_D = 8*(1-(-2)/(-4))^2 = 8*(0.5)^2 = 2 mA` | ตาราง Transfer แสดง `VGS=-2 -> ID=2 mA, Status=Valid` | PASS |
| J4 (Self-Bias ปกติ) | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | ได้ Q-point ทางฟิสิกส์: `VGSQ=-2 V`, `IDQ=2 mA`, `VS=2 V`, `VD=11 V`, `VDS=9 V`; ผ่านเงื่อนไข `VDS >= VGS-VP` (`9 >= 2`) | โปรแกรมแสดง `IDQ=2 mA, VGSQ=-2 V, VS=2 V, VD=11 V, VDSQ=9 V, Status=Valid` | PASS |
| J5 (Self-Bias Warning) | เหมือน J4 แต่ `VDD=6 V` | Q-point จากสมการ gate-source ยังได้ `IDQ=2 mA, VGSQ=-2 V` แต่ `VDS = 6 - 2*(2+1)=0 V` ซึ่งไม่ผ่าน `VDS >= VGS-VP` (`0 >= 2`) ต้องเตือน | โปรแกรมแสดง `IDQ=2 mA, VGSQ=-2 V, VD=2 V, VDSQ=0 V, Status=Warning (Model not applicable)` | PASS |

## การคำนวณอ้างอิง (แสดงวิธีทำ)

### 1) Transfer (อ้างอิง J3)
สูตร Shockley (ช่วง `VP <= VGS <= 0`):  
`I_D = IDSS * (1 - V_GS/VP)^2`

แทนค่า `IDSS=8 mA, VP=-4 V, VGS=-2 V`:  
`I_D = 8 * (1 - (-2)/(-4))^2`  
`I_D = 8 * (1 - 0.5)^2`  
`I_D = 8 * (0.5)^2`  
`I_D = 8 * 0.25 = 2 mA`

ตรวจกรณีขอบเขต:
- J1: `VGS=0` => `I_D = 8*(1-0)^2 = 8 mA = IDSS` (ตรง)
- J2 (อ้างอิงเพิ่ม): `VGS=VP=-4` => `I_D = 8*(1-(-4)/(-4))^2 = 8*(0)^2 = 0 mA` (cutoff boundary)

### 2) Self-Bias (อ้างอิง J4) + การเลือก Physical Root
สมการวงจร self-bias (N-channel, `I_G≈0`):  
`V_GS = -I_D * R_S`

ใช้หน่วย mA,kΩ,V (คูณแล้วได้ V):  
`V_GS = -I_D * 1 = -I_D`  (เมื่อ `R_S=1 kΩ`)

แทนใน Shockley:  
`I_D = 8 * (1 - V_GS/(-4))^2 = 8 * (1 + V_GS/4)^2`  
และแทน `I_D = -V_GS`:  
`-V_GS = 8 * (1 + V_GS/4)^2`

展开/จัดรูป:
`(1 + V_GS/4)^2 = 1 + V_GS/2 + (V_GS^2)/16`  
`8*(...) = 8 + 4*V_GS + (V_GS^2)/2`  
`8 + 4*V_GS + (V_GS^2)/2 + V_GS = 0`  
`(V_GS^2)/2 + 5*V_GS + 8 = 0`  
คูณ 2: `V_GS^2 + 10*V_GS + 16 = 0`

รากของสมการ:  
`V_GS = (-10 ± sqrt(100 - 64)) / 2 = (-10 ± 6) / 2`  
ได้ `V_GS = -2 V` หรือ `V_GS = -8 V`

**เลือก Physical Root:** ต้องอยู่ในช่วง `V_P <= V_GS <= 0` คือ `-4 <= V_GS <= 0`  
- `-2 V` ✅ อยู่ในช่วง (เลือกค่านี้)
- `-8 V` ❌ นอกช่วง (ทิ้ง เพราะต่ำกว่า `VP`)

ดังนั้น `V_GSQ = -2 V`, `I_DQ = -V_GSQ/RS = 2 mA`  
`V_S = I_DQ*RS = 2*1 = 2 V`  
`V_D = V_DD - I_DQ*RD = 15 - 2*2 = 11 V`  
`V_DS = V_D - V_S = 11 - 2 = 9 V` (หรือ `15 - 2*(2+1)=9 V`)

ตรวจ Saturation: `V_DS >= V_GS - V_P` => `9 >= (-2 - (-4))` => `9 >= 2` ผ่าน ✅

สำหรับ J5 (`VDD=6 V`) ค่า Q-point จาก gate-source loop เดิม (`IDQ=2 mA, VGSQ=-2 V`) แต่  
`V_DS = 6 - 2*(2+1) = 0 V` ซึ่ง `0 >= 2` ไม่ผ่าน => ต้องเตือน `Model not applicable`

## หลักฐานการรันจริง (Observed)

### คำสั่งที่ใช้
```bash
python src/plot_transfer.py --idss 8 --vp -4 --vgs-start -4 --vgs-stop 0 --vgs-step 0.5 --no-show
python src/analyze_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python src/analyze_bias.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

### ผลลัพธ์ย่อ (จากการรันจริง)
- Transfer: ได้ตารางค่าตั้งแต่ `VGS=-4` ถึง `0` และค่า `VGS=0 -> 8 mA`, `VGS=-2 -> 2 mA` ตรงตามคำนวณมือ; บันทึกกราฟที่ `outputs/lab05/transfer_curve.png`
- Self-bias (VDD=15V): ได้ `IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V, Status=Valid`
- Self-bias (VDD=6V): ได้ `IDQ=2 mA, VGSQ=-2 V, VDSQ=0 V, Status=Warning (Model not applicable)`

## สรุป
- ผ่านตามเกณฑ์ Step 7: มีอย่างน้อย 4 cases (J1,J3,J4,J5) พร้อม Expected/Observed/PASS
- มีการคำนวณอ้างอิง Transfer 1 กรณี (J3) และ Self-Bias 1 กรณี (J4)
- มีการอธิบายการเลือก physical root และมีกรณี warning ที่ไม่รายงานเป็น success หลอก
