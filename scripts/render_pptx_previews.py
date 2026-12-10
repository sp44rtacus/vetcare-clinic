from pathlib import Path
import sys
import win32com.client
import fitz
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PPTX_PATH = ROOT / "presentation" / "Project_Presentation.pptx"
PDF_PATH = ROOT / "presentation" / "Project_Presentation_preview.pdf"
DIAGRAMS_DIR = ROOT / "docs" / "diagrams"


def export_pdf() -> None:
    ppt = win32com.client.Dispatch("PowerPoint.Application")
    pres = None
    try:
        pres = ppt.Presentations.Open(str(PPTX_PATH), WithWindow=False)
        pres.SaveAs(str(PDF_PATH), 32)  # 32 = ppSaveAsPDF
    finally:
        if pres is not None:
            pres.Close()
        ppt.Quit()


def render_pngs() -> list[Path]:
    doc = fitz.open(str(PDF_PATH))
    paths: list[Path] = []
    for i, page in enumerate(doc, start=1):
        pix = page.get_pixmap(dpi=150)
        out_path = DIAGRAMS_DIR / f"day15_slide_{i:02d}.png"
        pix.save(str(out_path))
        paths.append(out_path)
    doc.close()
    return paths


def make_grid(paths: list[Path]) -> Path:
    cols = 3
    rows = (len(paths) + cols - 1) // cols
    thumb_w, thumb_h = 480, 270
    pad = 16
    header_h = 56
    canvas_w = pad + cols * (thumb_w + pad)
    canvas_h = header_h + pad + rows * (thumb_h + 26 + pad)
    canvas = Image.new("RGB", (canvas_w, canvas_h), (241, 245, 249))
    draw = ImageDraw.Draw(canvas)
    try:
        title_font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
        cap_font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14)
    except OSError:
        title_font = ImageFont.load_default()
        cap_font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "VetCare v1.0.0 — Обзор всех 15 слайдов презентации защиты",
        fill=(15, 23, 42),
        font=title_font,
    )
    for idx, p in enumerate(paths):
        r, c = divmod(idx, cols)
        x = pad + c * (thumb_w + pad)
        y = header_h + pad + r * (thumb_h + 26 + pad)
        with Image.open(p) as im:
            im_resized = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            canvas.paste(im_resized, (x, y))
        draw.rectangle([x, y, x + thumb_w, y + thumb_h], outline=(148, 163, 184), width=2)
        draw.text((x + 4, y + thumb_h + 4), f"Слайд {idx + 1}", fill=(51, 65, 85), font=cap_font)

    grid_path = DIAGRAMS_DIR / "day15_slides_overview.png"
    canvas.save(str(grid_path))
    return grid_path


if __name__ == "__main__":
    export_pdf()
    slide_paths = render_pngs()
    grid = make_grid(slide_paths)
    # Remove temporary preview pdf
    if PDF_PATH.exists():
        PDF_PATH.unlink()
    print(f"Rendered {len(slide_paths)} slides and grid: {grid}")
