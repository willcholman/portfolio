"""One-off: convert the gallery artwork to WebP at two sizes.

    python3 tools/optimize_images.py

Reads every *-lg.jpg / *-lg.png / *.gif under assets/img/<project>/ and writes
<name>-lg.webp (max 1600px) and <name>-sm.webp (max 720px) next to it, then
removes the originals it replaced. Logos and the portrait are left alone.
"""
import glob, os, sys
from PIL import Image, ImageSequence

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "img")

def save(im, path, limit, q):
    im = im.copy()
    im.thumbnail((limit, limit), Image.LANCZOS)
    im.save(path, "WEBP", quality=q, method=6)

def main():
    before = after = 0
    for src in sorted(glob.glob(os.path.join(ROOT, "*", "*"))):
        name = os.path.basename(src)
        stem, ext = os.path.splitext(name)
        d = os.path.dirname(src)
        if ext.lower() == ".gif":
            im = Image.open(src)
            frames = [f.convert("RGB") for f in ImageSequence.Iterator(im)]
            durs = [f.info.get("duration", im.info.get("duration", 100)) for f in ImageSequence.Iterator(im)]
            for tag, limit in (("lg", 1080), ("sm", 720)):
                fr = []
                for f in frames:
                    g = f.copy(); g.thumbnail((limit, limit), Image.LANCZOS); fr.append(g)
                out = os.path.join(d, f"{stem}-{tag}.webp")
                fr[0].save(out, "WEBP", save_all=True, append_images=fr[1:], duration=durs, loop=0, quality=72, method=6)
                after += os.path.getsize(out)
            before += os.path.getsize(src); os.remove(src)
        elif stem.endswith("-lg") and ext.lower() in (".jpg", ".png"):
            base = stem[:-3]
            im = Image.open(src)
            im = im.convert("RGBA") if ext.lower() == ".png" else im.convert("RGB")
            save(im, os.path.join(d, base + "-lg.webp"), 1600, 80)
            save(im, os.path.join(d, base + "-sm.webp"), 720, 76)
            for t in ("lg", "sm"):
                after += os.path.getsize(os.path.join(d, f"{base}-{t}.webp"))
                old = os.path.join(d, f"{base}-{t}{ext}")
                if os.path.exists(old):
                    before += os.path.getsize(old); os.remove(old)
    print(f"{before/1e6:.1f} MB -> {after/1e6:.1f} MB")

if __name__ == "__main__":
    main()
