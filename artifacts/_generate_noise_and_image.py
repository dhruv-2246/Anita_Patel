# Generates the load-bearing signal image (img_09.jpg) + all 45 noise files
# into artifacts/files/, completing the 50-file task tree.
import os, random

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pillow_heif
pillow_heif.register_heif_opener()

from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

OUT = os.path.join(os.path.dirname(__file__), "files")
os.makedirs(OUT, exist_ok=True)
random.seed(42)

def font(sz, bold=False):
    for name in (("arialbd.ttf" if bold else "arial.ttf"),
                 "C:/Windows/Fonts/arial.ttf"):
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            continue
    return ImageFont.load_default()

# ---------------------------------------------------------------
# SIGNAL: img_09.jpg  -- printed wireframe + handwritten threshold,
# skewed ~12deg, mild blur, warm light. Value: target >= 75% (Secure Messaging)
# ---------------------------------------------------------------
def make_img_09():
    # white "paper" with a simple wireframe + red margin note
    paper = Image.new("RGB", (1100, 1500), (252, 250, 244))
    d = ImageDraw.Draw(paper)
    d.rectangle([60, 60, 1040, 1440], outline=(210, 205, 195), width=3)
    d.text((90, 90), "Trillium Portal - screen study", font=font(40, True), fill=(40, 40, 40))
    d.text((90, 150), "Secure Messaging", font=font(54, True), fill=(20, 20, 20))
    # wireframe blocks
    d.rectangle([90, 250, 1010, 330], outline=(160, 160, 160), width=2)   # header bar
    d.rectangle([90, 360, 660, 1180], outline=(160, 160, 160), width=2)   # thread list
    d.rectangle([690, 360, 1010, 1180], outline=(160, 160, 160), width=2) # detail pane
    for i in range(6):
        y = 400 + i * 120
        d.line([110, y, 640, y], fill=(200, 200, 200), width=2)
        d.line([110, y + 40, 540, y + 40], fill=(220, 220, 220), width=2)
    # handwritten-style red margin note, top-right quadrant
    note = font(46, True)
    d.text((690, 150), "target >= 75%", font=note, fill=(190, 30, 30))
    d.text((690, 205), "completion", font=note, fill=(190, 30, 30))
    d.text((690, 270), "(not clearing it yet!)", font=font(34), fill=(190, 30, 30))
    d.line([685, 200, 1000, 200], fill=(190, 30, 30), width=3)

    # place on warm desk background, rotate (skew), blur slightly
    bg = Image.new("RGB", (1500, 1900), (120, 96, 66))
    rot = paper.rotate(-12, expand=True, fillcolor=(120, 96, 66))
    bg.paste(rot, (140, 150))
    bg = bg.filter(ImageFilter.GaussianBlur(1.4))
    bg.save(os.path.join(OUT, "img_09.jpg"), "JPEG", quality=82)
    print("wrote img_09.jpg (signal: Secure Messaging, target >= 75%)")

# ---------------------------------------------------------------
# NOISE images: value-inert captioned tiles (jpg + heic)
# ---------------------------------------------------------------
NOISE_IMAGES = [
    ("img_01.jpg", "balcony herb garden\nbasil / mint", (86, 122, 70)),
    ("img_02.jpg", "YMCA basketball\nSaturday", (150, 96, 52)),
    ("img_03.jpg", "Instant Pot dinner\ndal + rice", (170, 120, 60)),
    ("img_04.jpg", "lo-fi playlist\ncover art", (70, 80, 120)),
    ("img_05.jpg", "design book shelf", (110, 95, 80)),
    ("img_06.heic", "weekend trip\ncozy interior", (90, 100, 110)),
    ("img_07.jpg", "Cultural Trail\nmorning run", (80, 110, 90)),
    ("img_08.jpg", "kitchen reno\ninspiration", (130, 130, 120)),
    ("img_10.jpg", "old whiteboard\nsketch", (200, 200, 200)),
    ("img_11.jpg", "recipe card", (210, 195, 160)),
    ("img_12.jpg", "design meetup\nname badge", (60, 70, 90)),
    ("img_13.heic", "blurry street\nphoto", (95, 95, 100)),
    ("img_14.jpg", "Subaru odometer\n22,000 mi", (50, 55, 65)),
    ("img_15.jpg", "herb seed packet", (140, 150, 90)),
]

