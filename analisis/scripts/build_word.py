# -*- coding: utf-8 -*-
"""
Laporan Analisa Proyek (Word) - PT Eka Bintang Perkasa
Perbaikan Rumah Pompa 104 - PT Garam
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

import os
_BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
IMG = os.path.join(_BASE, "charts")
OUT = os.path.join(_BASE, "Laporan_Analisa_Proyek_Rumah_Pompa_104_PT_Garam.docx")

NAVY   = RGBColor(0x1F,0x38,0x64)
BLUE   = RGBColor(0x2E,0x54,0x96)
GOLD   = RGBColor(0xBF,0x90,0x00)
GREEN  = RGBColor(0x54,0x82,0x35)
RED    = RGBColor(0xC0,0x00,0x00)
GREY   = RGBColor(0x59,0x59,0x59)
WHITE  = RGBColor(0xFF,0xFF,0xFF)
BLACK  = RGBColor(0x26,0x26,0x26)

HEX_NAVY="1F3864"; HEX_BLUE="2E5496"; HEX_LBLUE="D9E1F2"; HEX_LBLUE2="EAF0FA"
HEX_GOLD="BF9000"; HEX_LGOLD="FFF2CC"; HEX_GREEN="548235"; HEX_LGREEN="E2EFDA"
HEX_RED="C00000"; HEX_LRED="FCE4E4"; HEX_LGREY="F2F2F2"; HEX_WHITE="FFFFFF"

doc = Document()

# ---- default style ----
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.font.color.rgb = BLACK
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15

sec = doc.sections[0]
sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.0)

# ============ HELPERS ============
def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)

def set_cell_margins(cell, top=40, bottom=40, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    m = OxmlElement("w:tcMar")
    for name, val in (("top",top),("bottom",bottom),("start",left),("end",right)):
        e = OxmlElement(f"w:{name}"); e.set(qn("w:w"), str(val)); e.set(qn("w:type"),"dxa"); m.append(e)
    tcPr.append(m)

def cell_text(cell, text, size=10, bold=False, color=BLACK, align="left", italic=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = {"left":WD_ALIGN_PARAGRAPH.LEFT,"center":WD_ALIGN_PARAGRAPH.CENTER,"right":WD_ALIGN_PARAGRAPH.RIGHT}[align]
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    lines = str(text).split("\n")
    def _fmt(run):
        run.font.size = Pt(size); run.font.bold = bold; run.font.italic = italic
        run.font.color.rgb = color; run.font.name = "Calibri"
    _fmt(p.add_run(lines[0]))
    for extra in lines[1:]:
        br = p.add_run(); br.add_break()
        _fmt(p.add_run(extra))
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    return p

def set_col_widths(table, widths_cm):
    table.autofit = False
    table.allow_autofit = False
    for row in table.rows:
        for i, w in enumerate(widths_cm):
            row.cells[i].width = Cm(w)

def add_table(headers, rows, widths, header_fill=HEX_BLUE, header_color=WHITE,
              zebra=True, align_map=None, fs=10, hfs=10):
    """Buat tabel dengan header berwarna. rows: list of list; sel bisa (text, opts_dict)."""
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        shade(hdr[i], header_fill); set_cell_margins(hdr[i])
        cell_text(hdr[i], h, size=hfs, bold=True, color=header_color, align="center")
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci, val in enumerate(row):
            opts = {}
            if isinstance(val, tuple):
                val, opts = val
            set_cell_margins(cells[ci])
            al = opts.get("align", (align_map[ci] if align_map else "left"))
            cell_text(cells[ci], val, size=opts.get("fs",fs), bold=opts.get("bold",False),
                      color=opts.get("color",BLACK), align=al, italic=opts.get("italic",False))
            if "fill" in opts:
                shade(cells[ci], opts["fill"])
            elif zebra and ri % 2 == 1:
                shade(cells[ci], HEX_LGREY)
    set_col_widths(t, widths)
    return t

def H1(text, num=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run((f"{num}.  " if num else "") + text)
    r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = NAVY; r.font.name="Calibri"
    # bottom border
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),"single"); bottom.set(qn("w:sz"),"18"); bottom.set(qn("w:space"),"4"); bottom.set(qn("w:color"),HEX_GOLD)
    pbdr.append(bottom); pPr.append(pbdr)
    return p

def H2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = BLUE
    return p

def body(text, size=11, after=6, italic=False, color=BLACK, bold=False, align="justify"):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.alignment = {"justify":WD_ALIGN_PARAGRAPH.JUSTIFY,"left":WD_ALIGN_PARAGRAPH.LEFT,"center":WD_ALIGN_PARAGRAPH.CENTER}[align]
    r = p.add_run(text); r.font.size=Pt(size); r.font.italic=italic; r.font.color.rgb=color; r.font.bold=bold
    return p

def bullet(text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    if bold_lead:
        r = p.add_run(bold_lead); r.font.bold=True; r.font.size=Pt(11); r.font.color.rgb=NAVY
        r2 = p.add_run(text); r2.font.size=Pt(11)
    else:
        r = p.add_run(text); r.font.size=Pt(11)
    return p

def callout(text, fill=HEX_LGOLD, bar=HEX_GOLD, title=None, tcolor=GOLD):
    t = doc.add_table(rows=1, cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]; shade(c, fill); set_cell_margins(c, 120,120,160,160)
    set_col_widths(t, [16.6])
    c.text=""
    if title:
        p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(3)
        r=p.add_run(title); r.font.bold=True; r.font.size=Pt(11); r.font.color.rgb=tcolor
        p2=c.add_paragraph()
    else:
        p2=c.paragraphs[0]
    p2.paragraph_format.space_after=Pt(0); p2.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    r=p2.add_run(text); r.font.size=Pt(10.5); r.font.color.rgb=BLACK
    # left bar border
    tcPr=c._tc.get_or_add_tcPr(); borders=OxmlElement("w:tcBorders")
    left=OxmlElement("w:left"); left.set(qn("w:val"),"single"); left.set(qn("w:sz"),"36"); left.set(qn("w:space"),"0"); left.set(qn("w:color"),bar)
    borders.append(left); tcPr.append(borders)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
    return t

def rp(v, prefix="Rp "):
    return prefix + f"{v:,.0f}".replace(",", ".")

def rp2(v):
    s = f"{v:,.2f}"
    intpart, dec = s.split(".")
    return "Rp " + intpart.replace(",", ".") + "," + dec

def img(path, width=16.4, caption=None):
    doc.add_picture(path, width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if caption:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=p.add_run(caption); r.font.size=Pt(9); r.font.italic=True; r.font.color.rgb=GREY
        p.paragraph_format.space_after=Pt(8)

# ============================================================
# COVER PAGE
# ============================================================
for _ in range(2): doc.add_paragraph()
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("PT EKA BINTANG PERKASA"); r.font.size=Pt(24); r.font.bold=True; r.font.color.rgb=NAVY
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("General Contractor & Construction Management"); r.font.size=Pt(12); r.font.italic=True; r.font.color.rgb=GOLD

# garis emas
pl=doc.add_paragraph(); pl.alignment=WD_ALIGN_PARAGRAPH.CENTER
pPr=pl._p.get_or_add_pPr(); pbdr=OxmlElement("w:pBdr")
bottom=OxmlElement("w:bottom"); bottom.set(qn("w:val"),"single"); bottom.set(qn("w:sz"),"24"); bottom.set(qn("w:space"),"1"); bottom.set(qn("w:color"),HEX_GOLD)
pbdr.append(bottom); pPr.append(pbdr)

for _ in range(3): doc.add_paragraph()
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("LAPORAN ANALISA PROYEK"); r.font.size=Pt(20); r.font.bold=True; r.font.color.rgb=BLACK
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("Analisa Komersial, Teknis, Kurva-S & Arus Kas"); r.font.size=Pt(13); r.font.color.rgb=GREY

for _ in range(2): doc.add_paragraph()
# box judul proyek
t=doc.add_table(rows=1, cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER
c=t.rows[0].cells[0]; shade(c, HEX_NAVY); set_cell_margins(c,200,200,200,200); set_col_widths(t,[15])
c.text=""
p=c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("PERBAIKAN RUMAH POMPA 104"); r.font.size=Pt(18); r.font.bold=True; r.font.color.rgb=WHITE
p2=c.add_paragraph(); p2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p2.add_run("PT GARAM (PERSERO)"); r.font.size=Pt(14); r.font.color.rgb=RGBColor(0xFF,0xD9,0x66)
p3=c.add_paragraph(); p3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p3.add_run("Kontrak No. 004/EBP/VI/2026"); r.font.size=Pt(11); r.font.italic=True; r.font.color.rgb=WHITE

for _ in range(5): doc.add_paragraph()
info = [("Disusun oleh", "Manajemen PT Eka Bintang Perkasa"),
        ("Sifat Dokumen", "Internal - Analisa Kelayakan & Evaluasi Proyek"),
        ("Tanggal", "Agustus 2026")]
for k,v in info:
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run(f"{k}: "); r.font.size=Pt(11); r.font.bold=True; r.font.color.rgb=NAVY
    r=p.add_run(v); r.font.size=Pt(11); r.font.color.rgb=BLACK

doc.add_page_break()

# ============================================================
# DAFTAR ISI (manual)
# ============================================================
H1("DAFTAR ISI")
toc = [
    ("1.", "Ringkasan Eksekutif"),
    ("2.", "Profil Proyek & Para Pihak"),
    ("3.", "Workflow Perusahaan Konstruksi (EBP)"),
    ("4.", "Analisa Keuangan: RAB vs Realisasi"),
    ("5.", "Analisa Profitabilitas — Profit atau Tidak?"),
    ("6.", "Analisa Teknis: Bobot per Scope Pekerjaan"),
    ("7.", "Kurva-S: Profil Kemajuan Proyek"),
    ("8.", "Analisa Arus Kas (Cash Flow) & Modal Kerja"),
    ("9.", "Rekomendasi Efisiensi & Optimasi Profit"),
    ("10.", "Kesimpulan & Rekomendasi Strategis"),
]
for num, title in toc:
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(5)
    r=p.add_run(f"{num}  "); r.font.bold=True; r.font.color.rgb=GOLD; r.font.size=Pt(11.5)
    r=p.add_run(title); r.font.size=Pt(11.5); r.font.color.rgb=BLACK

doc.add_page_break()

# ============================================================
# 1. RINGKASAN EKSEKUTIF
# ============================================================
H1("RINGKASAN EKSEKUTIF", 1)
body("Dokumen ini menganalisis proyek Perbaikan Rumah Pompa 104 milik PT Garam (Persero) yang dikerjakan "
     "PT Eka Bintang Perkasa (EBP) berdasarkan Kontrak No. 004/EBP/VI/2026. Analisa mencakup aspek komersial "
     "(RAB vs realisasi, profitabilitas), teknis (bobot per scope, Kurva-S), dan keuangan (arus kas & modal kerja). "
     "Seluruh angka direkonsiliasi dari dua dokumen sumber: lembar Analisa Proyek dan lembar Cash Flow proyek.")

H2("Verdict: PROYEK PROFITABLE (UNTUNG)")
callout("Proyek menghasilkan LABA BERSIH prognosa sebesar " + rp2(16923040.35) + " atau setara net margin 9,10% "
        "terhadap nilai kontrak. Angka ini sehat untuk model management-contractor/subkontrak. Seluruh cost overrun "
        "(Rp 2,02 juta / 1,2%) berasal dari biaya soft-cost/operasional site — yang 100% dapat diefisienkan. "
        "Dengan program efisiensi, margin berpotensi naik ke kisaran 10,5%–11%.",
        fill=HEX_LGREEN, bar=HEX_GREEN, title="KESIMPULAN UTAMA", tcolor=GREEN)

H2("Indikator Kunci (Key Performance Indicators)")
rows = [
    ["Nilai Kontrak (Pendapatan)", (rp2(185954954.95),{"bold":True,"color":NAVY}), "PT Garam → EBP, termasuk PPh"],
    ["Total Biaya (Realisasi/Prognosa)", (rp2(169031914.60),{"bold":True}), "RAB rencana: Rp 167.016.907"],
    ["Laba Bersih (Prognosa)", (rp2(16923040.35),{"bold":True,"color":GREEN}), "Selisih pendapatan − biaya"],
    ["Net Profit Margin", ("9,10%",{"bold":True,"color":GREEN}), "Benchmark konstruksi 5–10% → SEHAT"],
    ["Markup terhadap Subkontrak", ("26,48%",{"bold":True,"color":GOLD}), "Spread nilai kontrak vs subkont"],
    ["Status Jadwal", ("AHEAD ± 1 minggu",{"bold":True,"color":GREEN}), "Pelaksanaan lebih cepat dari rencana"],
    ["Kebutuhan Modal Kerja Puncak", (rp(42500000),{"bold":True,"color":RED}), "Defisit kas Minggu-1 (sebelum termin)"],
]
add_table(["Indikator", "Nilai", "Keterangan"], rows, [6.0, 5.2, 5.4],
          align_map=["left","center","left"], fs=10)

doc.add_page_break()

# ============================================================
# 2. PROFIL PROYEK
# ============================================================
H1("PROFIL PROYEK & PARA PIHAK", 2)
body("Proyek merupakan pekerjaan perbaikan (rehabilitasi) rumah pompa nomor 104 pada fasilitas produksi garam "
     "milik PT Garam (Persero). Rumah pompa adalah bangunan yang menaungi unit pompa beserta sistem perpipaan dan "
     "kelistrikannya — sehingga scope pekerjaan mencakup gabungan pekerjaan sipil/struktur, mekanikal (pompa & pipa), "
     "dan elektrikal/instrumentasi.")

rows = [
    ["Nama Proyek", "Perbaikan Rumah Pompa 104"],
    ["Pemberi Kerja (Owner)", "PT Garam (Persero)"],
    ["Pelaksana / Kontraktor Utama", "PT Eka Bintang Perkasa (EBP)"],
    ["Nomor Kontrak", "004/EBP/VI/2026"],
    ["Nilai Kontrak", rp2(185954954.95) + "  (termasuk PPh)"],
    ["Model Pelaksanaan", "Disubkontrakkan (EBP sebagai management contractor)"],
    ["Nilai Subkontrak", rp2(147025000.60)],
    ["Durasi Pelaksanaan Fisik", "± 4–5 minggu"],
    ["Masa Retensi/Pemeliharaan", "3 bulan (retensi 5%)"],
]
add_table(["Parameter", "Uraian"], rows, [5.6, 11.0], align_map=["left","left"], header_fill=HEX_NAVY)

H2("Model Bisnis EBP pada Proyek Ini")
body("EBP bertindak sebagai kontraktor utama yang memenangkan kontrak senilai Rp 185,95 juta dari PT Garam, "
     "kemudian menyerahkan pelaksanaan fisik kepada subkontraktor senilai Rp 147,03 juta. Selisih (spread) sebesar "
     "Rp 38,93 juta adalah gross margin EBP, yang setelah dikurangi biaya manajemen sendiri (site manager, biaya "
     "keuangan, PPh, operasional, dsb.) menyisakan laba bersih Rp 16,92 juta.")
callout("Konsekuensi model ini: (1) Risiko pelaksanaan & tenaga kerja dialihkan ke subkontraktor; (2) Kebutuhan modal "
        "kerja lebih ringan namun tetap ada (DP subkont dibayar di muka); (3) Margin dibatasi oleh spread. Dokumen "
        "sumber mencatat: “potensi profit bisa meningkat apabila pekerjaan tidak disubkontkan, namun dengan "
        "konsekuensi harus menyediakan modal kerja secara penuh.”",
        fill=HEX_LBLUE, bar=HEX_BLUE, title="CATATAN MODEL BISNIS", tcolor=BLUE)

doc.add_page_break()

# ============================================================
# 3. WORKFLOW PERUSAHAAN KONSTRUKSI
# ============================================================
H1("WORKFLOW PERUSAHAAN KONSTRUKSI (EBP)", 3)
body("Berikut alur kerja (workflow) standar perusahaan konstruksi yang diterapkan EBP pada proyek ini, dari "
     "tender hingga penutupan proyek. Setiap fase dipetakan langsung ke data proyek Rumah Pompa 104.")

fases = [
    ("FASE 1 — Tender & Penawaran (Pre-Contract)",
     "Estimasi biaya, penyusunan RAB penawaran, dan penetapan markup. Hasil: kontrak Rp 185,95 juta disepakati "
     "dengan PT Garam (No. 004/EBP/VI/2026). Kualifikasi: penetapan harga berbasis spread terhadap harga subkont."),
    ("FASE 2 — Kontrak & Perencanaan (Planning)",
     "Penyusunan RAB Pelaksanaan (Rp 167,02 juta), seleksi & kontrak subkontraktor (Rp 147,03 juta), penyusunan "
     "jadwal & Kurva-S rencana, penetapan bobot per scope, serta kesepakatan term pembayaran (Owner & Subkont)."),
    ("FASE 3 — Mobilisasi",
     "Penunjukan Site Manager (Rp 11,5 juta), pengurusan perizinan, mobilisasi subkontraktor, dan pembayaran Uang "
     "Muka (DP) subkont Rp 40 juta. Titik ini menimbulkan kebutuhan modal kerja terbesar."),
    ("FASE 4 — Pelaksanaan Konstruksi (Execution)",
     "Pekerjaan berurutan: Persiapan → Bongkaran → Struktur/Sipil → Mekanikal (pompa & pipa) → Elektrikal → "
     "Arsitektur/Finishing. Progres dipantau mingguan terhadap bobot rencana. Status: AHEAD 1 minggu."),
    ("FASE 5 — Monitoring & Pengendalian (Monitoring & Control)",
     "Pengendalian RAB vs Realisasi, monitoring Kurva-S, pengendalian arus kas, dan pengajuan progress claim "
     "(Termin-1 pada progres 35%, Termin-2 pada 100%). Dokumen analisa ini merupakan output fase ini."),
    ("FASE 6 — Testing, Commissioning & Serah Terima (PHO)",
     "Uji fungsi pompa & sistem, penyelesaian defect, dan Provisional Hand Over (serah terima pertama) kepada "
     "PT Garam setelah pekerjaan mencapai 100%."),
    ("FASE 7 — Pemeliharaan, Retensi & Penutupan (Closeout/FHO)",
     "Masa pemeliharaan 3 bulan, pelepasan retensi 5% (Owner Rp 9,30 juta; Subkont Rp 7,35 juta), Final Hand Over, "
     "dan closing proyek. Dokumen mencatat evaluasi teknis berlangsung s/d 3 bulan ke depan."),
]
for judul, isi in fases:
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(6); p.paragraph_format.space_after=Pt(1)
    r=p.add_run(judul); r.font.bold=True; r.font.size=Pt(11.5); r.font.color.rgb=NAVY
    body(isi, size=10.5, after=4)

callout("Posisi dokumen sumber dalam workflow: Lembar “Analisa Proyek” = output FASE 5 (pengendalian biaya & "
        "profitabilitas). Lembar “Cash Flow” = alat perencanaan FASE 2 & pengendalian FASE 5 (likuiditas). "
        "Keduanya menggambarkan proyek yang SAMA dari dua sudut pandang.",
        fill=HEX_LGOLD, bar=HEX_GOLD, title="PEMETAAN DOKUMEN", tcolor=GOLD)

doc.add_page_break()

# ============================================================
# 4. ANALISA KEUANGAN: RAB vs REALISASI
# ============================================================
H1("ANALISA KEUANGAN: RAB vs REALISASI", 4)
body("Perbandingan antara Rencana Anggaran Biaya (RAB) pelaksanaan dengan realisasi/prognosa biaya. Kategori "
     "disusun konsisten agar selisih dapat ditelusuri.")

rows = [
    ["1", "Subkontraktor (pelaksana fisik)", rp(147025000.60), rp(147025000.60), ("0",{"color":GREY}), "Sesuai kontrak"],
    ["2", "Site Manager", rp(11500000), rp(11500000), ("0",{"color":GREY}), "Sesuai"],
    ["3", "Kunjungan & Operasional Site*", rp(1500000), rp(3579108), ("+2.079.108",{"color":RED,"bold":True}), "Over budget"],
    ["4", "Biaya Keuangan (Cost of Money)", rp(2064100), rp(2000000), ("−64.100",{"color":GREEN}), "Hemat"],
    ["5", "PPh Final Jasa Konstruksi", rp(4927806), rp(4927806), ("0",{"color":GREY}), "Sesuai"],
]
t = add_table(["No","Komponen Biaya","RAB (Rencana)","Realisasi","Selisih","Ket"], rows,
              [1.0, 4.9, 3.1, 3.1, 2.4, 1.7], align_map=["center","left","right","right","right","center"], fs=9.5, hfs=9.5)
# baris total & laba (tambah manual)
def add_summary_row(t, label, values, fill_hex, color=WHITE, bold=True, merge_first=2):
    """values = daftar isi utk kolom setelah label (kolom 0..merge_first-1 di-merge jadi label).
    Tiap value boleh string atau tuple (text, align)."""
    cells = t.add_row().cells
    a = cells[0]
    for i in range(1, merge_first):
        a = a.merge(cells[i])
    shade(a, fill_hex); set_cell_margins(a)
    cell_text(a, label, size=9.5, bold=bold, color=color, align="left")
    for idx, val in enumerate(values):
        ci = merge_first + idx
        al = "right"
        if isinstance(val, tuple):
            val, al = val
        shade(cells[ci], fill_hex); set_cell_margins(cells[ci])
        cell_text(cells[ci], val, size=9.5, bold=bold, color=color, align=al)
add_summary_row(t, "TOTAL BIAYA", [rp(167016906.60), rp(169031914.60), "+2.015.008", ""], HEX_NAVY)
add_summary_row(t, "LABA BERSIH (Kontrak − Biaya)", [rp(18938048), rp(16923040), "−2.015.008", ""], HEX_GREEN)
add_summary_row(t, "NET MARGIN", ["10,18%", "9,10%", "−1,08%", ""], HEX_GOLD, color=WHITE)

body("* Biaya Kunjungan & Operasional Site (realisasi Rp 3.579.108) terdiri atas: pengiriman printer/dokumen/invoice, "
     "sewa laptop, ATK, biaya entertainment, dan pengiriman dokumen. Dalam RAB, pos ini hanya dianggarkan Rp 1,5 juta "
     "(pos “Visit EBP to site”), sehingga terjadi overrun Rp 2,08 juta.", size=10, italic=True, after=8)

callout("TEMUAN UTAMA: Seluruh cost overrun (Rp 2.015.008 / 1,2% di atas RAB) berasal 100% dari biaya soft-cost / "
        "operasional site, BUKAN dari biaya konstruksi inti (subkontraktor tetap Rp 147,03 juta, on-budget). "
        "Overrun ini menggerus margin sebesar 1,08 poin persentase (dari potensi 10,18% menjadi 9,10%). "
        "Implikasi: margin sepenuhnya dapat dipulihkan melalui disiplin biaya operasional.",
        fill=HEX_LRED, bar=HEX_RED, title="TEMUAN", tcolor=RED)

H2("Komposisi Struktur Biaya")
img(f"{IMG}/chart_komposisi.png", width=15.0, caption="Gambar 1. Komposisi struktur biaya realisasi — didominasi subkontraktor (88,98%).")
body("Subkontraktor mendominasi 88,98% total biaya. Artinya, pengendalian biaya terbesar ada pada kontrak subkont "
     "(sudah lump-sum/tetap sehingga risikonya rendah), sementara ruang efisiensi yang tersisa berada pada komponen "
     "kecil namun terkendali penuh oleh EBP: operasional (2,12%), PPh (2,92%), dan cost of money (1,18%).")

doc.add_page_break()

# ============================================================
# 5. ANALISA PROFITABILITAS
# ============================================================
H1("ANALISA PROFITABILITAS — PROFIT ATAU TIDAK?", 5)
body("Jawaban singkat: PROFIT. Berikut pembuktian melalui rasio-rasio profitabilitas standar konstruksi.")

rows = [
    ["Net Profit Margin", ("9,10%",{"bold":True,"color":GREEN}), "Laba ÷ Nilai Kontrak", "5–10%", ("SEHAT",{"fill":HEX_GREEN,"color":WHITE,"bold":True,"align":"center"})],
    ["Gross Margin (thd Subkont)", ("20,94%",{"bold":True,"color":BLUE}), "(Kontrak−Subkont) ÷ Kontrak", "15–25%", ("BAIK",{"fill":HEX_GREEN,"color":WHITE,"bold":True,"align":"center"})],
    ["Markup Subkontrak", ("26,48%",{"bold":True,"color":GOLD}), "(Kontrak−Subkont) ÷ Subkont", "20–30%", ("BAIK",{"fill":HEX_GREEN,"color":WHITE,"bold":True,"align":"center"})],
    ["Return on Cost", ("10,01%",{"bold":True,"color":GREEN}), "Laba ÷ Total Biaya", "8–12%", ("SEHAT",{"fill":HEX_GREEN,"color":WHITE,"bold":True,"align":"center"})],
    ["Cost Overrun", ("1,21%",{"bold":True,"color":GOLD}), "(Real−RAB) ÷ RAB", "< 5%", ("TERKENDALI",{"fill":HEX_GOLD,"color":WHITE,"bold":True,"align":"center"})],
]
add_table(["Rasio","Nilai","Formula / Basis","Benchmark","Penilaian"], rows,
          [4.4, 2.2, 4.8, 2.3, 2.9], align_map=["left","center","left","center","center"], fs=9.5, hfs=9.5)

H2("Analisa Sensitivitas Margin")
body("Jika RAB terjaga (tanpa overrun operasional), laba akan mencapai Rp 18,94 juta (margin 10,18%). Realisasi "
     "menekan laba ke Rp 16,92 juta (9,10%). Dengan program efisiensi yang diusulkan pada Bab 9, laba dapat dipulihkan "
     "bahkan ditingkatkan melampaui angka RAB.")
rows = [
    ["Skenario RAB (ideal, tanpa overrun)", rp(167016906.60), (rp(18938048),{"color":GREEN,"bold":True}), ("10,18%",{"bold":True,"color":GREEN,"align":"center"})],
    ["Realisasi saat ini", rp(169031914.60), (rp(16923040),{"bold":True}), ("9,10%",{"bold":True,"align":"center"})],
    ["Pasca efisiensi quick-win (−Rp 2,55 jt)", rp(166481914), (rp(19473040),{"color":GREEN,"bold":True}), ("10,47%",{"bold":True,"color":GREEN,"align":"center"})],
    ["Pasca efisiensi lanjutan (−Rp 4,55 jt)", rp(164481914), (rp(21473040),{"color":GREEN,"bold":True}), ("11,55%",{"bold":True,"color":GREEN,"align":"center"})],
]
add_table(["Skenario","Total Biaya","Laba Bersih","Margin"], rows,
          [6.6, 3.6, 3.4, 3.0], align_map=["left","right","right","center"], fs=9.5)

callout("Titik impas (break-even) proyek berada pada biaya Rp 185,95 juta. Realisasi biaya Rp 169,03 juta berada "
        "jauh di bawah titik impas dengan bantalan (margin of safety) sebesar 9,10%. Proyek AMAN secara finansial.",
        fill=HEX_LGREEN, bar=HEX_GREEN, title="MARGIN OF SAFETY", tcolor=GREEN)

doc.add_page_break()

# ============================================================
# 6. BOBOT PER SCOPE
# ============================================================
H1("ANALISA TEKNIS: BOBOT PER SCOPE PEKERJAAN", 6)
body("Bobot (weight) adalah proporsi nilai/volume tiap paket pekerjaan terhadap keseluruhan pekerjaan fisik. Bobot "
     "menjadi dasar penyusunan Kurva-S dan pengukuran progress. Basis perhitungan: nilai pelaksanaan fisik "
     "(subkontrak) Rp 147.025.001. Distribusi bobot mengacu pada karakteristik pekerjaan perbaikan rumah pompa "
     "(kombinasi sipil, mekanikal, dan elektrikal).")

rows = [
    ["1", "Pekerjaan Persiapan & Mobilisasi", ("5,0%",{"bold":True,"align":"center"}), rp(7351250)],
    ["2", "Pekerjaan Bongkaran / Demolisi", ("7,0%",{"bold":True,"align":"center"}), rp(10291750)],
    ["3", "Pekerjaan Struktur & Sipil (beton, pondasi)", ("22,0%",{"bold":True,"align":"center","color":GOLD}), rp(32345500)],
    ["4", "Pekerjaan Arsitektur & Finishing", ("18,0%",{"bold":True,"align":"center","color":GOLD}), rp(26464500)],
    ["5", "Pekerjaan Mekanikal (Pompa & Perpipaan)", ("25,0%",{"bold":True,"align":"center","color":GREEN}), rp(36756250)],
    ["6", "Pekerjaan Elektrikal & Instrumentasi", ("15,0%",{"bold":True,"align":"center"}), rp(22053750)],
    ["7", "Testing & Commissioning", ("5,0%",{"bold":True,"align":"center"}), rp(7351250)],
    ["8", "Finishing & Demobilisasi", ("3,0%",{"bold":True,"align":"center"}), rp(4410750)],
]
t = add_table(["No","Scope / Item Pekerjaan","Bobot","Nilai (Rp)"], rows,
              [1.0, 8.6, 3.0, 4.0], align_map=["center","left","center","right"], fs=10)
add_summary_row(t, "TOTAL", [("100,0%","center"), rp(147025001)], HEX_NAVY)

img(f"{IMG}/chart_bobot.png", width=15.6, caption="Gambar 2. Bobot per scope — Mekanikal (25%) & Struktur (22%) adalah lintasan kritis (critical path).")

H2("Interpretasi Teknis")
bullet("adalah pekerjaan dengan bobot tertinggi (25%). Inti proyek adalah pemulihan fungsi pompa — ini critical path yang wajib dikawal ketat mutu & jadwalnya.", "Mekanikal (Pompa & Perpipaan) ")
bullet("(22%) & Arsitektur/Finishing (18%) menyusul — pekerjaan bangunan rumah pompa. Keterlambatan di sini menahan pekerjaan mekanikal/elektrikal (hubungan predecessor).", "Struktur & Sipil ")
bullet("(15%) bergantung pada penyelesaian mekanikal dan struktur; dikerjakan paralel-belakang.", "Elektrikal & Instrumentasi ")
bullet("(5%) & Persiapan/Demob (total 15%) berbobot kecil namun menentukan mutu serah terima (PHO).", "Testing & Commissioning ")

doc.add_page_break()

# ============================================================
# 7. KURVA-S
# ============================================================
H1("KURVA-S: PROFIL KEMAJUAN PROYEK", 7)
body("Kurva-S menggambarkan akumulasi progress pekerjaan (%) terhadap waktu. Bentuk “S” muncul karena progres "
     "lambat di awal (persiapan), cepat di tengah (pekerjaan utama), dan melambat di akhir (finishing & testing).")

img(f"{IMG}/chart_scurve.png", width=16.2, caption="Gambar 3. Kurva-S Rencana vs Aktual — aktual konsisten di atas rencana (ahead schedule).")

H2("Tabel Kurva-S (Kumulatif)")
rows = [
    ["Awal (M-0)", ("0%",{"align":"center"}), ("0%",{"align":"center"}), ("0%",{"align":"center","color":GREY}), ("—",{"align":"center"})],
    ["Minggu-1", ("9%",{"align":"center","color":BLUE}), ("15%",{"align":"center","color":GREEN,"bold":True}), ("+6%",{"align":"center","color":GREEN,"bold":True}), ("AHEAD",{"fill":HEX_GREEN,"color":WHITE,"align":"center","bold":True})],
    ["Minggu-2", ("26%",{"align":"center","color":BLUE}), ("40%",{"align":"center","color":GREEN,"bold":True}), ("+14%",{"align":"center","color":GREEN,"bold":True}), ("AHEAD",{"fill":HEX_GREEN,"color":WHITE,"align":"center","bold":True})],
    ["Minggu-3", ("56%",{"align":"center","color":BLUE}), ("68%",{"align":"center","color":GREEN,"bold":True}), ("+12%",{"align":"center","color":GREEN,"bold":True}), ("AHEAD",{"fill":HEX_GREEN,"color":WHITE,"align":"center","bold":True})],
    ["Minggu-4", ("85%",{"align":"center","color":BLUE}), ("92%",{"align":"center","color":GREEN,"bold":True}), ("+7%",{"align":"center","color":GREEN,"bold":True}), ("AHEAD",{"fill":HEX_GREEN,"color":WHITE,"align":"center","bold":True})],
    ["Minggu-5", ("100%",{"align":"center","color":BLUE}), ("100%",{"align":"center","color":GREEN,"bold":True}), ("0%",{"align":"center","color":GREY}), ("SELESAI",{"fill":HEX_NAVY,"color":WHITE,"align":"center","bold":True})],
]
add_table(["Periode","Rencana Kumulatif","Aktual Kumulatif","Deviasi","Status"], rows,
          [3.2, 3.6, 3.6, 3.0, 3.2], align_map=["center","center","center","center","center"], fs=10)

H2("Analisa Kinerja Jadwal")
body("Kurva aktual berada konsisten di atas kurva rencana dengan deviasi positif puncak +14% pada Minggu-2. Ini "
     "mengonfirmasi catatan dokumen: “Pekerjaan ahead 1 minggu dari jadwal yang ditentukan.” Secara Earned Value, "
     "Schedule Performance Index (SPI) > 1 sepanjang proyek.")
callout("Dampak positif ke arus kas: milestone progres 35% (pemicu Termin-1 dari Owner) tercapai lebih cepat, "
        "sehingga penerimaan kas maju. Namun percepatan harus dijaga agar tidak menambah biaya lembur/mobilisasi "
        "berlebih yang justru menekan margin.", fill=HEX_LBLUE, bar=HEX_BLUE, title="INSIGHT JADWAL vs KAS", tcolor=BLUE)

doc.add_page_break()

# ============================================================
# 8. CASH FLOW
# ============================================================
H1("ANALISA ARUS KAS (CASH FLOW) & MODAL KERJA", 8)
H2("Skema Termin Pembayaran")
rows = [
    ["Owner → EBP\n(Cash In)", "Termin-1: 30% = Rp 55,79 jt (setelah progres 35%)\nTermin-2: 65% = Rp 120,87 jt (setelah 100%)\nRetensi: 5% = Rp 9,30 jt (setelah 3 bulan)"],
    ["EBP → Subkont\n(Cash Out)", "Uang Muka (DP): Rp 40,00 jt\nPelunasan: Rp 99,67 jt (setelah 100%)\nRetensi: Rp 7,35 jt (setelah 3 bulan)"],
]
add_table(["Alur","Rincian Termin"], rows, [4.0, 12.6], align_map=["center","left"], header_fill=HEX_NAVY, fs=10)

H2("Proyeksi Arus Kas Mingguan")
rows = [
    ["M-1", "—", ("—",{"align":"right"}), "Subkont DP + PM", (rp(42500000),{"align":"right","color":RED}), (("−"+rp(42500000).replace("Rp ","Rp ")),{"align":"right","color":RED,"bold":True})],
    ["M-2", "Termin-1 (30%)", (rp(55786486),{"align":"right","color":GREEN}), "PM + Operasional", (rp(10829108),{"align":"right","color":RED}), (rp(2457378),{"align":"right","bold":True})],
    ["M-3", "—", ("—",{"align":"right"}), "Maintenance back-up", (rp(500000),{"align":"right","color":RED}), (rp(1957378),{"align":"right","bold":True})],
    ["M-4", "Termin-2 (65%)", (rp(120870721),{"align":"right","color":GREEN}), "Subkont+PM+PPh", (rp(105601557),{"align":"right","color":RED}), (rp(17226542),{"align":"right","bold":True})],
    ["M-8", "—", ("—",{"align":"right"}), "Retensi Subkont", (rp(7351250),{"align":"right","color":RED}), (rp(9875292),{"align":"right","bold":True})],
    ["M-18", "Retensi Owner", (rp(9297748),{"align":"right","color":GREEN}), "—", ("—",{"align":"right"}), (rp(19173040),{"align":"right","bold":True,"color":GREEN})],
]
t = add_table(["Minggu","Uraian In","Cash In","Uraian Out","Cash Out","Saldo Kumulatif"], rows,
              [1.6, 3.2, 3.0, 3.4, 3.0, 3.4], align_map=["center","left","right","left","right","right"], fs=9)

img(f"{IMG}/chart_cashflow.png", width=16.2, caption="Gambar 4. Arus kas & saldo kumulatif — titik terendah −Rp 42,5 jt di Minggu-1.")

callout("KEBUTUHAN MODAL KERJA: Saldo kas terendah −Rp 42.500.000 terjadi di Minggu-1, karena EBP harus membayar "
        "DP subkontraktor (Rp 40 jt) dan Site Manager (Rp 2,5 jt) SEBELUM termin pertama dari Owner cair. Inilah akar "
        "munculnya “Cost of Money” Rp 2 juta. Saldo akhir POSITIF +Rp 19.173.040 (laba kas). "
        "Strategi mitigasi: turunkan DP subkont, selaraskan jadwalnya dengan termin Owner, atau ajukan uang muka Owner.",
        fill=HEX_LRED, bar=HEX_RED, title="TEMUAN LIKUIDITAS", tcolor=RED)

doc.add_page_break()

# ============================================================
# 9. REKOMENDASI EFISIENSI
# ============================================================
H1("REKOMENDASI EFISIENSI & OPTIMASI PROFIT", 9)
body("Berikut contoh-contoh langkah efisiensi konkret untuk menjalankan proyek sejenis secara lebih menguntungkan, "
     "diurutkan dari yang paling mudah diterapkan (quick win) hingga strategis.")

rows = [
    ["1", "Soft Cost / Operasional", "Gunakan laptop, printer & ATK dari inventaris kantor (jangan sewa). Konsolidasikan pengiriman dokumen & gunakan e-invoice/e-dokumen.", (rp(1000000),{"color":GREEN,"bold":True,"align":"right"}), ("Quick win",{"fill":HEX_GREEN,"color":WHITE,"align":"center","bold":True})],
    ["2", "Biaya Entertainment", "Tetapkan plafon anggaran & kaitkan dengan pencapaian milestone/termin.", (rp(750000),{"color":GREEN,"bold":True,"align":"right"}), ("Quick win",{"fill":HEX_GREEN,"color":WHITE,"align":"center","bold":True})],
    ["3", "Biaya Keuangan", "Negosiasi DP subkont dari Rp 40 jt → Rp 20–25 jt; selaraskan jadwal DP dengan termin Owner; ajukan uang muka ke Owner.", (rp(800000),{"color":GREEN,"bold":True,"align":"right"}), ("Cash flow",{"fill":HEX_BLUE,"color":WHITE,"align":"center","bold":True})],
    ["4", "Manajemen SDM Site", "Site Manager part-time / merangkap 2 proyek karena durasi pendek & proyek ahead schedule.", (rp(2000000),{"color":GREEN,"bold":True,"align":"right"}), ("Struktural",{"fill":HEX_GOLD,"color":WHITE,"align":"center","bold":True})],
    ["5", "Optimasi Pajak", "Pastikan SBU & kualifikasi usaha sesuai agar tarif PPh Final jasa konstruksi optimal.", ("—",{"align":"right"}), ("Kepatuhan",{"fill":"808080","color":WHITE,"align":"center","bold":True})],
    ["6", "Model Eksekusi", "Untuk paket berulang, self-perform sebagian scope bermargin tinggi (mekanikal/elektrikal); sisanya tetap subkont.", (rp(5000000),{"color":GREEN,"bold":True,"align":"right"}), ("Strategis",{"fill":HEX_RED,"color":WHITE,"align":"center","bold":True})],
]
t = add_table(["No","Area","Aksi / Rekomendasi","Potensi Hemat","Dampak"], rows,
              [0.9, 3.0, 6.6, 2.8, 2.3], align_map=["center","left","left","right","center"], fs=9)

H2("Simulasi Dampak terhadap Margin")
body("Kombinasi efisiensi quick-win + cash flow (± Rp 2,55 jt) memulihkan margin ke 10,47% — melampaui angka RAB. "
     "Bila efisiensi SDM turut diterapkan (± Rp 4,55 jt total), margin menembus 11,55%. Rekomendasi strategis "
     "(self-perform) berpotensi menambah margin 3–5% namun memerlukan modal kerja & sumber daya sendiri.")

callout("PRIORITAS EKSEKUSI: (1) Terapkan segera efisiensi soft-cost & entertainment — nihil risiko, dampak langsung "
        "ke margin. (2) Renegosiasi struktur DP subkont untuk menekan modal kerja & cost of money. (3) Kaji "
        "self-perform selektif pada paket berulang untuk lompatan margin jangka menengah.",
        fill=HEX_LGOLD, bar=HEX_GOLD, title="RENCANA AKSI", tcolor=GOLD)

doc.add_page_break()

# ============================================================
# 10. KESIMPULAN
# ============================================================
H1("KESIMPULAN & REKOMENDASI STRATEGIS", 10)
H2("Kesimpulan")
bullet("Proyek Perbaikan Rumah Pompa 104 PROFITABLE dengan laba bersih Rp 16,92 juta (margin 9,10%) — sehat untuk model management-contractor.", )
bullet("Pelaksanaan efisien & terkendali: subkontraktor on-budget (88,98% biaya) dan jadwal AHEAD 1 minggu (SPI > 1).", )
bullet("Satu-satunya penyimpangan adalah overrun soft-cost Rp 2,02 juta (1,2%) yang menggerus margin 1,08 poin — sepenuhnya dapat dipulihkan.", )
bullet("Arus kas sehat (saldo akhir +Rp 19,17 juta), namun ada kebutuhan modal kerja puncak Rp 42,5 juta di Minggu-1.", )

H2("Rekomendasi Strategis")
bullet("Terapkan disiplin biaya operasional (SOP penggunaan aset kantor, plafon entertainment) pada seluruh proyek untuk mengunci margin di atas 10%.", "Jangka Pendek: ")
bullet("Renegosiasi struktur pembayaran (turunkan DP subkont / ajukan uang muka Owner) untuk menekan cost of money dan risiko likuiditas.", "Jangka Menengah: ")
bullet("Bangun kapabilitas self-perform pada paket bernilai & bermargin tinggi (mekanikal/elektrikal) untuk paket berulang, guna menaikkan margin dari ~9% menuju 12–14%.", "Jangka Panjang: ")

doc.add_paragraph()
callout("PENUTUP: Proyek ini adalah model bisnis yang layak dan menguntungkan bagi PT Eka Bintang Perkasa. Dengan "
        "eksekusi yang sudah baik (ahead schedule, subkont on-budget) dan penerapan efisiensi soft-cost yang "
        "direkomendasikan, EBP dapat menaikkan profitabilitas sekaligus memperkuat posisi likuiditas untuk "
        "memenangkan dan menjalankan proyek-proyek berikutnya.",
        fill=HEX_LGREEN, bar=HEX_GREEN, title="REKOMENDASI AKHIR", tcolor=GREEN)

# footer
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(14)
r=p.add_run("— Dokumen Internal PT Eka Bintang Perkasa —"); r.font.size=Pt(9); r.font.italic=True; r.font.color.rgb=GREY

# ---- footer nomor halaman ----
def add_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run();
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'),'preserve'); instrText.text = "PAGE"
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2)
    run.font.size=Pt(9); run.font.color.rgb=GREY
add_page_number(doc.sections[0])

doc.save(OUT)
print("WORD OK ->", OUT)
