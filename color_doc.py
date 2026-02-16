import layoutparser as lp
import fitz
import numpy as np
import os
from PIL import Image

# --- Configuration ---
PDF_PATH = "./dataset/5.pdf" 
OUTPUT_DIR = "Project_AI_Hybrid_Editor"
CONFIG_FILE = "faster_rcnn_R_50_FPN_3x.yaml"

if not os.path.exists(OUTPUT_DIR): os.makedirs(OUTPUT_DIR)

def write_fixed_config():
    yaml_content = """
MODEL:
  META_ARCHITECTURE: "GeneralizedRCNN"
  BACKBONE: { NAME: "build_resnet_fpn_backbone" }
  RESNETS: { OUT_FEATURES: ["res2", "res3", "res4", "res5"], DEPTH: 50 }
  FPN: { IN_FEATURES: ["res2", "res3", "res4", "res5"] }
  ANCHOR_GENERATOR: { SIZES: [[32], [64], [128], [256], [512]], ASPECT_RATIOS: [[0.5, 1.0, 2.0]] }
  RPN: { IN_FEATURES: ["p2", "p3", "p4", "p5", "p6"], PRE_NMS_TOPK_TRAIN: 2000, PRE_NMS_TOPK_TEST: 1000, POST_NMS_TOPK_TRAIN: 1000, POST_NMS_TOPK_TEST: 1000 }
  ROI_HEADS: { NAME: "StandardROIHeads", IN_FEATURES: ["p2", "p3", "p4", "p5"], NUM_CLASSES: 5 }
  ROI_BOX_HEAD: { NAME: "FastRCNNConvFCHead", NUM_FC: 2, POOLER_RESOLUTION: 7 }
DATASETS: { TRAIN: ["publaynet_train"], TEST: ["publaynet_val"] }
VERSION: 2
"""
    with open(CONFIG_FILE, 'w') as f: f.write(yaml_content.strip())

write_fixed_config()

# โหลดโมเดล (ลด Threshold เหลือ 0.4 เพื่อให้ตรวจเจอวัตถุมากขึ้น)
model = lp.Detectron2LayoutModel(
    config_path=CONFIG_FILE,
    label_map={0: "Text", 1: "Title", 2: "List", 3: "Table", 4: "Figure"},
    extra_config=["MODEL.ROI_HEADS.SCORE_THRESH_TEST", 0.4] 
)

def generate_hybrid_html(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc[0]
    w, h = page.rect.width, page.rect.height
    
    # 1. วาดพื้นหลัง (แถบสีเทา/เส้น) ด้วย SVG
    svg_bg = f'<svg viewBox="0 0 {w} {h}" style="position:absolute; width:100%; height:100%; z-index:1; pointer-events:none;">'
    for shape in page.get_drawings():
        fill = shape.get("fill")
        if fill:
            r = shape["rect"]
            color = '#{:02x}{:02x}{:02x}'.format(int(fill[0]*255), int(fill[1]*255), int(fill[2]*255))
            if color == "#ffffff" and r.width >= w - 1: continue
            svg_bg += f'<rect x="{r.x0}" y="{r.y0}" width="{r.width}" height="{r.height}" fill="{color}" />'
    svg_bg += '</svg>'

    # 2. ใช้ AI สแกน Object (รูปโปรไฟล์/กลุ่มข้อความ)
    zoom = 2
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    layout = model.detect(np.array(img))
    
    html_objects = ""
    for i, block in enumerate(layout):
        x1, y1, x2, y2 = [c / zoom for c in block.coordinates]
        
        if block.type == "Figure":
            img_name = f"asset_{i}.png"
            page.get_pixmap(clip=fitz.Rect(x1, y1, x2, y2), alpha=True).save(os.path.join(OUTPUT_DIR, img_name))
            html_objects += f'<div class="obj draggable" style="left:{x1}pt; top:{y1}pt; width:{x2-x1}pt; z-index:10;"><img src="{img_name}" style="width:100%;"></div>'
            
        elif block.type in ["Text", "Title", "List"]:
            text = page.get_text("text", clip=fitz.Rect(x1, y1, x2, y2)).strip().replace('\n', '<br>')
            if text:
                html_objects += f'<div class="obj draggable type-text" contenteditable="true" style="left:{x1}pt; top:{y1}pt; width:{x2-x1}pt; z-index:20;">{text}</div>'

    # สร้างไฟล์ HTML
    final_html = f"""
    <!DOCTYPE html><html><head><meta charset="UTF-8">
    <style>
        body {{ background-color:#1a1a1a; display:flex; justify-content:center; padding:50px; margin:0; }}
        .page {{ position:relative; background:white; width:{w}pt; height:{h}pt; box-shadow:0 0 30px rgba(0,0,0,0.5); overflow:hidden; }}
        .obj {{ position:absolute; cursor:move; font-family:sans-serif; font-size:9pt; }}
        .type-text:hover {{ outline:1px dashed #00c4cc; }}
    </style></head>
    <body><div class="page">{svg_bg}{html_objects}</div>
    <script>
        let dragEl = null, offset = {{x:0, y:0}};
        document.addEventListener('mousedown', e => {{
            const el = e.target.closest('.draggable');
            if (!el || e.target.isContentEditable) return;
            dragEl = el; const r = el.getBoundingClientRect();
            offset = {{ x: e.clientX - r.left, y: e.clientY - r.top }};
        }});
        document.addEventListener('mousemove', e => {{
            if (!dragEl) return;
            const p = dragEl.closest('.page').getBoundingClientRect();
            dragEl.style.left = (e.clientX - p.left - offset.x) + 'px';
            dragEl.style.top = (e.clientY - p.top - offset.y) + 'px';
        }});
        document.addEventListener('mouseup', () => dragEl = null);
    </script></body></html>
    """
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as f: f.write(final_html)
    print(f"🎉 ตรวจสอบผลลัพธ์ที่: {OUTPUT_DIR}/index.html (พบวัตถุ {len(layout)} ชิ้น)")

generate_hybrid_html(PDF_PATH)