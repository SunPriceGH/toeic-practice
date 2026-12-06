"""Extract all 60 Part 1 photos from the specified 150-page ETS 2023 scan."""
import hashlib
import sys
import zipfile
from pathlib import Path

import fitz

SHA256 = 'd4c128d7ffcf716e8b36da4d109dd472dc772c703922707411521bebf4c80423'
# Rectangles measured on the 512 x 512 page previews, two photos per page.
BOXES = [
 [(147,38,354,256),(87,291,404,454),(102,38,419,205),(102,241,418,407),(92,38,409,206),(92,241,409,407)],
 [(151,40,359,237),(91,272,408,439),(96,39,412,206),(95,241,412,407),(89,37,406,205),(90,239,407,406)],
 [(143,39,351,237),(90,271,407,438),(152,38,360,235),(152,269,360,468),(89,40,406,207),(90,242,406,408)],
 [(144,39,351,236),(145,262,352,459),(145,37,352,235),(145,260,352,458),(91,39,408,207),(91,242,408,408)],
 [(141,41,348,238),(93,273,410,440),(156,40,351,246),(95,280,411,447),(91,39,407,207),(146,242,353,439)],
 [(91,38,407,206),(91,240,408,407),(98,36,415,204),(158,238,354,445),(151,40,346,247),(89,281,406,449)],
 [(139,38,347,253),(93,289,410,455),(155,38,351,245),(94,278,410,445),(89,37,406,206),(144,240,351,438)],
 [(89,39,406,206),(89,241,406,407),(99,37,415,205),(99,239,415,406),(91,39,408,206),(92,241,408,407)],
 [(88,37,405,205),(89,241,406,407),(99,36,416,204),(99,239,415,406),(142,38,350,237),(90,270,406,437)],
 [(138,39,345,237),(138,262,345,459),(98,38,415,205),(98,240,415,406),(90,37,406,206),(90,240,407,406)],
]

def main():
    if len(sys.argv) > 1:
        src = Path(sys.argv[1])
    else:
        from tkinter import Tk, filedialog
        root = Tk(); root.withdraw()
        selected = filedialog.askopenfilename(title='Select Listening TOEIC 2023.pdf', filetypes=[('PDF','*.pdf')])
        root.destroy()
        if not selected:
            return
        src = Path(selected)
    with src.open('rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != SHA256:
        raise SystemExit('Wrong PDF: select the exact 150-page Listening TOEIC 2023.pdf uploaded to ChatGPT.')
    out = src.with_name('EngCore_ETS2023_Part1_60_Photos.zip')
    prefix = 'storage/app/private/toeic_images/ETS_2023_LC/'
    with fitz.open(src) as pdf:
        assert len(pdf) == 150
        with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
            for t, boxes in enumerate(BOXES, 1):
                for q, (x0,y0,x1,y1) in enumerate(boxes,1):
                    page=pdf[22+13*(t-1)+(q-1)//2]
                    w,h=page.rect.width,page.rect.height
                    clip=fitz.Rect((x0-1)*w/512,(y0-1)*h/512,(x1+1)*w/512,(y1+1)*h/512)
                    name=f'ETS_2023_LC_Test_{t:02d}_Part1_Q{q:02d}.png'
                    z.writestr(prefix+name,page.get_pixmap(dpi=300,clip=clip,alpha=False).tobytes('png'))
                print(f'Test {t:02d}: 6 photos', flush=True)
    with zipfile.ZipFile(out) as z:
        assert len(z.namelist())==60 and len(set(z.namelist()))==60 and z.testzip() is None
    print(f'OK: 60/60 PNG files. ZIP: {out}')

if __name__ == '__main__':
    main()
