"""Pack each app's Synty-derived files into <app>/assets.js for publishing.

The models, textures and renders made from the licensed Synty POLYGON pack are bundled,
compressed and XOR-scrambled, so the published repo holds no ready-to-open .glb or .png
of them. Each page reverses this in the browser (the unpack script in its index.html).
This deters casual downloading only: anything a browser can display, a determined person
can still capture.

The bundle is a JS file (window.ASSETS_PACK = base64) rather than a .bin, so it loads with a
<script> tag on hosts that block fetch() of a page's own files.

Bundle layout before scrambling: uint32 LE header length, JSON header
{name: [offset, length, mime]}, then the files' bytes. The whole thing is zlib-compressed,
then XOR'd with an xorshift32 keystream.

Run from the project root after rebuilding any asset:  python3 tools/pack_assets.py
"""
import base64, glob, json, os, struct, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 0x7A3C91E5  # must match the seed in each page's unpack script

# app folder -> {name in the bundle: path inside the app folder}
def gear_files():
    d = os.path.join(ROOT, 'gear_resist')
    files = {'hero.glb': 'src/hero.glb'}
    for p in sorted(glob.glob(os.path.join(d, 'src/tex/*.png'))):
        files['tex/' + os.path.basename(p)] = os.path.relpath(p, d)
    for p in sorted(glob.glob(os.path.join(d, 'icons/*.png'))):
        files['icons/' + os.path.basename(p)] = os.path.relpath(p, d)
    return files

APPS = {
    'gear_resist': gear_files(),
    'gem_sockets': {'sword.png': 'sword.png'},
    'gem_crit': {'sword.png': 'sword.png'},
    'gem_three': {'sword.png': 'sword.png'},
    'shield_block': {'shield.png': 'shield.png'},
    'armor_ehp': {'armor.png': 'armor.png'},
}
MIME = {'.png': 'image/png', '.glb': ''}   # '' = hand the page an ArrayBuffer


def keystream(n, seed=SEED):
    """xorshift32 bytes; mirrored exactly by the unpack script in each page."""
    x, out = seed & 0xFFFFFFFF, bytearray(n)
    for i in range(n):
        x ^= (x << 13) & 0xFFFFFFFF; x ^= x >> 17; x ^= (x << 5) & 0xFFFFFFFF
        out[i] = x & 0xFF
    return out


def pack(app, files):
    d = os.path.join(ROOT, app)
    head, body, off = {}, bytearray(), 0
    for name, rel in files.items():
        b = open(os.path.join(d, rel), 'rb').read()
        head[name] = [off, len(b), MIME[os.path.splitext(name)[1]]]
        body += b; off += len(b)
    h = json.dumps(head, separators=(',', ':')).encode()
    data = zlib.compress(struct.pack('<I', len(h)) + h + bytes(body), 9)
    ks = keystream(len(data))
    scr = bytes(a ^ b for a, b in zip(data, ks))
    out = os.path.join(d, 'assets.js')
    with open(out, 'w') as f:
        f.write('window.ASSETS_PACK="' + base64.b64encode(scr).decode() + '";\n')
    print(f'{app}: {len(files)} files, {off} bytes -> assets.js {os.path.getsize(out)} bytes')


if __name__ == '__main__':
    for app, files in APPS.items():
        pack(app, files)
