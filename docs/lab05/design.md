# JFET Analyzer — Design (Step 3–4)

> สถานะ: Draft สำหรับตรวจสอบโดยนักศึกษา (ต้องตรวจและอนุมัติก่อนเริ่มเขียนโค้ดใน Step 5)

## 1) Problem Statement
นักศึกษาต้องการโปรแกรม Python สำหรับช่วยวิเคราะห์ N-channel JFET (DC) เพื่อให้คำนวณและแสดงกราฟ Transfer Characteristic (`I_D`–`V_GS`) จากค่า `IDSS` และ `VP` ได้อย่างตรวจสอบได้ และคำนวณจุดทำงาน Q-point ของวงจร Self-Bias จาก `VDD, RD, RS, IDSS, VP` ได้ พร้อมตรวจเงื่อนไขความถูกต้องของอินพุต/ช่วงการใช้งานของแบบจำลอง เพื่อลดความผิดพลาดจากการคำนวณมือและการใช้หน่วยผิด

## 2) Scope

### In-Scope (Minimum Features)
1. คำนวณและพล็อตกราฟ Transfer Curve (`I_D` vs `V_GS`) โดยผู้ใช้กำหนดช่วง `V_GS` เอง
2. คำนวณ Self-Bias Q-point (`I_DQ, V_GSQ, V_DS, V_D`) ด้วยวิธี Bisection
3. ตรวจ validation และแสดงสถานะ/คำเตือนเมื่ออินพุตหรือผลลัพธ์อยู่นอกช่วงที่โมเดลใช้ได้

### Out-of-Scope
- เว็บแอป/GUI
- MOSFET หรือทรานซิสเตอร์ชนิดอื่น
- AC analysis / small-signal model
- SPICE simulation (`ngspice`)
- Unit test framework ซับซ้อน (ใช้การรันและ validation เชิงเอกสาร)

## 3) Functional Requirements (FR)
- **FR-01 (Transfer Data/Curve):** โปรแกรมต้องรับ `IDSS` (mA), `VP` (V, ต้องเป็นค่าลบสำหรับ N-channel ตามสัญลักษณ์ใบงาน), และช่วง `V_GS` ที่ผู้ใช้กำหนด (`start`, `stop`, `step` ในหน่วย V) แล้วคำนวณค่า `I_D` ตาม Shockley equation เพื่อสร้างตารางข้อมูลและพล็อตกราฟ `I_D (mA)` vs `V_GS (V)` ได้
- **FR-02 (Self-Bias Q-Point):** โปรแกรมต้องรับ `VDD` (V), `RD` (kΩ), `RS` (kΩ), `IDSS` (mA), `VP` (V) แล้วคำนวณจุดทำงาน self-bias โดยใช้ `V_GS = -I_D * R_S` ร่วมกับสมการ Shockley ด้วยวิธี Bisection ในช่วง `V_P <= V_GS <= 0` และแสดงผล `I_DQ`, `V_GSQ`, `V_DS`, `V_D` (พร้อมหน่วย)
- **FR-03 (Validation & Status):** โปรแกรมต้องตรวจความถูกต้องของอินพุตและช่วงการใช้งานของโมเดล แล้วแสดงสถานะผลลัพธ์ เช่น `Valid`, `Cutoff`, `Invalid input`, `Warning/Model not applicable` โดยไม่แสดงค่าที่คำนวณผิดช่วงว่าเป็นผลสำเร็จ
- **FR-04 (Reproducible Run):** โปรแกรมต้องมีคำสั่งรันที่ชัดเจน (CLI หรือ Notebook) และแสดง/บันทึกผลลัพธ์ (ตาราง/กราฟ/ค่าคำนวณ) เพื่อให้ตรวจสอบซ้ำได้

