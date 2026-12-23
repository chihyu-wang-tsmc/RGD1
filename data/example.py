#!/usr/bin/env python3
"""讀出一個反應的結構和能障，方向一律以 CSV 為準。

    pip install h5py numpy
    python data/restore.py
    python data/example.py MR_100001_2
"""
import csv
import os
import sys

import h5py
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KCAL = 627.5095  # 1 Hartree = 627.5095 kcal/mol
SYMBOL = {1: "H", 6: "C", 7: "N", 8: "O"}


def load_directions():
    """反應編號 -> (反應物, 產物)，這是作者 2023 年 4 月更正過的方向。"""
    with open(os.path.join(HERE, "DFT_reaction_info.csv"), encoding="utf-8") as f:
        return {r["channel"]: (r["reactant"], r["product"]) for r in csv.DictReader(f)}


def read_reaction(h5, name, directions):
    g = h5[name]
    smiles = [g[k][()].decode() for k in ("Rsmiles", "Psmiles")]
    energy = [float(g[k][()]) for k in ("R_E", "P_E")]
    # h5 有 43,326 筆的 SMILES 和 R_*/P_* 能量正逆向相反，RG/PG 則和 CSV 一致
    if name in directions and tuple(smiles) != directions[name]:
        smiles.reverse()
        energy.reverse()
    ts = float(g["TS_E"][()])
    return {
        "reactant": smiles[0],
        "product": smiles[1],
        "barrier_forward": (ts - energy[0]) * KCAL,
        "barrier_backward": (ts - energy[1]) * KCAL,
        "symbols": [SYMBOL[z] for z in g["elements"][()].tolist()],
        "reactant_xyz": np.array(g["RG"]),  # 未經 DFT 最佳化
        "product_xyz": np.array(g["PG"]),  # 未經 DFT 最佳化
        "ts_xyz": np.array(g["TSG"]),  # B3LYP-D3/TZVP 過渡態
    }


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "MR_100001_2"
    with h5py.File(os.path.join(HERE, "RGD1_CHNO.h5"), "r") as h5:
        r = read_reaction(h5, name, load_directions())
    print(name, r["reactant"], ">>", r["product"])
    print("正向能障 %.2f、逆向能障 %.2f kcal/mol" % (r["barrier_forward"], r["barrier_backward"]))
    print("過渡態結構（Å）：")
    for s, (x, y, z) in zip(r["symbols"], r["ts_xyz"]):
        print("%-2s %12.6f %12.6f %12.6f" % (s, x, y, z))
