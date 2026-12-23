#!/usr/bin/env python3
"""把分割的壓縮檔還原成作者的原始 HDF5 檔，並核對 figshare 公布的 MD5。

只用 Python 標準函式庫，Windows、macOS、Linux 都能跑：
    python data/restore.py            # 還原到 data/
    python data/restore.py 輸出資料夾
"""
import glob
import hashlib
import lzma
import os
import sys

# 檔名: (大小, MD5)，出自 https://doi.org/10.6084/m9.figshare.21066901.v9
PACKED = {
    "RGD1_CHNO.h5": (1340003744, "d31869ebccf4313c429f82694b7bb3a0"),
    "RGD1_RPs.h5": (467575944, "ec0bdb153e29e1fb33fcd3ec1ad96f8f"),
}
PLAIN = {
    "RGD1CHNO_AMsmiles.csv": (60724906, "66aa145ff7f2419b2d2f51ee27ae159d"),
    "DFT_reaction_info.csv": (33353396, "28e10dbc4ed12f497e4d46e12abcb983"),
    "RandP_smiles.txt": (4174042, "68f81e1588376aa554ebe4e852877ad5"),
}

here = os.path.dirname(os.path.abspath(__file__))
out_dir = sys.argv[1] if len(sys.argv) > 1 else here
os.makedirs(out_dir, exist_ok=True)


def check(name, want_size, want_md5):
    digest = hashlib.md5()
    path = os.path.join(here, name)
    with open(path, "rb") as src:
        for chunk in iter(lambda: src.read(1 << 20), b""):
            digest.update(chunk)
    if os.path.getsize(path) != want_size or digest.hexdigest() != want_md5:
        sys.exit("檔案不完整：" + name + " 的大小或 MD5 不符，請重新 clone")
    print("MD5 相符：", name)


def restore(name, want_size, want_md5):
    parts = sorted(glob.glob(os.path.join(here, name + ".xz.part*")))
    if not parts:
        sys.exit("找不到分割檔 " + name + ".xz.part*")
    out = os.path.join(out_dir, name)
    tmp = out + ".tmp"
    decoder = lzma.LZMADecompressor()
    digest = hashlib.md5()
    size = 0
    try:
        with open(tmp, "wb") as dst:
            for part in parts:
                print("讀取", os.path.basename(part), flush=True)
                with open(part, "rb") as src:
                    for chunk in iter(lambda: src.read(1 << 20), b""):
                        data = decoder.decompress(chunk)
                        dst.write(data)
                        digest.update(data)
                        size += len(data)
        ok = decoder.eof and size == want_size and digest.hexdigest() == want_md5
    except (lzma.LZMAError, EOFError):
        ok = False
    if not ok:
        os.remove(tmp)
        sys.exit("還原失敗：" + name + " 的大小或 MD5 不符，請確認分割檔都下載完整")
    os.replace(tmp, out)
    print("完成，MD5 相符：", out)


for name, (size, md5) in PLAIN.items():
    check(name, size, md5)
for name, (size, md5) in PACKED.items():
    restore(name, size, md5)