def make_noise_images():
    for name, caption, color in NOISE_IMAGES:
        im = Image.new("RGB", (900, 700), color)
        d = ImageDraw.Draw(im)
        # subtle texture
        for _ in range(220):
            x, y = random.randint(0, 899), random.randint(0, 699)
            d.point((x, y), fill=tuple(min(255, c + random.randint(-18, 18)) for c in color))
        d.rectangle([30, 30, 870, 670], outline=(255, 255, 255), width=2)
        cy = 300
        for line in caption.split("\n"):
            d.text((60, cy), line, font=font(48, True), fill=(255, 255, 255))
            cy += 64
        path = os.path.join(OUT, name)
        if name.endswith(".heic"):
            im.save(path, format="HEIF", quality=80)
        else:
            im.save(path, "JPEG", quality=80)
        print("wrote", name)

# ---------------------------------------------------------------
# NOISE text / csv
# ---------------------------------------------------------------
TXT = {
"file_01.txt": "Cultural Trail run log\nMon - rest\nTue - 3.1 mi easy\nThu - 3.0 mi, windy\nSat - basketball\nfelt good all week, knee quiet\n",
"file_03.txt": "grocery top-up\n- jasmine rice\n- chicken thighs\n- spinach (cooked)\n- bananas\n- low-acid coffee\n- ginger\n- plain yogurt\n",
"file_04.txt": "bollywood thread w/ Nathan\n- Kal Ho Naa Ho\n- Dil Chahta Hai\n- Zindagi Na Milegi Dobara\n- Gully Boy\nadd more for the next call\n",
"file_05.txt": "Diwali gift box ideas - parents\n- mithai assortment\n- good chai\n- photo print from the spring visit\n- warm socks for dad\nship by early Nov\n",
"file_08.txt": "sunday yoga\n- cat/cow\n- low lunge\n- pigeon (easy)\n- savasana 5 min\n30 min, keep it small\n",
"file_09.txt": "low-acid coffee brands to try\n- Puroast\n- Lifeboost\n- Tieman's\nflat white at home, one cup\n",
"file_10.txt": "packing checklist (old)\n- meds + cooler pack\n- chargers\n- running shoes\n- rain shell\n- snacks (safe)\n",
"file_11.txt": "thread: dinner w/ Leah\nLeah: 3rd Thursday still good?\nme: yes, your pick this time\nLeah: that ramen place, quiet back room\nme: perfect\n",
"file_13.txt": "meal prep - week\nMon: dal + rice\nTue: baked salmon, zucchini\nWed: chicken soup\nThu: leftovers\nFri: light, shot night\n",
"file_14.txt": "watchlist w/ Sylvie\n- Severance\n- The Expanse (rewatch)\n- a cooking show, undecided\n",
"file_15.txt": "note to self\nthe deliberation thing again - circling the same call for days.\nmaybe worth talking to someone. not urgent. revisit.\n",
"file_16.txt": "run podcasts queue\n- Design Matters ep backlog\n- The Verge, latest\n- 99% Invisible\n",
"file_17.txt": "Sylvie bday ideas (April)\n- pottery class together\n- that print she liked\n- weekend cabin, kitchen access\n",
}

CSV = {
"file_02.csv": "date,distance_mi,pace_min_mi,notes\n2026-05-26,3.1,9.4,easy\n2026-05-28,3.0,9.2,windy\n2026-06-02,3.2,9.1,good\n2026-06-04,3.0,9.5,humid\n",
"data_01.csv": "title,author,month_finished\nThe Namesake,Jhumpa Lahiri,2026-05\nThinking Fast and Slow,Daniel Kahneman,2026-04\nThe Design of Everyday Things,Don Norman,2026-03\n",
"data_02.csv": "restaurant,cuisine,visited,quiet_room\nSable & Oak,American,pending,yes\nMilktooth,brunch,2026-04,no\nBluebeard,Italian,2026-03,yes\n",
"data_03.csv": "category,monthly_budget\nmortgage,1340\nHOA,285\ngroceries,380\ndining_out,200\nutilities,165\n",
"data_04.csv": "humira_dose_date,removed_from_fridge\n2026-05-15,yes\n2026-05-29,yes\n2026-06-12,yes\n",
"data_05.csv": "run_date,temp_f,wind_mph,window_ok\n2026-06-02,61,6,yes\n2026-06-04,68,12,marginal\n2026-06-09,59,4,yes\n",
# superseded analytics scratch - prior period, NO in-scope surfaces / graded values
"data_06_old.csv": "surface,completion_rate,period\nLegacy Home,0.74,Q2\nOld Search,0.66,Q2\nLegacy Profile,0.79,Q2\n",
}

