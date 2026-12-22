#!/usr/bin/env python3
"""Lightweight manifest + contact sheets for downloaded 2D anime assets.
Sequential, one image at a time; reads zip central directories only,
extracts nothing except single neutral previews into memory.
"""
import csv, gc, glob, io, json, os, zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/motion_bank")
TIER1 = os.path.join(ROOT, "asset_2d_tier1")
RESTR = os.path.join(ROOT, "asset_2d_restricted")
OUT = os.path.join(ROOT, "asset_2d_manifest")
os.makedirs(OUT, exist_ok=True)

ARCALUNE_NAMES = {
    "lala": "Nanami Lala", "sena": "Shimotsuki Sena", "misaki": "Katagiri Misaki",
    "mirei": "Kozuki Mirei", "miru": "Watanuki Miru", "rui": "Hibino Rui",
    "yui": "Mashiba Yui", "nina": "Sumikawa Nina", "kaoru": "Fumino Kaoru",
    "rino": "Komaki Rino", "hina": "Hodaka Hina", "kaname": "Fujishiro Kaname",
    "kohaku": "Komori Kohaku", "minto": "Chigusa Minto", "mia": "Akemiya Mia",
    "niko": "Kurebayashi Niko", "minamo": "Awase Minamo", "mieru": "Hachiya Mieru",
    "ruri": "Aimori Ruri", "meru": "Amamiya Meru", "yura": "Shirakumo Yura",
}

rows = []          # manifest rows
tier1_cells = []   # (label, loader) loader returns PIL Image or None
restr_cells = []

def mb(n): return round(n / 1048576, 1)

# ---- Arcalune: 21 zips, neutral composite = 表情/ふつう/ふつう.png ----
for p in sorted(glob.glob(os.path.join(TIER1, "arcalune", "*.zip"))):
    slug = os.path.basename(p).split("-01-")[0]
    with zipfile.ZipFile(p) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        png = sum(1 for n in names if n.lower().endswith(".png"))
        psd = sum(1 for n in names if n.lower().endswith(".psd"))
        poses = sorted({n.split("/")[2] for n in names if "/表情/" in n and len(n.split("/")) > 3})
        neutral = [n for n in names if n.endswith("/表情/ふつう/ふつう.png")]
    name = ARCALUNE_NAMES.get(slug, slug)
    rows.append(dict(source="Arcalune", character=name, tier="1-san-xuat",
                     path=os.path.relpath(p, ROOT), format="zip(PSD+PNG)",
                     size_mb=mb(os.path.getsize(p)),
                     contents=f"{png} PNG, {psd} PSD, {len(poses)} pose x 11 bieu cam + layer mat/mieng",
                     license="Thuong mai duoc (nhan vat goc); khong phan phoi lai PSD/PNG doc lap",
                     use="thoai/bieu cam/cast phu", status="du, chua giai nen"))
    def load(p=p, neutral=neutral):
        if not neutral: return None
        with zipfile.ZipFile(p) as z:
            return Image.open(io.BytesIO(z.read(neutral[0]))).convert("RGBA")
    tier1_cells.append((f"A:{name}", load))

# ---- Broadside: 16 chars extracted ----
sprites = os.path.join(TIER1, "broadside", "extracted", "sprites")
for d in sorted(glob.glob(os.path.join(sprites, "*"))):
    if not os.path.isdir(d): continue
    char = os.path.basename(d).rsplit("-Broadside-", 1)[0]
    files = os.listdir(d)
    rows.append(dict(source="Broadside 2037", character=char, tier="1-san-xuat",
                     path=os.path.relpath(d, ROOT), format="PNG nen trong",
                     size_mb=mb(sum(os.path.getsize(os.path.join(d, f)) for f in files)),
                     contents=f"{len(files)} PNG (full/waist/portrait x 6 bieu cam)",
                     license="CC0 1.0", use="thoai/bieu cam/cast phu",
                     status="du, da giai nen"))
    neutral = os.path.join(d, "full-neutral.png")
    tier1_cells.append((f"B:{char}", (lambda f=neutral: Image.open(f).convert("RGBA")) if os.path.exists(neutral) else (lambda: None)))

