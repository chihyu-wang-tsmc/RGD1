# RGD1 資料集

176,992 個有機反應的過渡態、能障與反應焓，含碳、氫、氧、氮，每個反應 4 到 33 個原子，最多 10 個重原子。能量用 B3LYP-D3/TZVP 計算。

這裡是 [figshare 第 9 版](https://doi.org/10.6084/m9.figshare.21066901.v9)的全部五個檔案，內容沒有改過。兩個 HDF5 檔太大，GitHub 放不下，所以用 xz 無損壓縮後切開，要先還原。

## 還原

只需要 Python，不用安裝套件。會多佔約 1.8 GB，完成時會核對 figshare 公布的 MD5：

```bash
python data/restore.py
```

## 內容

| 檔案 | 原始大小 | 說明 |
|---|---|---|
| `RGD1CHNO_AMsmiles.csv` | 61 MB | 176,898 個反應：帶原子編號的 SMILES、正逆向能障、反應焓 |
| `DFT_reaction_info.csv` | 33 MB | 同樣的反應和能量，SMILES 不帶原子編號，多了反應類型 |
| `RandP_smiles.txt` | 4 MB | 136,881 個分子的 SMILES 對應到編號 `molX` |
| `RGD1_CHNO.h5`（要還原） | 1.34 GB | 176,992 個反應的過渡態、反應物、產物結構和能量 |
| `RGD1_RPs.h5`（要還原） | 468 MB | 123,088 個反應物／產物分子各自最佳化後的結構和能量 |

反應編號 `MR_X_Y`：`X` 是反應，`Y` 是構象（0 到 2）。

## 先看這個：h5 有 24.5% 的正逆向和 CSV 相反

作者在 2023 年 4 月公告，最初版本約 24% 的反應正逆向能障顛倒，已經更正。逐筆核對後發現，**更正的是 CSV；`RGD1_CHNO.h5` 從第 1 版到第 9 版 MD5 都一樣，沒有跟著改**：

- 有 43,326 個反應，h5 的 `Rsmiles`／`Psmiles` 和 `R_*`／`P_*` 能量，方向和 CSV 相反。
- 同一批反應的結構 `RG`／`PG` 卻和 CSV 一致，所以在 h5 裡 `RG` 對不上自己的 `Rsmiles`。
- 過渡態的結構和能量（`TSG`、`TS_*`）不受影響。

**做法：方向一律以 CSV 為準。** 只要能障就直接讀 CSV；要從 h5 讀能量，請用 [`example.py`](example.py) 的 `read_reaction`，它會自動轉正。這個讀法算出的能障和 CSV 的 176,898 筆全部相符。

```bash
pip install h5py numpy
python data/example.py MR_100001_2
```

## 欄位

**兩個 CSV**，能量單位都是 kcal/mol（除以 23.06 換算成 eV）：

| 欄位 | 說明 |
|---|---|
| `reaction`／`channel` | 反應編號，也是 h5 的群組名稱 |
| `reactant`、`product` | 反應物、產物的 SMILES |
| `DE_F`、`DE_B` | 正向、逆向能障（電子能量） |
| `DG_F`、`DG_B` | 正向、逆向活化自由能 |
| `DH` | 反應焓（正向） |
| `type` | `Intended` 是原本設定的反應，`xTB-IRC` 是由 GFN2-xTB 的 IRC 找到的反應（只在 `DFT_reaction_info.csv`） |

`RGD1CHNO_AMsmiles.csv` 的原子編號從 1 開始，編號 `i` 就是 h5 裡的第 `i` 個原子（程式索引 `i-1`），全部核對過。

**`RGD1_CHNO.h5`**，能量單位是 Hartree，座標單位是 Å：

| 欄位 | 說明 |
|---|---|
| `elements` | 原子序 |
| `TSG` | 過渡態結構 |
| `RG`、`PG` | 反應物、產物結構，**沒有經過 DFT 最佳化** |
| `TS_E`、`TS_H`、`TS_F` | 過渡態的電子能量、焓、自由能 |
| `R_E`、`R_H`、`R_F`、`P_E`、`P_H`、`P_F` | 反應物、產物的同樣三種能量，由各分子單獨計算後相加 |
| `Rsmiles`、`Psmiles` | 反應物、產物的 SMILES |

**`RGD1_RPs.h5`**，用 `RandP_smiles.txt` 查 SMILES 得到 `molX` 再讀：`DFTG`、`DFT_SPE` 是 DFT 的結構和能量，`xTBG`、`xTB_SPE` 是 GFN2-xTB 的。

## 使用時要注意

- **過渡態的確認方式：** 虛頻數目和 IRC 是在 GFN2-xTB 等級檢查的。到了 DFT 等級，作者用機器學習分類器判斷過渡態是否接到對的兩端，沒有跑 DFT 的 IRC；分類器在小型測試集的精確率是 0.96。
- **沒有頻率資料：** 這五個檔案不含振動頻率，不能直接用來數虛頻。原始輸出檔在 Zenodo（見下方）。
- **CSV 少 94 筆：** h5 有 176,992 個反應，CSV 有 176,898 個，作者沒有說明原因。
- **缺少部分分子：** 有 603 個分子在 `RGD1_RPs.h5` 裡查不到，影響 785 個反應。
- **作者的 `parse_data.py` 有一處筆誤：** `Pmols` 那一行用了 `Rsmiles`，應該是 `Psmiles`。這裡保留原樣，沒有修改。

## 沒有放進來的

作者在 [Zenodo](https://doi.org/10.5281/zenodo.7860446) 另外放了兩個 figshare 沒有的檔案：Gaussian 原始輸出 `RGD1_rawoutput.zip`（28.7 GB）和 `RGD1_uniqueRs.h5`（1.0 GB）。

## 授權與引用

資料採用 CC BY 4.0，全文在 [`LICENSE`](LICENSE)，使用時要標明作者。上一層的程式碼是 GPL-3.0。

- 論文：Zhao, Q., Vaddadi, S. M., Woulfe, M., Ogunfowora, L. A., Garimella, S. S., Isayev, O. & Savoie, B. M. Comprehensive exploration of graphically defined reaction spaces. *Scientific Data* **10**, 145 (2023). https://doi.org/10.1038/s41597-023-02043-z
- 資料：Zhao, Q., Savoie, B., Woulfe, M., Vaddadi, S. M., Ogunfowora, L. A. & Garimella, S. RGD1-CNHO Database. figshare (2022). https://doi.org/10.6084/m9.figshare.21066901.v9
