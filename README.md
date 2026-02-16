# PDFWeb
# 📄 PDFEditor: AI-Powered Genetic PDF Reconstruction

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-green.svg)
![AI Status](https://img.shields.io/badge/AI-Forensic%20Analysis-red.svg)
![Tech](https://img.shields.io/badge/DNA-Extraction-purple.svg)

**PDFEditor** คือแพลตฟอร์มอัจฉริยะที่เปลี่ยนเอกสาร PDF จาก "ภาพนิ่ง" ให้กลายเป็น "วัตถุที่แก้ไขได้อิสระ" โดยใช้เทคนิคการวิเคราะห์รหัสพันธุกรรม (**Genetic DNA Extraction**) เพื่อถอดรหัสโครงสร้างระดับ Source Code ของไฟล์ PDF เพื่อความแม่นยำสูงสุด 100%

---

## 🚀 Key Vision
ปฏิวัติการทำงานกับ PDF โดยเปลี่ยนเอกสารให้กลายเป็น **Dynamic Canvas** ที่สามารถ Drag & Drop, แก้ไขข้อความ และปรับแต่งองค์ประกอบได้เหมือนการใช้งาน Canva หรือ Figma โดยยังคงรักษาโครงสร้างเดิมไว้ครบถ้วน

---

## 🧬 Core Technologies & Innovation

### 1. Genetic DNA Extraction (Source-Level Analysis)
ระบบไม่ได้ใช้เพียงการตรวจจับพิกเซลภาพ แต่ใช้วิธีเจาะลึกรหัส **XREF** และ **SMask** เพื่อดึงพิกัด (**BBox**) และค่าความโปร่งใสที่แท้จริงจากรหัสต้นกำเนิดของไฟล์

### 2. Forensic Background Isolation
การสกัดวัตถุออกจากพื้นหลังลายฟองน้ำหรือสัญญาณรบกวนด้วยเทคนิคขั้นสูง:
* **FFT (Fast Fourier Transform):** กำจัด Noise และลายแพทเทิร์นในระดับความถี่ภาพ
* **AI Alpha Matting:** ผสานพลังรหัส SMask กับ AI Model เพื่อสร้างขอบวัตถุที่เนียนนุ่ม (Ultra-Smooth Edges)

### 3. Smart Layout Intelligence
ระบบวิเคราะห์ความสัมพันธ์ของวัตถุ (Parent-Child Mapping) ทำให้องค์ประกอบที่เกี่ยวข้องกัน (เช่น ไอคอนและข้อความ) สามารถขยับและจัดกลุ่มได้โดยอัตโนมัติ

---

## 🗺️ Project Roadmap

### 🏁 Phase 1: Editable Text (Current Status)
- [x] สกัดข้อความและตำแหน่งที่แม่นยำด้วยพิกัด DNA
- [x] วิเคราะห์คุณสมบัติฟอนต์ (Size, Weight, Color)
- [ ] ระบบ **Font Matching** เพื่อการแก้ไขข้อความในรูปแบบเดิม

### 🎨 Phase 2: Dynamic Editor
- [x] ระบบ Drag & Drop พื้นฐานสำหรับวัตถุที่สกัดได้
- [ ] ระบบจัดการเลเยอร์ (Layer Management) แบบอิสระ

### 🤖 Phase 3: Generative AI
- [ ] **Inpainting AI:** ลบวัตถุออกแล้วเติมพื้นหลังให้เนียนกริบอัตโนมัติ
- [ ] **AI Style Transfer:** ปรับสีและ Mood & Tone ให้เข้ากับเอกสารเดิม

---

## 🛠️ Built With
* **Backend:** Python (PyMuPDF, OpenCV, FastAPI)
* **Frontend:** Next.js / Tailwind CSS
* **AI Models:** CNN/YOLO for Vision, Rembg for Isolation

---

## 🤝 Contributing
โปรเจคนี้กำลังพัฒนาอย่างเข้มข้นใน Phase 1 หากคุณสนใจร่วมพัฒนาหรือมีข้อเสนอแนะ ยินดีรับ Pull Requests เสมอครับ!

---
**Developed by Weeris Premprayounsuk**
*Full-Stack Developer Specializing in Mobile & AI Engineering*
