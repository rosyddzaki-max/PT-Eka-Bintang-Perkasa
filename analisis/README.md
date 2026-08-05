# Analisa Proyek — Perbaikan Rumah Pompa 104 (PT Garam)

**PT Eka Bintang Perkasa (EBP)** · Kontrak No. `004/EBP/VI/2026`

Folder ini berisi hasil analisa menyeluruh atas proyek *Perbaikan Rumah Pompa 104*
milik **PT Garam (Persero)**, disusun dari dua dokumen sumber (lembar *Analisa Proyek*
dan lembar *Cash Flow*) yang ternyata merupakan **dua sudut pandang atas proyek yang sama**.

---

## 📦 Deliverable

| File | Isi |
|------|-----|
| **`Laporan_Analisa_Proyek_Rumah_Pompa_104_PT_Garam.docx`** | Laporan naratif lengkap (10 bab): ringkasan eksekutif, profil proyek, workflow perusahaan konstruksi, RAB vs realisasi, profitabilitas, bobot per scope, Kurva-S, cash flow, rekomendasi efisiensi, kesimpulan. |
| **`Analisa_Proyek_Rumah_Pompa_104_PT_Garam.xlsx`** | Workbook 7 sheet dengan tabel & grafik interaktif: Ringkasan (dashboard KPI), RAB vs Realisasi, Struktur Biaya, Bobot per Scope, Kurva-S, Cash Flow, Efisiensi. |
| `charts/` | Grafik versi PNG (Kurva-S, bobot, komposisi biaya, arus kas). |
| `scripts/` | Script Python untuk regenerasi seluruh deliverable. |

---

## 📊 Ringkasan Temuan

| Indikator | Nilai |
|-----------|-------|
| Nilai Kontrak (pendapatan) | **Rp 185.954.955** |
| Total Biaya (realisasi) | Rp 169.031.915 |
| **Laba Bersih (prognosa)** | **Rp 16.923.040** |
| **Net Margin** | **9,10%** — SEHAT |
| Markup ke subkontrak | 26,48% |
| Status jadwal | **AHEAD ± 1 minggu** |
| Kebutuhan modal kerja puncak | −Rp 42,5 juta (Minggu-1) |

### Kesimpulan
✅ **PROYEK PROFITABLE (UNTUNG).** Laba bersih Rp 16,9 juta (margin 9,10%).

- Model **management-contractor** (disubkontrakkan 100%): risiko rendah, margin dibatasi spread.
- Subkontraktor menyerap **88,98%** biaya dan tetap *on-budget*.
- Satu-satunya *cost overrun* (Rp 2,02 jt / 1,2%) berasal **100% dari soft-cost/operasional** — sepenuhnya dapat diefisienkan.
- Dengan efisiensi soft-cost + biaya keuangan, margin berpotensi naik ke **10,5%–11,5%**.

### Bobot per Scope (basis nilai fisik Rp 147,03 jt)
Mekanikal Pompa **25%** · Struktur & Sipil **22%** · Arsitektur **18%** · Elektrikal **15%** ·
Bongkaran **7%** · Persiapan **5%** · Testing **5%** · Demob **3%**.

---

## 🔁 Cara Regenerasi

```bash
pip install openpyxl python-docx matplotlib
cd scripts
python3 build_charts.py   # buat grafik PNG (dibutuhkan Word)
python3 build_excel.py    # buat workbook Excel
python3 build_word.py      # buat laporan Word (menyematkan grafik)
```

> Catatan: seluruh nilai direkonsiliasi dari dokumen sumber dan sudah *balance*
> (RAB, Realisasi, Cash Flow, Bobot, dan Subkontrak). Angka termasuk PPh.
