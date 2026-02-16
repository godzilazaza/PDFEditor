import fitz  # PyMuPDF
import os
import shutil

# ================= Configuration =================
PDF_PATH = "./dataset/2.pdf" 
OUTPUT_FOLDER = "Project_Perfect_Block_Editor"
ASSETS_FOLDER = os.path.join(OUTPUT_FOLDER, "assets")
FONTS_OUTPUT = os.path.join(ASSETS_FOLDER, "fonts")
LOCAL_FONT_DIR = "font" 

def ensure_folders():
    if os.path.exists(OUTPUT_FOLDER):
        shutil.rmtree(OUTPUT_FOLDER)
    os.makedirs(OUTPUT_FOLDER)
    os.makedirs(ASSETS_FOLDER)
    os.makedirs(FONTS_OUTPUT)

def to_hex(color, default="#000000"):
    if color is None: return default
    if isinstance(color, int): return f"#{color:06x}"
    if isinstance(color, (list, tuple)):
        return '#{:02x}{:02x}{:02x}'.format(int(color[0]*255), int(color[1]*255), int(color[2]*255))
    return default

def clean_font_name(name):
    return name.split("+")[-1] if "+" in name else name

def generate_perfect_block_editor(pdf_path):
    ensure_folders()
    doc = fitz.open(pdf_path)
    
    # --- 1. Map Local Fonts ---
    local_fonts = {}
    if os.path.exists(LOCAL_FONT_DIR):
        for f in os.listdir(LOCAL_FONT_DIR):
            if f.lower().endswith(('.ttf', '.otf')):
                name_key = os.path.splitext(f)[0].lower()
                local_fonts[name_key] = f

    css_fonts = ""
    used_fonts = set()
    html_content = ""

    for page_num, page in enumerate(doc):
        w_pt, h_pt = page.rect.width, page.rect.height
        off_x, off_y = page.rect.x0, page.rect.y0
        
        page_html = f'<div class="page" style="width:{w_pt}pt; height:{h_pt}pt; position:relative; background-color:white; margin-bottom:40px; box-shadow: 0 0 50px rgba(0,0,0,0.5);">'

        # STEP 1: VECTOR GRAPHICS (Background)
        svg_code = f'<svg viewBox="0 0 {w_pt} {h_pt}" style="position:absolute; width:100%; height:100%; z-index:1; pointer-events:none;"><g>'
        for shape in page.get_drawings():
            fill = to_hex(shape.get("fill"), None)
            if fill:
                r = shape["rect"]
                if fill == "#ffffff" and r.width >= w_pt - 1: continue
                svg_code += f'<rect x="{r.x0-off_x}" y="{r.y0-off_y}" width="{r.width}" height="{r.height}" fill="{fill}" />'
        svg_code += '</g></svg>'
        page_html += svg_code

        # STEP 2: LOGICAL TEXT BLOCK GROUPING (กลุ่มข้อความ)
        text_dict = page.get_text("dict", flags=fitz.TEXT_PRESERVE_LIGATURES)
        for block in text_dict["blocks"]:
            if block["type"] == 0:  # เฉพาะ Text Blocks
                b_bbox = block["bbox"]
                b_left, b_top = b_bbox[0] - off_x, b_bbox[1] - off_y
                b_w, b_h = b_bbox[2] - b_bbox[0], b_bbox[3] - b_bbox[1]

                # สร้าง Container สำหรับย่อหน้า (Draggable Unit)
                block_html = f'<div class="text-block draggable" style="position:absolute; left:{b_left}pt; top:{b_top}pt; width:{b_w}pt; height:{b_h}pt; z-index:10; cursor:move;">'
                
                for line in block["lines"]:
                    for span in line["spans"]:
                        f_name = clean_font_name(span["font"])
                        
                        # Font Mapping
                        if f_name not in used_fonts:
                            matched_file = local_fonts.get(f_name.lower())
                            if matched_file:
                                shutil.copy(os.path.join(LOCAL_FONT_DIR, matched_file), os.path.join(FONTS_OUTPUT, matched_file))
                                css_fonts += f"@font-face {{ font-family: '{f_name}'; src: url('assets/fonts/{matched_file}'); font-display: block; }}\n"
                                used_fonts.add(f_name)

                        # พิกัด Span สัมพัทธ์กับ Block (Relative to Block)
                        rel_left = span["bbox"][0] - b_bbox[0]
                        rel_top = span["bbox"][1] - b_bbox[1]
                        target_w = span["bbox"][2] - span["bbox"][0]
                        
                        style = f"""
                            position:absolute;
                            left:{rel_left}pt; 
                            top:{rel_top}pt; 
                            font-family:'{f_name}', sans-serif; 
                            font-size:{span['size']}pt; 
                            color:{to_hex(span['color'])};
                            line-height:1;
                            white-space:nowrap;
                            transform-origin: top left;
                        """
                        if span["flags"] & 2**4: style += " font-weight:bold;"
                        
                        text = span["text"].replace("<","&lt;").replace(">","&gt;").replace(" ","&nbsp;")
                        block_html += f'<div class="text-obj" contenteditable="true" data-target-w="{target_w}" style="{style}">{text}</div>'
                
                block_html += '</div>'
                page_html += block_html

        # STEP 3: IMAGES
        for i, img in enumerate(page.get_image_info()):
            bbox = img["bbox"]
            if (bbox[2]-bbox[0]) > w_pt*0.9: continue
            img_name = f"p{page_num}_img_{i}.png"
            page.get_pixmap(matrix=fitz.Matrix(2,2), clip=bbox, alpha=True).save(os.path.join(ASSETS_FOLDER, img_name))
            page_html += f'<div class="obj img-obj draggable" style="position:absolute; z-index:5; left:{bbox[0]-off_x}pt; top:{bbox[1]-off_y}pt; width:{bbox[2]-bbox[0]}pt; height:{bbox[3]-bbox[1]}pt;"><img src="assets/{img_name}" style="width:100%; height:100%;"></div>'

        page_html += "</div>"
        html_content += page_html

    final_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            {css_fonts}
            body {{ background-color:#1a1a1a; display:flex; flex-direction:column; align-items:center; padding:50px; margin:0; }}
            .text-block:hover {{ outline: 1px dashed #00c4cc; }}
            .text-block:focus-within {{ outline: 2px solid #00c4cc; background: rgba(255,255,255,0.1); }}
            .dragging {{ opacity: 0.7; z-index: 1000 !important; }}
        </style>
    </head>
    <body>
        {html_content}
        <script>
            // 1. ปรับขนาดความกว้างข้อความให้ตรงต้นฉบับ
            window.onload = function() {{
                document.querySelectorAll('.text-obj').forEach(el => {{
                    const targetW = parseFloat(el.getAttribute('data-target-w'));
                    const rect = el.getBoundingClientRect();
                    const currentW = rect.width * (72/96); 
                    if (targetW > 0 && Math.abs(targetW - currentW) > 0.05) {{
                        el.style.transform = `scaleX(${{targetW / currentW}})`;
                    }}
                }});
            }};

            // 2. ระบบ Drag and Drop แบบกลุ่ม (Block-level)
            let dragEl = null, offset = {{x:0, y:0}};
            document.addEventListener('mousedown', e => {{
                const el = e.target.closest('.draggable');
                if (!el || e.target.isContentEditable) return;
                
                dragEl = el;
                dragEl.classList.add('dragging');
                const rect = el.getBoundingClientRect();
                offset = {{ x: e.clientX - rect.left, y: e.clientY - rect.top }};
                e.preventDefault();
            }});

            document.addEventListener('mousemove', e => {{
                if (!dragEl) return;
                const canvas = dragEl.closest('.page').getBoundingClientRect();
                dragEl.style.left = (e.clientX - canvas.left - offset.x) + 'px';
                dragEl.style.top = (e.clientY - canvas.top - offset.y) + 'px';
            }});

            document.addEventListener('mouseup', () => {{
                if (dragEl) dragEl.classList.remove('dragging');
                dragEl = null;
            }});
        </script>
    </body>
    </html>
    """
    with open(os.path.join(OUTPUT_FOLDER, "index.html"), "w", encoding="utf-8") as f:
        f.write(final_html)
    print(f"🚀 Editor แบบกลุ่มข้อความ (BBox) พร้อมใช้งาน: {OUTPUT_FOLDER}/index.html")

generate_perfect_block_editor(PDF_PATH)