## 4) Non-functional Requirements (NFR)
- **NFR-01 (Unit Consistency):** หน่วยรับเข้า/แสดงผลใช้ mA, kΩ, V อย่างสอดคล้อง; การคำนวณภายในแปลงเป็น SI (A, Ω, V) ก่อนคำนวณทุกครั้ง
- **NFR-02 (Clarity & Safety):** ข้อความ error/warning ต้องเข้าใจง่ายและระบุสาเหตุ (เช่น ค่า VP ไม่ถูกต้อง, VGS นอกช่วง, VDS ไม่ผ่านเงื่อนไข saturation)
- **NFR-03 (Simplicity):** โค้ดแบ่งเป็นฟังก์ชันขนาดเล็ก อ่านง่าย และไม่เพิ่ม dependency เกินจำเป็น (ใช้ Python standard library + matplotlib สำหรับกราฟ)

## 5) Input / Output Contract

### Input Contract
| Parameter | ความหมาย | หน่วย (รับเข้า) | เงื่อนไข/ช่วงที่ยอมรับ | หมายเหตุ |
|---|---|---:|---|---|
| `IDSS` | Drain current at `VGS=0` | mA | `IDSS > 0` | ใช้กับ Transfer และ Self-Bias |
| `VP` | Pinch-off voltage (`V_GS(off)`) | V | `VP < 0` (N-channel ตามใบงาน) | ถ้า `VP >= 0` ให้ error |
| `VGS_start` | จุดเริ่มช่วงสวีป VGS | V | ค่าตัวเลขจริง | ใช้กับ Transfer (โหมด B: ผู้ใช้กำหนดเอง) |
| `VGS_stop` | จุดสิ้นสุดช่วงสวีป VGS | V | ค่าตัวเลขจริง | ต้องประกอบกับ step แล้วได้ช่วงที่ถูกต้อง |
| `VGS_step` | ระยะห่างจุดสวีป VGS | V | `step > 0` | ต้องไม่เป็น 0/ติดลบ |
| `VDD` | แรงดันจ่ายวงจร self-bias | V | `VDD > 0` | ใช้กับ Self-Bias |
| `RD` | Drain resistor | kΩ | `RD >= 0` | ใช้กับ Self-Bias |
| `RS` | Source resistor | kΩ | `RS > 0` | ต้อง > 0 เพราะ `VGS = -ID*RS` |

**กติกา validation เพิ่มเติม (Transfer sweep):**
- ถ้าช่วง `VGS` ที่ผู้ใช้กำหนดมีค่าที่ `V_GS > 0` ให้ถือว่าอยู่นอกขอบเขต Lab นี้ (แจ้ง warning/invalid range)
- ถ้าค่า `V_GS < V_P` ให้ระบุสถานะ `Cutoff` (`I_D ≈ 0`) หรือแจ้งตามการออกแบบผลลัพธ์ที่ชัดเจน
- ช่วง sweep ต้องสร้างลำดับค่าได้จริง (เช่น start/stop/step ไม่ขัดกัน)

### Output Contract
| Output | รูปแบบ | หน่วยแสดงผล | เงื่อนไข |
|---|---|---:|---|
| Transfer table | ตาราง/รายการค่า (`VGS`, `ID`, `status`) | V, mA | ต้องแสดงสถานะต่อจุดเมื่ออยู่นอกช่วง |
| Transfer curve | กราฟ `I_D` vs `V_GS` | mA vs V | มี title/axis label/หน่วยชัดเจน |
| Q-point | `I_DQ`, `V_GSQ`, `V_DS`, `V_D` | mA, V, V, V | แสดงเมื่อคำนวณสำเร็จ |
| Operating status | `Valid` / `Cutoff` / `Invalid input` / `Warning (Model not applicable)` | - | ต้องสื่อเหตุผลสั้น ๆ |

### Error/Warning Rules
- `VP >= 0` หรือ `IDSS <= 0` → `Invalid input` (error/หยุดการคำนวณส่วนนั้น)
- `VGS > 0` → นอกขอบเขตโมเดลของ Lab นี้ (ไม่ใช้สมการ Shockley ต่อโดยไม่ตรวจช่วง)
- `VGS <= VP` → `Cutoff` (`I_D ≈ 0` สำหรับการรายงานผล)
- Self-bias: ต้องได้คำตอบที่ `V_P <= V_GS <= 0` เท่านั้น
- ตรวจ saturation (N-channel, สมมติฐานอุดมคติ): `V_DS >= V_GS - V_P` หากไม่ผ่าน → `Warning (Model not applicable)` ไม่รายงานว่าเป็น Q-point ที่เชื่อถือได้

