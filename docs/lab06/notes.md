# Lab 06 Notes (FET Bias & Q-Point Analyzer)

## Scope
- ต่อจาก Lab 05 (ใช้ repo เดิม)
- รองรับ JFET / d-MOSFET / e-MOSFET (N-channel)
- รองรับ EE01–EE09 (Fixed, Self, Voltage Divider, Drain-to-Gate Feedback)

## สิ่งที่ต้องตรวจ/เก็บหลักฐานเพิ่ม (ตามใบงาน)
- ภาพหน้าจอ Web UI ที่แสดงการเลือกเคส EE01–EE09
- ตัวอย่างตรวจสมการอย่างน้อย 3 กรณี (JFET/d-MOSFET/e-MOSFET)
- ตัวอย่าง sensitivity (เปลี่ยนค่าแล้ว Q/กราฟเปลี่ยน)
- ตัวอย่าง cutoff/warning และคำอธิบายเชิงวิศวกรรม

## วิธีรัน
```bash
python app.py
# เปิด http://127.0.0.1:5000
```
