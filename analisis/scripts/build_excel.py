# -*- coding: utf-8 -*-
"""
Analisa Proyek Perbaikan Rumah Pompa 104 - PT Garam
PT Eka Bintang Perkasa (EBP)
Workbook Excel: RAB vs Realisasi, Struktur Biaya, Bobot per Scope, Kurva-S,
Cash Flow, Profitabilitas & Rekomendasi Efisiensi.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, NamedStyle
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, BarChart, Reference, Series
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.axis import ChartLines
from openpyxl.drawing.line import LineProperties

import os
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                     "Analisa_Proyek_Rumah_Pompa_104_PT_Garam.xlsx"))

# ============================================================
# PALET WARNA KORPORAT EBP
# ============================================================
NAVY      = "1F3864"   # header utama
BLUE      = "2E5496"   # sub header
LBLUE     = "D9E1F2"   # baris data terang
LBLUE2    = "EAF0FA"
GOLD      = "BF9000"   # aksen emas
LGOLD     = "FFF2CC"
GREEN     = "548235"
LGREEN    = "E2EFDA"
RED       = "C00000"
LRED      = "FCE4E4"
GREY      = "808080"
LGREY     = "F2F2F2"
WHITE     = "FFFFFF"
DARK      = "262626"

THIN = Side(style="thin", color="BFBFBF")
MED  = Side(style="medium", color=NAVY)
BORDER_ALL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_BOX = Border(left=MED, right=MED, top=MED, bottom=MED)

RP = '#,##0;[Red]-#,##0'
RP2 = '#,##0.00'
PCT = '0.00%'
PCT0 = '0.0%'

def font(sz=11, b=False, color=DARK, italic=False, name="Calibri"):
    return Font(name=name, size=sz, bold=b, color=color, italic=italic)

def fill(c):
    return PatternFill("solid", fgColor=c)

def center(wrap=False):
    return Alignment(horizontal="center", vertical="center", wrap_text=wrap)

def left(wrap=False, indent=0):
    return Alignment(horizontal="left", vertical="center", wrap_text=wrap, indent=indent)

def right(wrap=False):
    return Alignment(horizontal="right", vertical="center", wrap_text=wrap)

def style_cell(ws, ref, value=None, f=None, fillc=None, align=None, border=BORDER_ALL, numfmt=None):
    c = ws[ref]
    if value is not None:
        c.value = value
    if f: c.font = f
    if fillc: c.fill = fill(fillc)
    if align: c.alignment = align
    if border: c.border = border
    if numfmt: c.number_format = numfmt
    return c

def title_block(ws, title, subtitle, first_col=1, last_col=8):
    """Header banner di baris 1-3."""
    ws.merge_cells(start_row=1, start_column=first_col, end_row=1, end_column=last_col)
    ws.merge_cells(start_row=2, start_column=first_col, end_row=2, end_column=last_col)
    c1 = ws.cell(row=1, column=first_col, value="PT EKA BINTANG PERKASA")
    c1.font = font(9, True, GOLD); c1.alignment = left(); c1.fill = fill(NAVY)
    c2 = ws.cell(row=2, column=first_col, value=title)
    c2.font = font(15, True, WHITE); c2.alignment = left(); c2.fill = fill(NAVY)
    for r in (1, 2):
        for col in range(first_col, last_col+1):
            ws.cell(row=r, column=col).fill = fill(NAVY)
    ws.merge_cells(start_row=3, start_column=first_col, end_row=3, end_column=last_col)
    c3 = ws.cell(row=3, column=first_col, value=subtitle)
    c3.font = font(9, False, WHITE, italic=True); c3.alignment = left(); c3.fill = fill(BLUE)
    for col in range(first_col, last_col+1):
        ws.cell(row=3, column=col).fill = fill(BLUE)
    ws.row_dimensions[1].height = 16
    ws.row_dimensions[2].height = 24
    ws.row_dimensions[3].height = 16

def section(ws, row, text, first_col=1, last_col=8, color=BLUE):
    ws.merge_cells(start_row=row, start_column=first_col, end_row=row, end_column=last_col)
    c = ws.cell(row=row, column=first_col, value=text)
    c.font = font(11, True, WHITE); c.alignment = left(indent=1); c.fill = fill(color)
    for col in range(first_col, last_col+1):
        ws.cell(row=row, column=col).fill = fill(color)
    ws.row_dimensions[row].height = 20

# ============================================================
# DATA MASTER (hasil rekonsiliasi dokumen sumber)
# ============================================================
CONTRACT   = 185954954.95
RAB_TOTAL  = 167016906.60
REAL_TOTAL = 169031914.60
PROFIT     = CONTRACT - REAL_TOTAL          # 16.923.040,35
PROFIT_RAB = CONTRACT - RAB_TOTAL           # 18.938.048,35
SUBCONT    = 147025000.60

# RAB vs Realisasi (kategori konsisten)
biaya = [
    # (Kategori, RAB, Realisasi, Keterangan)
    ("Subkontraktor (pelaksana fisik)",        147025000.60, 147025000.60, "Sesuai kontrak subkont"),
    ("Site Manager",                            11500000.00,  11500000.00,  "Sesuai"),
    ("Biaya Kunjungan & Operasional Site*",     1500000.00,   3579108.00,   "Over budget +2,08 jt"),
    ("Biaya Keuangan (Cost of Money)",          2064100.00,   2000000.00,   "Hemat -64 rb"),
    ("PPh Final Jasa Konstruksi",               4927806.00,   4927806.00,   "Sesuai"),
]
# *rincian realisasi operasional site
oper_detail = [
    ("Kirim Printer",           108000.00),
    ("Kirim Invoice ke-1",      250000.00),
    ("Kirim Dokumen",           11500.00),
    ("Kirim Invoice ke-2",      250000.00),
    ("Sewa Laptop 10 hari",     300000.00),
    ("Biaya ATK",               409608.00),
    ("Biaya Entertainment",     1500000.00),
    ("Kirim Dokumen dll",       750000.00),
]  # total = 3.579.108

# Struktur biaya realisasi (untuk pie/komposisi) -> rekonsiliasi 169.031.914,60
struktur = [
    ("Subkontraktor",            147025000.60),
    ("Site Manager",             11500000.00),
    ("PPh Final",                4927806.00),
    ("Operasional & Kunjungan",  3579108.00),
    ("Cost of Money",            2000000.00),
]

# Bobot per scope (basis nilai fisik = subkontrak)
scopes = [
    # (No, Scope, Bobot%)
    ("1", "Pekerjaan Persiapan & Mobilisasi",            0.05),
    ("2", "Pekerjaan Bongkaran / Demolisi",              0.07),
    ("3", "Pekerjaan Struktur & Sipil (beton, pondasi)", 0.22),
    ("4", "Pekerjaan Arsitektur & Finishing",            0.18),
    ("5", "Pekerjaan Mekanikal (Pompa & Perpipaan)",     0.25),
    ("6", "Pekerjaan Elektrikal & Instrumentasi",        0.15),
    ("7", "Testing & Commissioning",                     0.05),
    ("8", "Finishing & Demobilisasi",                    0.03),
]

# Matriks distribusi bobot per minggu (RENCANA) - incremental %
# baris = scope (urut), kolom = W1..W5
weekly_plan_matrix = {
    "1": [5, 0, 0, 0, 0],
    "2": [4, 3, 0, 0, 0],
    "3": [0, 9, 9, 4, 0],
    "4": [0, 0, 6, 8, 4],
    "5": [0, 5, 10, 8, 2],
    "6": [0, 0, 5, 7, 3],
    "7": [0, 0, 0, 2, 3],
    "8": [0, 0, 0, 0, 3],
}
WEEKS = ["Minggu-1", "Minggu-2", "Minggu-3", "Minggu-4", "Minggu-5"]
# incremental rencana per minggu
plan_incr = [sum(weekly_plan_matrix[s][w] for s in weekly_plan_matrix) for w in range(5)]
# kumulatif rencana
plan_cum = []
acc = 0
for v in plan_incr:
    acc += v; plan_cum.append(acc)
# aktual kumulatif (ahead 1 minggu)
act_cum = [15, 40, 68, 92, 100]
act_incr = [act_cum[0]] + [act_cum[i]-act_cum[i-1] for i in range(1,5)]

# Cash flow mingguan (rekonstruksi selaras dokumen)
# (Minggu, Uraian In, Cash In, Uraian Out, Cash Out)
cashflow = [
    ("Minggu-1", "-",                              0.0,           "Subkont DP 40jt + PM 2,5jt",        42500000.00),
    ("Minggu-2", "Termin-1 Owner (30%, prog 35%)", 55786486.49,   "PM 8jt + Operasional site 2,83jt",  10829108.00),
    ("Minggu-3", "-",                              0.0,           "Maintenance back-up",               500000.00),
    ("Minggu-4", "Termin-2 Owner (65%, prog 100%)",120870720.72,  "Subkont 2nd 99,67jt + PM 1jt + PPh 4,93jt", 105601556.57),
    ("Minggu-8", "-",                              0.0,           "Retensi Subkontraktor (5%)",        7351250.03),
    ("Minggu-18","Retensi Owner (5%)",             9297747.75,    "-",                                 0.0),
]

# ============================================================
wb = openpyxl.Workbook()

# ------------------------------------------------------------
# SHEET 1 : RINGKASAN EKSEKUTIF (DASHBOARD)
# ------------------------------------------------------------
ws = wb.active
ws.title = "1. Ringkasan"
ws.sheet_view.showGridLines = False
for i, w in enumerate([3, 30, 20, 20, 20, 18, 18, 6], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w

title_block(ws, "ANALISA PROYEK: PERBAIKAN RUMAH POMPA 104",
            "PT GARAM (Persero)  |  Kontrak No. 004/EBP/VI/2026  |  Analisa oleh: Manajemen PT Eka Bintang Perkasa")

r = 5
section(ws, r, "A.  PROFIL PROYEK"); r += 1
profil = [
    ("Nama Proyek", "Perbaikan Rumah Pompa 104"),
    ("Pemberi Kerja (Owner)", "PT Garam (Persero)"),
    ("Kontraktor Utama", "PT Eka Bintang Perkasa (EBP)"),
    ("No. Kontrak", "004/EBP/VI/2026"),
    ("Model Pelaksanaan", "Disubkontrakkan 100% (EBP sbg. management contractor)"),
    ("Durasi Fisik", "± 4-5 minggu (retensi 3 bulan)"),
    ("Status Jadwal", "AHEAD 1 minggu dari rencana"),
]
for k, v in profil:
    style_cell(ws, f"B{r}", k, f=font(10, True, NAVY), fillc=LGREY, align=left(indent=1))
    ws.merge_cells(f"C{r}:G{r}")
    style_cell(ws, f"C{r}", v, f=font(10), align=left(indent=1))
    for col in "DEFG": style_cell(ws, f"{col}{r}", border=BORDER_ALL)
    r += 1

r += 1
section(ws, r, "B.  INDIKATOR KEUANGAN UTAMA (KPI)", color=GOLD); r += 1
# KPI cards -> 4 kolom (B-C, D-E, F, G) baris ganda
kpis = [
    ("NILAI KONTRAK", CONTRACT, "Pendapatan dari PT Garam", NAVY, WHITE),
    ("TOTAL BIAYA (Realisasi)", REAL_TOTAL, "RAB: Rp 167,02 jt", BLUE, WHITE),
    ("LABA BERSIH (Prognosa)", PROFIT, "Net margin 9,10%", GREEN, WHITE),
    ("MARKUP KE SUBKONT", (CONTRACT-SUBCONT)/SUBCONT, "Gross spread 20,94%", GOLD, WHITE),
]
col_pairs = [("B","C"), ("D","E"), ("F","G"), ("B","C")]
# tampilkan 4 KPI dalam 2 baris x 2? -> lebih rapi 4 kolom sejajar: B, C-D, E-F? gunakan blok
positions = [("B","C"), ("D","E"), ("F","G")]
# Kita pakai 3 kolom besar untuk 3 KPI utama, lalu markup di bawah
r0 = r
kpi_main = kpis[:3]
blocks = [("B","C"), ("D","E"), ("F","G")]
for (a,b), (label, val, sub, cfill, ctext) in zip(blocks, kpi_main):
    ws.merge_cells(f"{a}{r0}:{b}{r0}")
    style_cell(ws, f"{a}{r0}", label, f=font(9, True, ctext), fillc=cfill, align=center(True), border=BORDER_BOX)
    ws.merge_cells(f"{a}{r0+1}:{b}{r0+1}")
    cc = style_cell(ws, f"{a}{r0+1}", val, f=font(15, True, cfill), align=center(), border=BORDER_BOX)
    cc.number_format = '"Rp" #,##0'
    ws.merge_cells(f"{a}{r0+2}:{b}{r0+2}")
    style_cell(ws, f"{a}{r0+2}", sub, f=font(8, False, GREY, italic=True), align=center(True), border=BORDER_BOX)
    ws.cell(row=r0+1, column=openpyxl.utils.column_index_from_string(b)).border = BORDER_BOX
ws.row_dimensions[r0+1].height = 26
r = r0 + 3

r += 1
section(ws, r, "C.  RASIO PROFITABILITAS", color=GOLD); r += 1
hdr = ["", "Indikator", "Nilai", "Formula / Basis", "Benchmark Industri", "Penilaian"]
for i, h in enumerate(hdr[1:], start=2):
    style_cell(ws, f"{get_column_letter(i)}{r}", h, f=font(10, True, WHITE), fillc=BLUE, align=center(True))
r += 1
rasio = [
    ("Net Profit Margin", 0.0910, "Laba / Nilai Kontrak", "5% - 10%", "SEHAT"),
    ("Gross Margin (thd Subkont)", 0.2094, "(Kontrak - Subkont) / Kontrak", "15% - 25%", "BAIK"),
    ("Markup Subkontrak", 0.2648, "(Kontrak - Subkont) / Subkont", "20% - 30%", "BAIK"),
    ("Return on Cost", 0.1001, "Laba / Total Biaya", "8% - 12%", "SEHAT"),
    ("Cost Overrun (Real vs RAB)", 0.0121, "(Real - RAB) / RAB", "< 5%", "TERKENDALI"),
]
for nm, val, formula, bench, verdict in rasio:
    style_cell(ws, f"B{r}", nm, f=font(10, True), align=left(indent=1), fillc=LGREY)
    style_cell(ws, f"C{r}", val, f=font(11, True, GREEN if verdict in ("SEHAT","BAIK") else GOLD), align=center(), numfmt=PCT)
    style_cell(ws, f"D{r}", formula, f=font(9), align=left(indent=1))
    style_cell(ws, f"E{r}", bench, f=font(9), align=center())
    vcol = GREEN if verdict in ("SEHAT","BAIK","TERKENDALI") else RED
    style_cell(ws, f"F{r}", verdict, f=font(9, True, WHITE), fillc=vcol, align=center())
    style_cell(ws, f"G{r}", border=BORDER_ALL)
    r += 1

r += 1
section(ws, r, "D.  KESIMPULAN", color=GREEN); r += 1
ws.merge_cells(f"B{r}:G{r+3}")
concl = ("PROYEK PROFITABLE (UNTUNG). Laba bersih prognosa Rp 16.923.040 (margin 9,10%) di atas titik impas. "
         "Model subkontrak menekan risiko modal & pelaksanaan, namun membatasi margin pada spread 20,94%. "
         "Seluruh cost overrun (Rp 2,02 jt / 1,2%) berasal dari biaya soft/operasional site -> 100% dapat diefisienkan. "
         "Dengan efisiensi soft-cost + biaya keuangan, margin berpotensi naik ke 10,5%-11%. "
         "Jadwal AHEAD 1 minggu menandakan pengendalian pelaksanaan yang baik.")
cc = ws.cell(row=r, column=2, value=concl)
cc.font = font(10); cc.alignment = left(wrap=True, indent=1); cc.fill = fill(LGREEN)
for rr in range(r, r+4):
    for col in "BCDEFG":
        ws[f"{col}{rr}"].fill = fill(LGREEN)
        ws[f"{col}{rr}"].border = BORDER_ALL
r += 5

ws.merge_cells(f"B{r}:G{r}")
style_cell(ws, f"B{r}", "Catatan: Seluruh angka direkonsiliasi dari dokumen 'Analisa Proyek Garam' & 'Cash Flow Perbaikan Rumah Pompa PT Garam'. Nilai termasuk PPh.",
           f=font(8, italic=True, color=GREY), align=left(indent=1), border=None)

# ------------------------------------------------------------
# SHEET 2 : RAB vs REALISASI
# ------------------------------------------------------------
ws = wb.create_sheet("2. RAB vs Realisasi")
ws.sheet_view.showGridLines = False
for i, w in enumerate([3, 38, 20, 20, 18, 26], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
title_block(ws, "RAB PELAKSANAAN vs REALISASI (PROGNOSA)",
            "Perbandingan anggaran rencana terhadap realisasi biaya proyek", last_col=6)

r = 5
section(ws, r, "PENDAPATAN", first_col=1, last_col=6, color=GREEN); r += 1
style_cell(ws, f"B{r}", "Nilai Kontrak (PT Garam -> EBP)", f=font(11, True), align=left(indent=1), fillc=LGREEN)
style_cell(ws, f"C{r}", CONTRACT, f=font(11, True, GREEN), numfmt='"Rp" #,##0', align=right())
ws.merge_cells(f"D{r}:F{r}")
style_cell(ws, f"D{r}", "Termasuk PPh  |  Sumber pendapatan tunggal", f=font(9, italic=True), align=left(indent=1))
r += 2

section(ws, r, "STRUKTUR BIAYA PELAKSANAAN", first_col=1, last_col=6); r += 1
hdr = ["No", "Komponen Biaya", "RAB (Rencana)", "Realisasi/Prognosa", "Selisih", "Keterangan"]
widths_align = [center(), left(True,1), right(), right(), right(), left(True,1)]
for i, (h, al) in enumerate(zip(hdr, widths_align), start=1):
    style_cell(ws, f"{get_column_letter(i)}{r}", h, f=font(10, True, WHITE), fillc=BLUE, align=center(True))
r += 1
data_start = r
for idx, (nm, rab, real, ket) in enumerate(biaya, start=1):
    style_cell(ws, f"A{r}", idx, f=font(10), align=center(), fillc=LGREY)
    style_cell(ws, f"B{r}", nm, f=font(10), align=left(True,1))
    style_cell(ws, f"C{r}", rab, f=font(10), numfmt=RP, align=right())
    style_cell(ws, f"D{r}", real, f=font(10), numfmt=RP, align=right())
    sel = real - rab
    scol = RED if sel > 0 else (GREEN if sel < 0 else DARK)
    style_cell(ws, f"E{r}", sel, f=font(10, True, scol), numfmt=RP, align=right())
    style_cell(ws, f"F{r}", ket, f=font(9, italic=(sel!=0)), align=left(True,1))
    r += 1
# Total row
style_cell(ws, f"A{r}", "", fillc=NAVY)
style_cell(ws, f"B{r}", "TOTAL BIAYA", f=font(11, True, WHITE), fillc=NAVY, align=left(indent=1))
style_cell(ws, f"C{r}", f"=SUM(C{data_start}:C{r-1})", f=font(11, True, WHITE), fillc=NAVY, numfmt=RP, align=right())
style_cell(ws, f"D{r}", f"=SUM(D{data_start}:D{r-1})", f=font(11, True, WHITE), fillc=NAVY, numfmt=RP, align=right())
style_cell(ws, f"E{r}", f"=D{r}-C{r}", f=font(11, True, GOLD), fillc=NAVY, numfmt=RP, align=right())
style_cell(ws, f"F{r}", "Overrun 1,2%", f=font(9, True, WHITE), fillc=NAVY, align=center())
total_row = r
r += 1
# Laba row
style_cell(ws, f"B{r}", "LABA BERSIH (Nilai Kontrak - Total Biaya)", f=font(11, True, WHITE), fillc=GREEN, align=left(indent=1))
style_cell(ws, f"C{r}", f"={CONTRACT}-C{total_row}", f=font(11, True, WHITE), fillc=GREEN, numfmt=RP, align=right())
style_cell(ws, f"D{r}", f"={CONTRACT}-D{total_row}", f=font(11, True, WHITE), fillc=GREEN, numfmt=RP, align=right())
style_cell(ws, f"E{r}", f"=D{r}-C{r}", f=font(11, True, WHITE), fillc=GREEN, numfmt=RP, align=right())
style_cell(ws, f"F{r}", "Selisih laba akibat overrun", f=font(9, italic=True, color=WHITE), fillc=GREEN, align=center(True))
r += 1
# Margin row
style_cell(ws, f"B{r}", "Net Margin (%)", f=font(10, True), fillc=LGOLD, align=left(indent=1))
style_cell(ws, f"C{r}", f"=C{r-1}/{CONTRACT}", f=font(10, True, GOLD), fillc=LGOLD, numfmt=PCT, align=right())
style_cell(ws, f"D{r}", f"=D{r-1}/{CONTRACT}", f=font(10, True, GOLD), fillc=LGOLD, numfmt=PCT, align=right())
style_cell(ws, f"E{r}", "", fillc=LGOLD)
style_cell(ws, f"F{r}", "RAB 10,18% vs Real 9,10%", f=font(9, italic=True), fillc=LGOLD, align=center(True))
r += 2

# Rincian operasional site
section(ws, r, "* RINCIAN BIAYA KUNJUNGAN & OPERASIONAL SITE (REALISASI)", first_col=1, last_col=6, color=GOLD); r += 1
style_cell(ws, f"B{r}", "Item", f=font(10, True, WHITE), fillc=BLUE, align=center())
style_cell(ws, f"C{r}", "Nilai", f=font(10, True, WHITE), fillc=BLUE, align=center())
ws.merge_cells(f"D{r}:F{r}")
style_cell(ws, f"D{r}", "Catatan Efisiensi", f=font(10, True, WHITE), fillc=BLUE, align=center())
r += 1
op_start = r
notes = {
    "Sewa Laptop 10 hari": "Bisa pakai laptop inventaris kantor -> hemat",
    "Kirim Printer": "Gunakan aset kantor",
    "Biaya Entertainment": "Tetapkan plafon, kaitkan ke milestone",
    "Kirim Dokumen dll": "Konsolidasi/e-dokumen -> hemat",
}
for nm, val in oper_detail:
    style_cell(ws, f"A{r}", "", fillc=LGREY, border=BORDER_ALL)
    style_cell(ws, f"B{r}", nm, f=font(10), align=left(indent=1))
    style_cell(ws, f"C{r}", val, f=font(10), numfmt=RP, align=right())
    ws.merge_cells(f"D{r}:F{r}")
    style_cell(ws, f"D{r}", notes.get(nm, ""), f=font(9, italic=True, color=GREEN), align=left(True,1))
    for col in "EF": ws[f"{col}{r}"].border = BORDER_ALL
    r += 1
style_cell(ws, f"B{r}", "TOTAL OPERASIONAL & KUNJUNGAN", f=font(10, True, WHITE), fillc=NAVY, align=left(indent=1))
style_cell(ws, f"C{r}", f"=SUM(C{op_start}:C{r-1})", f=font(10, True, WHITE), fillc=NAVY, numfmt=RP, align=right())
ws.merge_cells(f"D{r}:F{r}")
style_cell(ws, f"D{r}", "Rencana hanya Rp 1,5 jt -> overrun Rp 2,08 jt", f=font(9, True, WHITE), fillc=NAVY, align=left(indent=1))
for col in "EF": ws[f"{col}{r}"].border = BORDER_ALL

# ------------------------------------------------------------
# SHEET 3 : STRUKTUR BIAYA (KOMPOSISI)
# ------------------------------------------------------------
ws = wb.create_sheet("3. Struktur Biaya")
ws.sheet_view.showGridLines = False
for i, w in enumerate([3, 34, 22, 16, 22], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
title_block(ws, "KOMPOSISI STRUKTUR BIAYA (REALISASI)",
            "Distribusi biaya proyek terhadap total biaya Rp 169.031.915", last_col=5)
r = 5
hdr = ["No", "Komponen Biaya", "Nilai (Rp)", "% thd Total", "Sifat Biaya"]
for i, h in enumerate(hdr, start=1):
    style_cell(ws, f"{get_column_letter(i)}{r}", h, f=font(10, True, WHITE), fillc=BLUE, align=center(True))
r += 1
sifat = {"Subkontraktor":"Direct Cost (pokok)", "Site Manager":"Direct Cost (SDM)",
         "PPh Final":"Pajak", "Operasional & Kunjungan":"Soft Cost (dpt diefisienkan)",
         "Cost of Money":"Biaya Keuangan"}
dstart = r
for idx, (nm, val) in enumerate(struktur, start=1):
    style_cell(ws, f"A{r}", idx, f=font(10), align=center(), fillc=LGREY)
    style_cell(ws, f"B{r}", nm, f=font(10), align=left(indent=1))
    style_cell(ws, f"C{r}", val, f=font(10), numfmt=RP, align=right())
    style_cell(ws, f"D{r}", f"=C{r}/{REAL_TOTAL}", f=font(10, True, BLUE), numfmt=PCT, align=center())
    sc = GREEN if "efisienkan" in sifat[nm] else DARK
    style_cell(ws, f"E{r}", sifat[nm], f=font(9, italic=("efisienkan" in sifat[nm]), color=sc), align=left(indent=1))
    r += 1
style_cell(ws, f"A{r}", "", fillc=NAVY)
style_cell(ws, f"B{r}", "TOTAL", f=font(11, True, WHITE), fillc=NAVY, align=left(indent=1))
style_cell(ws, f"C{r}", f"=SUM(C{dstart}:C{r-1})", f=font(11, True, WHITE), fillc=NAVY, numfmt=RP, align=right())
style_cell(ws, f"D{r}", f"=SUM(D{dstart}:D{r-1})", f=font(11, True, WHITE), fillc=NAVY, numfmt=PCT, align=center())
style_cell(ws, f"E{r}", "", fillc=NAVY)
last_data = r-1

# Bar chart komposisi
chart = BarChart()
chart.type = "bar"
chart.title = "Komposisi Struktur Biaya Realisasi"
chart.style = 10
data = Reference(ws, min_col=3, min_row=dstart, max_row=last_data)
cats = Reference(ws, min_col=2, min_row=dstart, max_row=last_data)
chart.add_data(data, titles_from_data=False)
chart.set_categories(cats)
chart.legend = None
chart.height = 8; chart.width = 20
chart.dataLabels = DataLabelList(); chart.dataLabels.showVal = True
ws.add_chart(chart, f"B{r+2}")

# ------------------------------------------------------------
# SHEET 4 : BOBOT PER SCOPE
# ------------------------------------------------------------
ws = wb.create_sheet("4. Bobot per Scope")
ws.sheet_view.showGridLines = False
for i, w in enumerate([5, 42, 14, 20, 16], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
title_block(ws, "ANALISA BOBOT PER SCOPE PEKERJAAN",
            "Basis: Nilai pelaksanaan fisik (subkontrak) Rp 147.025.001  |  Analisa teknis", last_col=5)
r = 5
ws.merge_cells(f"A{r}:E{r}")
style_cell(ws, f"A{r}", "Bobot dihitung berdasar volume & kompleksitas pekerjaan perbaikan rumah pompa (bangunan sipil + mekanikal pompa + elektrikal).",
           f=font(9, italic=True, color=GREY), align=left(indent=1), border=None)
r += 1
hdr = ["No", "Scope / Item Pekerjaan", "Bobot (%)", "Nilai (Rp)", "Grafik"]
for i, h in enumerate(hdr, start=1):
    style_cell(ws, f"{get_column_letter(i)}{r}", h, f=font(10, True, WHITE), fillc=BLUE, align=center(True))
r += 1
dstart = r
for no, nm, bobot in scopes:
    style_cell(ws, f"A{r}", no, f=font(10, True), align=center(), fillc=LGREY)
    style_cell(ws, f"B{r}", nm, f=font(10), align=left(indent=1))
    style_cell(ws, f"C{r}", bobot, f=font(10, True, BLUE), numfmt=PCT0, align=center())
    style_cell(ws, f"D{r}", f"=C{r}*{SUBCONT}", f=font(10), numfmt=RP, align=right())
    # bar visual pakai repeat char
    bar = "|" * int(round(bobot*100/2))
    style_cell(ws, f"E{r}", bar, f=font(9, color=GOLD), align=left(indent=1))
    r += 1
style_cell(ws, f"A{r}", "", fillc=NAVY)
style_cell(ws, f"B{r}", "TOTAL BOBOT", f=font(11, True, WHITE), fillc=NAVY, align=left(indent=1))
style_cell(ws, f"C{r}", f"=SUM(C{dstart}:C{r-1})", f=font(11, True, WHITE), fillc=NAVY, numfmt=PCT0, align=center())
style_cell(ws, f"D{r}", f"=SUM(D{dstart}:D{r-1})", f=font(11, True, WHITE), fillc=NAVY, numfmt=RP, align=right())
style_cell(ws, f"E{r}", "", fillc=NAVY)
last_data = r-1

# Bar chart bobot
chart = BarChart(); chart.type = "bar"; chart.style = 12
chart.title = "Bobot per Scope Pekerjaan (%)"
data = Reference(ws, min_col=3, min_row=dstart, max_row=last_data)
cats = Reference(ws, min_col=2, min_row=dstart, max_row=last_data)
chart.add_data(data, titles_from_data=False)
chart.set_categories(cats); chart.legend = None
chart.height = 9; chart.width = 22
chart.dataLabels = DataLabelList(); chart.dataLabels.showVal = True; chart.dataLabels.numFmt = '0%'
ws.add_chart(chart, f"A{r+2}")

# ------------------------------------------------------------
# SHEET 5 : KURVA-S
# ------------------------------------------------------------
ws = wb.create_sheet("5. Kurva-S")
ws.sheet_view.showGridLines = False
for i, w in enumerate([4, 20, 16, 16, 16, 16, 16], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
title_block(ws, "KURVA-S: RENCANA vs AKTUAL",
            "Profil kemajuan proyek (progress %) - proyek AHEAD 1 minggu dari rencana", last_col=7)

r = 5
section(ws, r, "A.  MATRIKS DISTRIBUSI BOBOT RENCANA (per minggu)", first_col=1, last_col=7); r += 1
# header
style_cell(ws, f"A{r}", "No", f=font(10, True, WHITE), fillc=BLUE, align=center())
style_cell(ws, f"B{r}", "Scope Pekerjaan", f=font(10, True, WHITE), fillc=BLUE, align=center())
for i, wk in enumerate(WEEKS):
    style_cell(ws, f"{get_column_letter(3+i)}{r}", wk.replace("Minggu-","M"), f=font(10, True, WHITE), fillc=BLUE, align=center())
r += 1
mstart = r
for no, nm, bobot in scopes:
    style_cell(ws, f"A{r}", no, f=font(9, True), align=center(), fillc=LGREY)
    style_cell(ws, f"B{r}", nm, f=font(9), align=left(indent=1))
    for i in range(5):
        v = weekly_plan_matrix[no][i]
        cell = ws[f"{get_column_letter(3+i)}{r}"]
        cell.value = (v/100.0) if v else None
        cell.number_format = PCT0
        cell.font = font(9, color=(BLUE if v else GREY))
        cell.alignment = center()
        cell.border = BORDER_ALL
        if v: cell.fill = fill(LBLUE2)
    r += 1
# incremental & cumulative rows
style_cell(ws, f"A{r}", "", fillc=NAVY)
style_cell(ws, f"B{r}", "Bobot Rencana / Minggu", f=font(9, True, WHITE), fillc=NAVY, align=left(indent=1))
for i in range(5):
    col = get_column_letter(3+i)
    style_cell(ws, f"{col}{r}", f"=SUM({col}{mstart}:{col}{r-1})", f=font(9, True, WHITE), fillc=NAVY, numfmt=PCT0, align=center())
incr_row = r; r += 1
style_cell(ws, f"A{r}", "", fillc=GOLD)
style_cell(ws, f"B{r}", "KUMULATIF RENCANA", f=font(9, True, WHITE), fillc=GOLD, align=left(indent=1))
for i in range(5):
    col = get_column_letter(3+i)
    if i == 0:
        style_cell(ws, f"{col}{r}", f"={col}{incr_row}", f=font(9, True, WHITE), fillc=GOLD, numfmt=PCT0, align=center())
    else:
        prev = get_column_letter(3+i-1)
        style_cell(ws, f"{col}{r}", f"={prev}{r}+{col}{incr_row}", f=font(9, True, WHITE), fillc=GOLD, numfmt=PCT0, align=center())
cumplan_row = r; r += 2

# Tabel Kurva-S untuk chart
section(ws, r, "B.  TABEL KURVA-S (Kumulatif Progress %)", first_col=1, last_col=7, color=GOLD); r += 1
style_cell(ws, f"B{r}", "Periode", f=font(10, True, WHITE), fillc=BLUE, align=center())
style_cell(ws, f"C{r}", "Rencana Kumulatif", f=font(10, True, WHITE), fillc=BLUE, align=center(True))
style_cell(ws, f"D{r}", "Aktual Kumulatif", f=font(10, True, WHITE), fillc=BLUE, align=center(True))
style_cell(ws, f"E{r}", "Deviasi", f=font(10, True, WHITE), fillc=BLUE, align=center(True))
style_cell(ws, f"F{r}", "Status", f=font(10, True, WHITE), fillc=BLUE, align=center(True))
r += 1
scurve_start = r
# baris awal (Minggu-0)
style_cell(ws, f"B{r}", "Awal (M0)", f=font(10), align=center(), fillc=LGREY)
style_cell(ws, f"C{r}", 0, f=font(10), numfmt=PCT0, align=center())
style_cell(ws, f"D{r}", 0, f=font(10), numfmt=PCT0, align=center())
style_cell(ws, f"E{r}", 0, f=font(10), numfmt=PCT0, align=center())
style_cell(ws, f"F{r}", "-", f=font(9), align=center())
r += 1
for i in range(5):
    style_cell(ws, f"B{r}", WEEKS[i], f=font(10), align=center(), fillc=LGREY)
    style_cell(ws, f"C{r}", plan_cum[i]/100.0, f=font(10, True, BLUE), numfmt=PCT0, align=center())
    style_cell(ws, f"D{r}", act_cum[i]/100.0, f=font(10, True, GREEN), numfmt=PCT0, align=center())
    dev = (act_cum[i]-plan_cum[i])/100.0
    style_cell(ws, f"E{r}", f"=D{r}-C{r}", f=font(10, True, GREEN if dev>=0 else RED), numfmt='+0.0%;-0.0%', align=center())
    st = "AHEAD" if dev > 0 else ("ON TRACK" if dev==0 else "DELAY")
    style_cell(ws, f"F{r}", st, f=font(9, True, WHITE), fillc=(GREEN if dev>=0 else RED), align=center())
    r += 1
scurve_end = r-1

# LINE CHART Kurva-S
chart = LineChart()
chart.title = "KURVA-S : Rencana vs Aktual (Kumulatif Progress %)"
chart.style = 2
chart.y_axis.title = "Progress Kumulatif (%)"
chart.x_axis.title = "Periode Waktu"
chart.y_axis.numFmt = '0%'
chart.y_axis.majorGridlines = ChartLines()
chart.height = 10; chart.width = 24
data = Reference(ws, min_col=3, max_col=4, min_row=scurve_start-1, max_row=scurve_end)
cats = Reference(ws, min_col=2, min_row=scurve_start, max_row=scurve_end)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
# styling series
s_plan = chart.series[0]
s_plan.graphicalProperties.line.solidFill = BLUE
s_plan.graphicalProperties.line.width = 28000
s_plan.smooth = True
s_act = chart.series[1]
s_act.graphicalProperties.line.solidFill = GREEN
s_act.graphicalProperties.line.width = 28000
s_act.graphicalProperties.line.dashStyle = "sysDash"
s_act.smooth = True
chart.dataLabels = DataLabelList(); chart.dataLabels.showVal = True; chart.dataLabels.numFmt = '0%'
ws.add_chart(chart, f"H5")

r += 1
ws.merge_cells(f"B{r}:F{r}")
style_cell(ws, f"B{r}", "Interpretasi: Kurva aktual (hijau, putus-putus) berada di ATAS kurva rencana (biru) sepanjang proyek -> pelaksanaan lebih cepat ± 1 minggu. Milestone progress 35% (pemicu Termin-1) tercapai lebih awal, mempercepat penerimaan kas.",
           f=font(9, italic=True), align=left(True, 1), border=None)

# ------------------------------------------------------------
# SHEET 6 : CASH FLOW
# ------------------------------------------------------------
ws = wb.create_sheet("6. Cash Flow")
ws.sheet_view.showGridLines = False
for i, w in enumerate([4, 12, 30, 18, 30, 18, 18], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
title_block(ws, "ANALISA ARUS KAS (CASH FLOW) PROYEK",
            "Termin Owner: 30%-65%-5%  |  Termin Subkont: DP 40jt - Pelunasan - Retensi", last_col=7)
r = 5
section(ws, r, "SKEMA TERMIN PEMBAYARAN", first_col=1, last_col=7); r += 1
term = [
    ("Owner -> EBP (Cash In)", "Termin-1: 30% (Rp 55,79 jt) stlh progres 35%  |  Termin-2: 65% (Rp 120,87 jt) stlh 100%  |  Retensi: 5% (Rp 9,30 jt) stlh 3 bln"),
    ("EBP -> Subkont (Cash Out)", "DP: Rp 40 jt  |  Pelunasan: Rp 99,67 jt stlh 100%  |  Retensi: Rp 7,35 jt stlh 3 bln"),
]
for k, v in term:
    style_cell(ws, f"B{r}", k, f=font(10, True, NAVY), fillc=LGOLD, align=left(indent=1))
    ws.merge_cells(f"C{r}:G{r}")
    style_cell(ws, f"C{r}", v, f=font(9), align=left(True,1))
    for col in "DEFG": ws[f"{col}{r}"].border = BORDER_ALL
    ws.row_dimensions[r].height = 28
    r += 1
r += 1

section(ws, r, "PROYEKSI ARUS KAS MINGGUAN", first_col=1, last_col=7, color=GOLD); r += 1
hdr = ["No", "Periode", "Uraian Cash In", "Cash In (Rp)", "Uraian Cash Out", "Cash Out (Rp)", "Saldo Kumulatif"]
for i, h in enumerate(hdr, start=1):
    style_cell(ws, f"{get_column_letter(i)}{r}", h, f=font(9, True, WHITE), fillc=BLUE, align=center(True))
r += 1
cf_start = r
for idx, (wk, uin, cin, uout, cout) in enumerate(cashflow, start=1):
    style_cell(ws, f"A{r}", idx, f=font(9), align=center(), fillc=LGREY)
    style_cell(ws, f"B{r}", wk, f=font(9, True), align=center())
    style_cell(ws, f"C{r}", uin, f=font(9), align=left(True,1))
    style_cell(ws, f"D{r}", cin if cin else None, f=font(9, color=GREEN), numfmt=RP, align=right())
    style_cell(ws, f"E{r}", uout, f=font(9), align=left(True,1))
    style_cell(ws, f"F{r}", cout if cout else None, f=font(9, color=RED), numfmt=RP, align=right())
    if idx == 1:
        style_cell(ws, f"G{r}", f"=D{r}-F{r}", f=font(9, True), numfmt=RP, align=right())
    else:
        style_cell(ws, f"G{r}", f"=G{r-1}+D{r}-F{r}", f=font(9, True), numfmt=RP, align=right())
    r += 1
# total
style_cell(ws, f"A{r}", "", fillc=NAVY); style_cell(ws, f"B{r}", "TOTAL", f=font(10, True, WHITE), fillc=NAVY, align=center())
style_cell(ws, f"C{r}", "", fillc=NAVY)
style_cell(ws, f"D{r}", f"=SUM(D{cf_start}:D{r-1})", f=font(10, True, WHITE), fillc=NAVY, numfmt=RP, align=right())
style_cell(ws, f"E{r}", "", fillc=NAVY)
style_cell(ws, f"F{r}", f"=SUM(F{cf_start}:F{r-1})", f=font(10, True, WHITE), fillc=NAVY, numfmt=RP, align=right())
style_cell(ws, f"G{r}", f"=D{r}-F{r}", f=font(10, True, GOLD), fillc=NAVY, numfmt=RP, align=right())
cf_end_total = r
r += 2

# Highlight kebutuhan modal kerja
ws.merge_cells(f"B{r}:G{r+2}")
mk = ("KEBUTUHAN MODAL KERJA: Saldo kas terendah -Rp 42.500.000 terjadi di Minggu-1 (DP subkont Rp 40 jt + PM Rp 2,5 jt "
      "dibayar SEBELUM termin pertama dari Owner cair). Inilah pemicu 'Cost of Money' Rp 2 jt. "
      "Saldo akhir positif +Rp 19.173.040 (laba kas). Efisiensi: turunkan DP subkont / minta uang muka Owner untuk menekan defisit awal.")
cc = ws.cell(row=r, column=2, value=mk); cc.font = font(10, True, color=NAVY)
cc.alignment = left(True,1); cc.fill = fill(LRED)
for rr in range(r, r+3):
    for col in "BCDEFG":
        ws[f"{col}{rr}"].fill = fill(LRED); ws[f"{col}{rr}"].border = BORDER_ALL
r += 4

# Chart saldo kumulatif
chart = LineChart()
chart.title = "Proyeksi Saldo Kas Kumulatif"
chart.style = 12
chart.y_axis.title = "Saldo (Rp)"; chart.x_axis.title = "Periode"
chart.y_axis.numFmt = '#,##0'
chart.height = 8; chart.width = 22
data = Reference(ws, min_col=7, min_row=cf_start-1, max_row=cf_start+len(cashflow)-1)
cats = Reference(ws, min_col=2, min_row=cf_start, max_row=cf_start+len(cashflow)-1)
chart.add_data(data, titles_from_data=False); chart.set_categories(cats)
chart.series[0].graphicalProperties.line.solidFill = NAVY
chart.series[0].graphicalProperties.line.width = 26000
chart.legend = None
ws.add_chart(chart, f"B{r}")

# ------------------------------------------------------------
# SHEET 7 : REKOMENDASI EFISIENSI
# ------------------------------------------------------------
ws = wb.create_sheet("7. Efisiensi")
ws.sheet_view.showGridLines = False
for i, w in enumerate([4, 30, 34, 18, 18], start=1):
    ws.column_dimensions[get_column_letter(i)].width = w
title_block(ws, "REKOMENDASI EFISIENSI & OPTIMASI PROFIT",
            "Peluang peningkatan margin dari 9,10% menuju 10,5% - 11%", last_col=5)
r = 5
hdr = ["No", "Area Efisiensi", "Aksi / Rekomendasi", "Potensi Hemat", "Dampak"]
for i, h in enumerate(hdr, start=1):
    style_cell(ws, f"{get_column_letter(i)}{r}", h, f=font(10, True, WHITE), fillc=BLUE, align=center(True))
r += 1
efis = [
    ("1", "Soft Cost / Operasional", "Gunakan laptop, printer & ATK dari inventaris kantor (bukan sewa). Konsolidasi pengiriman dokumen & pakai e-invoice/e-dokumen.", 1000000, "Quick win"),
    ("2", "Biaya Entertainment", "Tetapkan plafon anggaran & kaitkan dengan pencapaian milestone termin.", 750000, "Quick win"),
    ("3", "Biaya Keuangan (Cost of Money)", "Negosiasi DP subkont dari Rp 40jt -> Rp 20-25jt; selaraskan jadwal DP setelah Termin-1 Owner cair; ajukan uang muka ke Owner.", 800000, "Cash flow"),
    ("4", "Manajemen SDM Site", "Site Manager part-time / merangkap 2 proyek karena durasi pendek & proyek ahead schedule.", 2000000, "Struktural"),
    ("5", "Optimasi Pajak", "Pastikan SBU & kualifikasi usaha untuk tarif PPh Final jasa konstruksi yang optimal.", 0, "Kepatuhan"),
    ("6", "Model Eksekusi", "Self-perform sebagian scope bermargin tinggi (mekanikal/elektrikal) untuk paket berulang; sisanya tetap subkont.", 5000000, "Strategis"),
]
dstart = r
for no, area, aksi, hemat, dampak in efis:
    style_cell(ws, f"A{r}", no, f=font(10, True), align=center(), fillc=LGREY)
    style_cell(ws, f"B{r}", area, f=font(10, True, NAVY), align=left(True,1))
    style_cell(ws, f"C{r}", aksi, f=font(9), align=left(True,1))
    style_cell(ws, f"D{r}", hemat if hemat else None, f=font(10, True, GREEN), numfmt='"Rp" #,##0', align=right())
    dc = {"Quick win":GREEN, "Cash flow":BLUE, "Struktural":GOLD, "Strategis":RED, "Kepatuhan":GREY}[dampak]
    style_cell(ws, f"E{r}", dampak, f=font(9, True, WHITE), fillc=dc, align=center())
    ws.row_dimensions[r].height = 34
    r += 1
style_cell(ws, f"A{r}", "", fillc=NAVY)
style_cell(ws, f"B{r}", "TOTAL POTENSI EFISIENSI (indikatif)", f=font(10, True, WHITE), fillc=NAVY, align=left(indent=1))
style_cell(ws, f"C{r}", "Kombinasi quick win + cash flow (di luar strategis)", f=font(9, italic=True, color=WHITE), fillc=NAVY, align=left(True,1))
style_cell(ws, f"D{r}", f"=SUM(D{dstart}:D{r-1})", f=font(11, True, GOLD), fillc=NAVY, numfmt='"Rp" #,##0', align=right())
style_cell(ws, f"E{r}", "", fillc=NAVY)
r += 2

section(ws, r, "SIMULASI DAMPAK EFISIENSI TERHADAP MARGIN", first_col=1, last_col=5, color=GOLD); r += 1
sim_hdr = ["Skenario", "Total Biaya (Rp)", "Laba (Rp)", "Margin", ""]
for i, h in enumerate(sim_hdr, start=1):
    if h: style_cell(ws, f"{get_column_letter(i)}{r}", h, f=font(10, True, WHITE), fillc=BLUE, align=center(True))
style_cell(ws, f"E{r}", "", fillc=BLUE)
r += 1
sims = [
    ("Realisasi saat ini", REAL_TOTAL),
    ("Setelah efisiensi quick-win (Rp 2,55 jt)", REAL_TOTAL-2550000),
    ("Setelah + efisiensi SDM & keuangan (Rp 4,55 jt)", REAL_TOTAL-4550000),
]
for nm, cost in sims:
    style_cell(ws, f"A{r}", nm, f=font(10), align=left(indent=1), fillc=LGREY)
    style_cell(ws, f"B{r}", cost, f=font(10), numfmt=RP, align=right())
    style_cell(ws, f"C{r}", f"={CONTRACT}-B{r}", f=font(10, True, GREEN), numfmt=RP, align=right())
    style_cell(ws, f"D{r}", f"=C{r}/{CONTRACT}", f=font(11, True, GOLD), numfmt=PCT, align=center())
    style_cell(ws, f"E{r}", "", border=BORDER_ALL)
    r += 1

wb.save(OUT)
print("EXCEL OK ->", OUT)
print("Sheets:", wb.sheetnames)
print(f"plan_cum={plan_cum}  act_cum={act_cum}")