## 6) Acceptance Criteria
| ID | Input / เงื่อนไข | Expected Behavior |
|---|---|---|
| AC-01 | `IDSS=8 mA`, `VP=-4 V`, `VGS=0 V` | โปรแกรมคำนวณได้ `I_D = 8 mA` |
| AC-02 | `IDSS=8 mA`, `VP=-4 V`, `VGS=-4 V` | โปรแกรมได้ผล `I_D` เข้าใกล้ `0 mA` (Cutoff boundary) |
| AC-03 | `IDSS=8 mA`, `VP=-4 V`, `VGS=-2 V` | โปรแกรมคำนวณตาม Shockley ได้ `I_D = 2 mA` (ตรวจได้ด้วยการแทนสูตร) |
| AC-04 | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` | โปรแกรมหา Q-point ได้โดย `VGSQ` อยู่ในช่วง `-4..0 V` และแสดง `IDQ,VGSQ,VDS,VDSQ` พร้อมสถานะการตรวจเงื่อนไข |
| AC-05 | เปลี่ยนจาก AC-04 เป็น `VDD=6 V` (ค่าอื่นเท่าเดิม) | ถ้าผลไม่ผ่านเงื่อนไข saturation/model validity โปรแกรมต้องแสดง `Warning/Model not applicable` (ไม่ใช่ success หลอก) |
| AC-06 | `VP=+4 V` หรือ `VGS=+1 V` (นอกขอบเขต) | โปรแกรมแจ้ง `Invalid input` หรือเตือนนอกขอบเขตโมเดลอย่างชัดเจน และไม่คำนวณต่อแบบผิดเงื่อนไข |

## 7) Architecture / Data Flow (Step 4)

```mermaid
flowchart LR
    A[User Input\nCLI/Notebook] --> B[Validate Inputs\nunits/ranges/sign]
    B -->|Transfer params\nIDSS,VP,VGS range| C[Transfer Model\nShockley + loop/points]
    B -->|Bias params\nVDD,RD,RS,IDSS,VP| D[Self-Bias Solver\nBisection VP..0 + checks]
    C --> E[Results\nTable + ID-VGS Plot\nStatus per point]
    D --> F[Results\nQ-point values + Status/Warning]
    E --> G[Student Verify\nmanual calc + validation.md]
    F --> G
```

### Module Responsibilities
- `src/jfet_model.py`: ตรวจพารามิเตอร์ JFET, คำนวณ `I_D` ด้วย Shockley, สร้างชุดข้อมูล transfer ตามช่วง `VGS` ที่ผู้ใช้กำหนด, จัดสถานะต่อจุด
- `src/self_bias.py`: แปลงหน่วยเข้าเป็น SI, คำนวณ self-bias ด้วย bisection (`V_P..0`), คำนวณ `V_GS,V_D,V_S,V_DS`, ตรวจ saturation และคืนผลแบบ structured output
- `src/main.py` (หรือ notebook/script): รับ input, เรียกโมดูล, แสดงตาราง/ผลลัพธ์, พล็อตกราฟและบันทึก output

### Design Decision (ของฉัน)
- เลือกหน่วยรับ/แสดงเป็น mA,kΩ,V แต่คำนวณภายในเป็น SI เพื่อลดความผิดพลาดเชิงหน่วย
- เลือก Bisection สำหรับ self-bias เพื่อให้ root อยู่ในช่วงฟิสิกส์และอธิบายได้ง่าย
- เลือกให้ผู้ใช้กำหนดช่วง VGS เองเพื่อความยืดหยุ่น แต่ต้องมี validation ชัดเจน

**Design reviewed and approved by me:** อนุมัติแล้ว (ตรวจว่า scope ตรง Lab 5, หน่วย/validation/shockley/bisection/saturation check ครบ และ data flow สอดคล้องกับโมดูลที่จะเขียน)