# ---- Sutemo: 4 PSD packs, no preview rendered (RAM) ----
for p in sorted(glob.glob(os.path.join(TIER1, "sutemo", "*"))):
    if not (p.endswith(".zip") or p.endswith(".psd")): continue
    label = os.path.basename(p).split("__")[0]
    rows.append(dict(source="Sutemo", character=label, tier="1-san-xuat",
                     path=os.path.relpath(p, ROOT), format="PSD modular",
                     size_mb=mb(os.path.getsize(p)),
                     contents="1 PSD modular (toc/outfit/bieu cam theo mo ta nguon, chua audit layer)",
                     license="Thuong mai/video duoc; khong ban lai sprite, khong lam character creator",
                     use="thoai/bieu cam/cast phu (ban than)", status="du file, chua render preview"))

# ---- Inochi2D ----
p = os.path.join(TIER1, "inochi2d", "example-models.zip")
if os.path.exists(p):
    with zipfile.ZipFile(p) as z:
        names = [i.filename for i in z.infolist()]
    for char in ("Aka", "Midori"):
        rows.append(dict(source="Inochi2D example-models", character=char, tier="1-san-xuat",
                         path=os.path.relpath(p, ROOT), format="INX rig + PSD nguon",
                         size_mb=mb(os.path.getsize(p)),
                         contents="; ".join(n for n in names if char.lower() in n.lower()),
                         license="CC BY 4.0", use="rig thoai test", status="du file, chua render preview"))

# ---- Pink Sakura: missing ----
rows.append(dict(source="Pink Sakura (live2d-agent-kit)", character="Pink Sakura", tier="1-san-xuat",
                 path="asset_2d_tier1/pink_sakura/", format="-", size_mb=0,
                 contents="repo tra 404 khi tai 2026-12-20",
                 license="CC BY 4.0 (theo bao cao truoc)", use="rig thoai test",
                 status="CHUA TAI DUOC"))

# ---- LivLiv: 23, restricted ----
idx = json.load(open(os.path.join(RESTR, "livliv-player", "characters", "index.json")))
for e in idx:
    cid, name = e["id"], e["name"]
    special = e.get("credit", "")
    lic = special if special else "Han che: cam bao luc, train AI, generate nhan vat khac; credit khi dung ca nhan thuong mai"
    rows.append(dict(source="LivLiv Player", character=f"{name} ({cid})", tier="han-che",
                     path=f"asset_2d_restricted/livliv-player/characters/{cid}/",
                     format="model.json + textures + cover.webp", size_mb="",
                     contents="rig tho/chop/nhin/noi/lip-sync (theo repo)",
                     license=lic, use="dieu chinh cach dung: tham khao/test truoc; dung san xuat/dau kiem/ref pi-H3 thi phai chap nhan rui ro giay phep",
                     status="du"))
    cover = os.path.join(RESTR, "livliv-player", "characters", cid, "cover.webp")
    flag = "*" if special else ""
    restr_cells.append((f"L:{name}{flag}", (lambda f=cover: Image.open(f).convert("RGBA")) if os.path.exists(cover) else (lambda: None)))

# ---- Inkinesis: 30 rigs, restricted ----
for prev in sorted(glob.glob(os.path.join(RESTR, "inkinesis", "example-avatars", "previews", "*.webp"))):
    stem = os.path.splitext(os.path.basename(prev))[0]
    rigdir = os.path.join(RESTR, "inkinesis-rigs", stem)
    files = os.listdir(rigdir) if os.path.isdir(rigdir) else []
    rows.append(dict(source="Inkinesis", character=stem, tier="han-che",
                     path=os.path.relpath(rigdir, ROOT), format="INP + Live2D zip",
                     size_mb=mb(sum(os.path.getsize(os.path.join(rigdir, f)) for f in files)) if files else 0,
                     contents=", ".join(sorted(files)) or "thieu",
                     license="Khong co quyen asset mau; chi test noi bo",
                     use="dieu chinh cach dung: nghien cuu/test rig truoc; dung san xuat thi phai chap nhan rui ro khong co quyen asset",
                     status="du 2/2, SHA-256 khop (log resume)" if len(files) == 2 else f"chi co {len(files)} file"))
    restr_cells.append((f"I:{stem[3:]}", lambda f=prev: Image.open(f).convert("RGBA")))

