# Shrinks the textures inside the models in assets/real/ so that the game loads faster.
#
#   python3 blender/shrink.py          (needs Pillow; run once after blender/realistic.py)
#
# Colour textures of things seen from close up keep 1024 pixels, everything else is halved to 512 pixels,
# and all textures are stored as JPEG. Running it twice on the same files compresses them twice and costs
# quality, so always run blender/realistic.py first.

import glob
import io
import json
import os
import struct

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOSE = ("rifle.glb", "rifle_smallbore.glb", "stand.glb", "stand_range.glb")   # seen from close up
QUALITY = 74


def shrink(path):
    raw = open(path, "rb").read()
    json_len = struct.unpack("<I", raw[12:16])[0]
    gltf = json.loads(raw[20:20 + json_len])
    start = 20 + json_len + 8
    views = gltf["bufferViews"]
    chunks = [raw[start + v.get("byteOffset", 0):start + v.get("byteOffset", 0) + v["byteLength"]] for v in views]
    close = os.path.basename(path) in CLOSE
    for image in gltf.get("images", []):
        i = image["bufferView"]
        im = Image.open(io.BytesIO(chunks[i]))
        colour = "diff" in image.get("name", "")
        size = 1024 if close and colour else 512
        if max(im.size) > size:
            im = im.resize((size, round(size * im.size[1] / im.size[0])), Image.LANCZOS)
        out = io.BytesIO()
        if im.mode in ("RGBA", "LA", "P") and im.convert("RGBA").getextrema()[3][0] < 255:
            im.save(out, "PNG", optimize=True)                     # really transparent: stays PNG
            image["mimeType"] = "image/png"
        else:
            im.convert("RGB").save(out, "JPEG", quality=QUALITY, optimize=True)
            image["mimeType"] = "image/jpeg"
        chunks[i] = out.getvalue()
    body = bytearray()
    for v, c in zip(views, chunks):
        body += b"\0" * (-len(body) % 4)
        v["byteOffset"] = len(body)
        v["byteLength"] = len(c)
        body += c
    body += b"\0" * (-len(body) % 4)
    gltf["buffers"][0]["byteLength"] = len(body)
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    total = 12 + 8 + len(text) + 8 + len(body)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(text), b"JSON") + text)
        f.write(struct.pack("<I4s", len(body), b"BIN\0") + bytes(body))
    return len(raw), total


for path in sorted(glob.glob(os.path.join(ROOT, "assets", "real", "*.glb"))):
    before, after = shrink(path)
    print("%-22s %5d k -> %5d k" % (os.path.basename(path), before // 1024, after // 1024))

# The fir atlas is rendered as PNG; the game loads it as WebP, which is a quarter of the size.
firs = os.path.join(ROOT, "assets", "real", "firs.png")
if os.path.exists(firs):
    Image.open(firs).save(firs[:-4] + ".webp", "WEBP", quality=82, method=6)
    os.remove(firs)
    print("firs.png -> firs.webp")
