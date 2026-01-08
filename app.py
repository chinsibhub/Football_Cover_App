import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import os
from io import BytesIO

# --- 1. ตั้งค่าหน้าเว็บ ---
st.set_page_config(page_title="Morroc Cover Gen", layout="wide")
st.markdown("""
<style>
    .block-container {padding-top: 1rem;} 
    div.stButton > button:first-child {
        width: 100%;
        height: 60px;
        font-size: 24px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. ฟังก์ชันช่วยโหลดของ ---
def load_image(path, size=None):
    if os.path.exists(path):
        img = Image.open(path).convert("RGBA")
        if size:
            img.thumbnail(size, Image.Resampling.LANCZOS)
        return img
    return None

def get_files(folder):
    if not os.path.exists(folder): return []
    return sorted([f.split('.')[0] for f in os.listdir(folder) if f.endswith(('.png', '.jpg'))])

# --- 3. จัดหน้าจอ 2 ฝั่ง ---
col_controls, col_preview = st.columns([1, 2.5])

# ==========================================
# ฝั่งซ้าย: แผงควบคุม
# ==========================================
with col_controls:
    st.header("🛠️ ตั้งค่าข้อมูล")
    
    # 1. ข้อมูลฝั่งขวา (ลีก)
    st.subheader("👉 ข้อมูลฝั่งขวา (Right)")
    league_name = st.text_input("ชื่อลีก", "พรีเมียร์ลีก")
    season_text = st.text_input("ฤดูกาล", "2025/26")
    
    # 2. ข้อมูลฝั่งซ้าย (นัดที่)
    st.subheader("👈 ข้อมูลฝั่งซ้าย (Left)")
    match_no = st.text_input("รายละเอียด", "นัด ")
    
    # 3. เลือกคู่แข่งขัน
    st.markdown("---")
    st.subheader("⚔️ คู่แข่งขัน")
    team_files = get_files("assets/logos")
    if not team_files: team_files = ["No Logo Found"]
    
    home_name = st.selectbox("🏠 ทีมเหย้า", team_files, index=0)
    default_away = 1 if len(team_files) > 1 else 0
    away_name = st.selectbox("✈️ ทีมเยือน", team_files, index=default_away)

    # 4. จูนแต่ง
    st.markdown("---")
    with st.expander("🎨 จูนสีและตำแหน่ง"):
        offset_y = st.slider("ขยับโลโก้ทีม ขึ้น-ลง", -50, 50, 0)
        text_color = st.color_picker("สีตัวหนังสือ", "#2c1e4a")

# ==========================================
# ฝั่งขวา: พรีวิว & ประมวลผล
# ==========================================
with col_preview:
    st.subheader("👁️ Preview (Realtime)")
    
    # --- เริ่มวาดรูป ---
    template_path = "cover_template.png"
    W, H = 1920, 1080
    
    if os.path.exists(template_path):
        canvas = Image.open(template_path).convert("RGBA")
        canvas = canvas.resize((W, H))
    else:
        st.error(f"❌ ไม่เจอไฟล์ {template_path}")
        canvas = Image.new("RGBA", (W, H), "lightgray")

    draw = ImageDraw.Draw(canvas)

    # --- 1. วางโลโก้ทีม ---
    logo_size = (500, 500)
    base_y_logo = 290 + offset_y 
    
    # Home (Left Logo)
    img_home = load_image(f"assets/logos/{home_name}.png", logo_size)
    if img_home:
        canvas.paste(img_home, (250, base_y_logo), img_home)
        
    # Away (Right Logo)
    img_away = load_image(f"assets/logos/{away_name}.png", logo_size)
    if img_away:
        canvas.paste(img_away, (1170, base_y_logo), img_away)

    # --- 2. วางตัวหนังสือ (Fonts) ---
    try:
        font_main = ImageFont.truetype("assets/fonts/Prompt-Bold.ttf", 60)
        font_sub = ImageFont.truetype("assets/fonts/Prompt-Medium.ttf", 45) # ฟอนต์รองสำหรับฤดูกาล
    except:
        font_main = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # --- 3. เขียนข้อความ (Core Logic) ---
    # จุดกึ่งกลางแนวตั้งของ Text (ให้ตรงกับโลโก้ Morroc)
    text_y_center = 900
    
    # ----------------------------------------------------
    # A. ฝั่งซ้ายของโลโก้: "นัดที่" (ชิดขวา วิ่งเข้าหาโลโก้)
    # ----------------------------------------------------
    # X=830 (ถอยจากกึ่งกลาง 960 มาทางซ้าย 130px)
    # Anchor="rm" (Right Middle) -> จุดจบของตัวหนังสืออยู่ที่ 830
    draw.text((830, text_y_center), match_no, font=font_main, fill=text_color, anchor="rm")

    # ----------------------------------------------------
    # B. ฝั่งขวาของโลโก้: "ชื่อลีก" + "ฤดูกาล" (ชิดซ้าย ออกจากโลโก้)
    # ----------------------------------------------------
    # X=1090 (บวกจากกึ่งกลาง 960 ไปทางขวา 130px)
    # Anchor="lm" (Left Middle) -> จุดเริ่มของตัวหนังสืออยู่ที่ 1090
    
    # ชื่อลีก (ขยับขึ้นนิดนึง -25px)
    draw.text((1090, text_y_center - 25), league_name, font=font_main, fill=text_color, anchor="lm")
    
    # ฤดูกาล (ขยับลงมา +30px)
    draw.text((1090, text_y_center + 30), season_text, font=font_sub, fill=text_color, anchor="lm")

    # --- แสดงผล ---
    st.image(canvas, use_container_width=True)
    
    # --- เตรียมโหลด ---
    buf = BytesIO()
    # แปลงเป็น RGB ก่อนบันทึก ไม่งั้น Error
    canvas.convert("RGB").save(buf, format="JPEG", quality=95)
    byte_im = buf.getvalue()

    # ชื่อไฟล์
    safe_season = season_text.replace("/", "_").replace(" ", "")
    file_name = f"{home_name}_vs_{away_name}_{safe_season}.jpg"

    st.download_button(
        label=f"📥 ดาวน์โหลด: {file_name}",
        data=byte_im,
        file_name=file_name,
        mime="image/jpeg",
        type="primary"
    )