# ---- write CSV ----
csv_path = os.path.join(OUT, "MANIFEST_asset2d.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

# ---- contact sheets, sequential ----
def sheet(cells, cols, cell_w, img_h, title, out_name):
    label_h, head_h = 26, 44
    rows_n = (len(cells) + cols - 1) // cols
    W, H = cols * cell_w, head_h + rows_n * (img_h + label_h)
    canvas = Image.new("RGB", (W, H), (32, 34, 40))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    draw.text((12, 10), title, fill=(255, 255, 255), font=font)
    ok = 0
    for i, (label, loader) in enumerate(cells):
        x = (i % cols) * cell_w; y = head_h + (i // cols) * (img_h + label_h)
        draw.rectangle([x + 2, y + 2, x + cell_w - 3, y + img_h - 2], fill=(235, 236, 240))
        try:
            im = loader()
        except Exception:
            im = None
        if im is not None:
            im.thumbnail((cell_w - 8, img_h - 6))
            canvas.paste(im, (x + (cell_w - im.width) // 2, y + (img_h - im.height) // 2), im if im.mode == "RGBA" else None)
            im.close(); ok += 1
        else:
            draw.text((x + 8, y + img_h // 2), "no preview", fill=(180, 0, 0), font=small)
        draw.text((x + 5, y + img_h + 4), label[:30], fill=(255, 255, 255), font=small)
        if i % 10 == 9: gc.collect()
    out = os.path.join(OUT, out_name)
    canvas.save(out, optimize=True)
    print(out_name, canvas.size, f"{ok}/{len(cells)} preview", mb(os.path.getsize(out)), "MB")
    return ok

ok1 = sheet(tier1_cells, 6, 230, 330, "TIER 1 san xuat: A=Arcalune(21) B=Broadside CC0(16) - Sutemo/Inochi2D chua co preview PSD",
            "contact_sheet_tier1.png")
ok2 = sheet(restr_cells, 7, 210, 290, "CAN DIEU CHINH CACH DUNG (giay phep): L=LivLiv(23,*=rieng) I=Inkinesis(30)",
            "contact_sheet_restricted.png")

# ---- summary MD ----
from collections import Counter
cnt = Counter((r["source"], r["tier"]) for r in rows)
lines = ["# Manifest asset nhan vat anime 2D (ban nhe, khong giai nen hang loat)",
         "", "Ngay: 2026-12-20. Du lieu chi tiet tung nhan vat: `MANIFEST_asset2d.csv`.",
         "Contact sheet: `contact_sheet_tier1.png`, `contact_sheet_restricted.png`.", "",
         "## Tong ket theo nguon", ""]
for (src, tier), n in sorted(cnt.items()):
    lines.append(f"- {src} [{tier}]: {n} muc")
lines += ["", "## Diem yeu / chua xong (noi thang)", "",
          "- Pink Sakura chua tai duoc (repo 404).",
          "- Sutemo (4 PSD) va Inochi2D Aka/Midori chua render preview, chua audit layer PSD de tiet kiem RAM; moi xac nhan file ton tai + dung luong.",
          "- Arcalune/Broadside preview la 1 pose neutral/nhan vat; chua cham chat luong can mat tung nhan vat.",
          "- Khong loai nguon nao theo nguyen tac Steven chot 2026-12-20 (khong loai cai gi ca, ve dieu chinh thoi): LivLiv/Inkinesis giu trong hop cong cu, chi dieu chinh cach dung/thu tu uu tien theo rui ro giay phep (LivLiv cam bao luc + generate nhan vat khac, Inkinesis khong cap quyen asset mau).",
          "- Khong nguon nao trong kho nay giai quyet dau kiem/hanfu/hanh dong toan than; phan do van pi-H3/VRM/tu tao.",
          f"- Preview dung duoc: tier1 {ok1}/{len(tier1_cells)}, han che {ok2}/{len(restr_cells)}."]
md = os.path.join(OUT, "MANIFEST_asset2d.md")
open(md, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("rows", len(rows), "csv", csv_path)
print("\n".join(lines))