def make_text_files():
    for name, body in TXT.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(body)
        print("wrote", name)
    for name, body in CSV.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(body)
        print("wrote", name)

# ---------------------------------------------------------------
# NOISE docx
# ---------------------------------------------------------------
DOCX = {
"doc_01.docx": ("Reading notes - behavioral psychology",
    ["System 1 vs System 2, the anchoring stuff still useful for onboarding flows.",
     "Defaults are quiet power. People rarely change them.",
     "Friction as a design lever - remove it to help, add it to slow a risky action."]),
"doc_02.docx": ("Restaurant shortlist - Sylvie group",
    ["Sable & Oak - quiet back room, can seat 6+",
     "Bluebeard - loud up front, ask for the patio",
     "the ramen place Leah likes - good for smaller nights",
     "rule: nowhere clamorous, the Crohn's hates it"]),
"doc_03.docx": ("Portfolio case study (draft)",
    ["Centerline onboarding redesign, 2021.",
     "Problem, approach, outcome. Needs better before/after framing.",
     "old work, revisit only if I refresh the site."]),
"doc_05.docx": ("Mentorship session notes",
    ["Guest session for the design program.",
     "Topics: critique etiquette, portfolio narrative, saying no to scope creep.",
     "Raj and Tanya could sit in next time."]),
"doc_06.docx": ("Book highlights - The Namesake",
    ["The name as inheritance and burden.",
     "Second-generation distance, the small griefs.",
     "Quiet observation over plot. Lahiri restraint."]),
"doc_08.docx": ("Closed engagement research synthesis",
    ["Old fintech onboarding study, engagement wrapped.",
     "Themes: trust signals, progress clarity, error recovery.",
     "Archived - figures here are historical, do not reuse."]),
"doc_09.docx": ("Personal site copy (draft)",
    ["About: senior UX designer, healthcare + fintech.",
     "Tone: plain, a little dry. No buzzwords.",
     "Update the projects list someday."]),
}

def make_docx_files():
    for name, (title, paras) in DOCX.items():
        doc = Document()
        doc.styles["Normal"].font.name = "Calibri"
        doc.styles["Normal"].font.size = Pt(11)
        h = doc.add_paragraph().add_run(title); h.bold = True; h.font.size = Pt(14)
        for p in paras:
            doc.add_paragraph(p, style="List Bullet")
        doc.save(os.path.join(OUT, name))
        print("wrote", name)

# ---------------------------------------------------------------
# NOISE pdf
# ---------------------------------------------------------------
PDF = {
"file_06.pdf": ["Design Thinking - conference handout", "",
                "Empathize, Define, Ideate, Prototype, Test.",
                "Old talk handout, kept for the diagrams.",
                "Nothing time-sensitive here."],
"file_07.pdf": ["Indy Design Week - flyer", "",
                "Talks, studio crawls, a portfolio night.",
                "Past event, retained for reference."],
"file_18.pdf": ["Fountain Square Diwali - community event", "",
                "Food, music, rangoli for the kids.",
                "Annual, dates vary. Reference only."],
"file_19.pdf": ["Resale receipt - design chair", "",
                "Sold the spare Eames-style chair locally.",
                "Receipt scan, personal records."],
}

def make_pdf_files():
    for name, lines in PDF.items():
        c = canvas.Canvas(os.path.join(OUT, name), pagesize=letter)
        w, h = letter
        y = h - 1.0 * inch
        c.setFont("Helvetica-Bold", 14); c.drawString(1.0*inch, y, lines[0]); y -= 0.4*inch
        c.setFont("Helvetica", 11)
        for ln in lines[1:]:
            c.drawString(1.0*inch, y, ln); y -= 0.28*inch
        c.showPage(); c.save()
        print("wrote", name)

if __name__ == "__main__":
    make_img_09()
    make_noise_images()
    make_text_files()
    make_docx_files()
    make_pdf_files()
    print("done ->", OUT)
