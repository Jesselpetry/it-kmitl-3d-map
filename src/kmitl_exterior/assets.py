"""CC0 files of the model (Poly Haven): photo textures and sky photos.

They live in assets/cc0/, which git ignores. fetch() downloads what is missing, compares the checksum and turns the
sky photos into the EXR files that sky.py uses. The finished .blend carries its own copy, so only a rebuild needs them.
"""
import hashlib
import os
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FOLDER = os.path.join(ROOT, 'assets', 'cc0')
HOST = 'https://dl.polyhaven.org/file/ph-assets/'
# name: (size, md5 of the colour map, md5 of the normal map)
TEXTURES = {
    'asphalt_04': ('2k', 'a9c6f84cfd568368607898351fce9b51', '7c908104ea09ed7749d287a85bdae485'),
    'concrete_floor_worn_001': ('2k', '6a3645f19f2ac4b7f60f43419c5d09ec', '210fbc9fe40492177e79fdb4afda268e'),
    'gravel_embedded_concrete': ('1k', 'd26c9bb1064422c3d9ab609582183c86', '4014cd99672a5b87a9196c9bbc05cb94'),
    'gravel_embedded_concrete_02': ('2k', 'f439d0ea19a7eb905e61a830391b8e84', 'a4c92ad6565fe46874a55ba21ad59112'),
    'brown_mud_leaves_01': ('2k', 'e8b45aee8e00a253eb3a2b08cea89776', 'eb2c704d2889e1e5a53148dc6a2ebdf4'),
    'herringbone_brick_03': ('2k', '208c2931c246a2c636e42a3212c8890a', '12d737aeea364cabcb14773be86b5881'),
    'large_red_bricks': ('1k', 'd3fd2c63cd49fa3be86e0dd5d4b67b7b', '099e9a23e028be31f3f0da40029f66a8'),
    'leafy_grass': ('2k', '8014f4dace676a62ed71b3dd76119dae', 'ea5e91abe01dc5e5d7028c68c3bc9194'),
    'bark_willow_02': ('1k', '384e25dd87b6b606458c9aa5f84735aa', 'eb381e522a4053d6ca4ce7e31c77dcd3'),
    'japanese_zelkova_bark': ('1k', '25c394ed2385374b902da4fa1b92fe4a', '065be9c99779b1f881a12207915df173'),
    'palm_tree_bark': ('1k', 'd9c9ffbc6c32e51f81696416c0fc661e', 'c98b2f2f05b5178b68e74c3272a4fe77'),
}
SKIES = {
    'kloofendal_48d_partly_cloudy_puresky': '28091ec4839b564f57f780c316d6e9fd',
    'table_mountain_2_puresky': '193c95889923a80409b5ff519999c151',
    'belfast_sunset_puresky': '5b41ff9c64101ee024333679d712177a',
    'qwantani_moon_noon_puresky': '8174ecc36765fe3bc6d3873d2bcb9c32',
}


def get(url, path, md5):
    if os.path.exists(path):
        return
    print('download', url, flush=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (asset-fetch)'}), timeout=120) as r:
        data = r.read()
    if hashlib.md5(data).hexdigest() != md5:
        raise RuntimeError(f'wrong checksum: {url}')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path+'.part', 'wb') as f:
        f.write(data)
    os.replace(path+'.part', path)


def fetch():
    """Folders of the textures and of the skies. Runs inside Blender, which brings the image library for the conversion."""
    tex, skies = os.path.join(FOLDER, 'textures'), os.path.join(FOLDER, 'skies')
    for name, (size, *sums) in TEXTURES.items():
        for kind, file, md5 in zip(('diff', 'nor'), ('diff', 'nor_gl'), sums):
            get(f'{HOST}Textures/jpg/{size}/{name}/{name}_{file}_{size}.jpg', os.path.join(tex, f'{name}_{kind}.jpg'), md5)
    import sky
    for key, s in sky.SKIES.items():
        out = os.path.join(skies, f'kmitl_sky_{key}.exr')
        if not os.path.exists(out):
            src = os.path.join(skies, s['src']+'.hdr')
            get(f"{HOST}HDRIs/hdr/8k/{s['src']}_8k.hdr", src, SKIES[s['src']])
            sky.convert(src, out, key)
            os.remove(src)                                  # 70 MB, the EXR replaces it
    return tex, skies
