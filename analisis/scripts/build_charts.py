# -*- coding: utf-8 -*-
"""Generate grafik PNG untuk laporan Word (Kurva-S, Bobot, Komposisi Biaya, Cash Flow)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

import os
OUTDIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "charts"))
os.makedirs(OUTDIR, exist_ok=True)

NAVY="#1F3864"; BLUE="#2E5496"; GOLD="#BF9000"; GREEN="#548235"; RED="#C00000"; LGREY="#F2F2F2"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":11, "axes.edgecolor":"#7F7F7F"})

# ---------- 1. KURVA-S ----------
weeks = ["M-0","M-1","M-2","M-3","M-4","M-5"]
plan = [0, 9, 26, 56, 85, 100]
act  = [0, 15, 40, 68, 92, 100]
fig, ax = plt.subplots(figsize=(9.2, 4.9))
x = np.arange(len(weeks))
ax.plot(x, plan, "-o", color=BLUE, lw=2.6, ms=7, label="Rencana (Plan)", zorder=3)
ax.plot(x, act, "--s", color=GREEN, lw=2.6, ms=7, label="Aktual (Actual)", zorder=4)
ax.fill_between(x, plan, act, where=[a>=p for a,p in zip(act,plan)], color=GREEN, alpha=0.10, zorder=1)
# milestone 35%
ax.axhline(35, color=GOLD, ls=":", lw=1.6, alpha=0.9)
ax.text(0.05, 37, "Milestone 35% (pemicu Termin-1 Owner)", color=GOLD, fontsize=9, fontweight="bold")
for xi, (p, a) in enumerate(zip(plan, act)):
    if xi>0:
        ax.annotate(f"{p}%", (xi, p), textcoords="offset points", xytext=(0,-16), ha="center", color=BLUE, fontsize=8.5)
        ax.annotate(f"{a}%", (xi, a), textcoords="offset points", xytext=(0,9), ha="center", color=GREEN, fontsize=8.5, fontweight="bold")
ax.set_title("KURVA-S : PROFIL KEMAJUAN PROYEK (Rencana vs Aktual)", fontsize=13, fontweight="bold", color=NAVY, pad=12)
ax.set_xlabel("Periode (Minggu)"); ax.set_ylabel("Progress Kumulatif (%)")
ax.set_xticks(x); ax.set_xticklabels(weeks)
ax.set_ylim(0, 108); ax.set_yticks(range(0,101,20))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{int(v)}%"))
ax.grid(axis="y", ls="--", alpha=0.4)
ax.legend(loc="lower right", frameon=True, fontsize=10)
ax.text(0.02, 1.02, "Status: AHEAD ± 1 minggu", transform=ax.transAxes, color=GREEN, fontweight="bold", fontsize=10)
plt.tight_layout()
plt.savefig(f"{OUTDIR}/chart_scurve.png", dpi=150, bbox_inches="tight")
plt.close()

# ---------- 2. BOBOT PER SCOPE ----------
scopes = ["1. Persiapan & Mobilisasi","2. Bongkaran/Demolisi","3. Struktur & Sipil",
          "4. Arsitektur & Finishing","5. Mekanikal (Pompa & Pipa)","6. Elektrikal & Instrumentasi",
          "7. Testing & Commissioning","8. Finishing & Demobilisasi"]
bobot = [5,7,22,18,25,15,5,3]
colors = [BLUE if b<20 else GOLD for b in bobot]
colors = [GREEN if b==max(bobot) else (GOLD if b>=18 else BLUE) for b in bobot]
fig, ax = plt.subplots(figsize=(9.2, 4.9))
y = np.arange(len(scopes))[::-1]
bars = ax.barh(y, bobot, color=colors, edgecolor="white", height=0.66)
for yi, b in zip(y, bobot):
    ax.text(b+0.4, yi, f"{b}%", va="center", fontsize=10, fontweight="bold", color=NAVY)
ax.set_yticks(y); ax.set_yticklabels(scopes, fontsize=9.5)
ax.set_xlabel("Bobot terhadap Total Pekerjaan Fisik (%)")
ax.set_title("BOBOT PER SCOPE PEKERJAAN — Perbaikan Rumah Pompa 104", fontsize=12.5, fontweight="bold", color=NAVY, pad=12)
ax.set_xlim(0, 30)
ax.grid(axis="x", ls="--", alpha=0.4)
plt.tight_layout()
plt.savefig(f"{OUTDIR}/chart_bobot.png", dpi=150, bbox_inches="tight")
plt.close()

# ---------- 3. KOMPOSISI BIAYA (DONUT) ----------
labels = ["Subkontraktor","Site Manager","PPh Final","Operasional & Kunjungan","Cost of Money"]
vals = [147025000.60, 11500000, 4927806, 3579108, 2000000]
cols = [NAVY, BLUE, GOLD, GREEN, RED]
fig, ax = plt.subplots(figsize=(8.6, 5.0))
wedges, _ = ax.pie(vals, colors=cols, startangle=90, counterclock=False,
                   wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2))
ax.set_title("KOMPOSISI STRUKTUR BIAYA REALISASI (Total Rp 169,03 juta)", fontsize=12.5, fontweight="bold", color=NAVY, pad=14)
total=sum(vals)
leg = [f"{l}  —  Rp {v/1e6:,.2f} jt ({v/total*100:.1f}%)" for l,v in zip(labels, vals)]
ax.legend(wedges, leg, loc="center left", bbox_to_anchor=(0.92, 0.5), fontsize=9.5, frameon=False)
ax.text(0,0,"88,98%\nSubkont", ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)
plt.tight_layout()
plt.savefig(f"{OUTDIR}/chart_komposisi.png", dpi=150, bbox_inches="tight")
plt.close()

# ---------- 4. CASH FLOW (bar in/out + line saldo) ----------
cfw = ["M-1","M-2","M-3","M-4","M-8","M-18"]
cin  = [0, 55.786, 0, 120.871, 0, 9.298]
cout = [42.5, 10.829, 0.5, 105.602, 7.351, 0]
saldo=[]; s=0
for i,o in zip(cin,cout):
    s += i-o; saldo.append(s)
fig, ax = plt.subplots(figsize=(9.2, 4.9))
x = np.arange(len(cfw)); w=0.38
ax.bar(x-w/2, cin, w, label="Cash In", color=GREEN, edgecolor="white")
ax.bar(x+w/2, cout, w, label="Cash Out", color=RED, alpha=0.85, edgecolor="white")
ax2 = ax.twinx()
ax2.plot(x, saldo, "-o", color=NAVY, lw=2.6, ms=7, label="Saldo Kumulatif", zorder=5)
ax2.axhline(0, color="#7F7F7F", lw=1)
for xi, sv in zip(x, saldo):
    ax2.annotate(f"{sv:,.1f}", (xi, sv), textcoords="offset points", xytext=(0, 10 if sv>=0 else -14),
                 ha="center", fontsize=8.3, fontweight="bold", color=NAVY)
ax.set_title("PROYEKSI ARUS KAS & SALDO KUMULATIF (Rp juta)", fontsize=12.5, fontweight="bold", color=NAVY, pad=12)
ax.set_xticks(x); ax.set_xticklabels(cfw); ax.set_xlabel("Periode (Minggu)")
ax.set_ylabel("Cash In / Out (Rp juta)"); ax2.set_ylabel("Saldo Kumulatif (Rp juta)")
ax.legend(loc="upper left", fontsize=9); ax2.legend(loc="lower right", fontsize=9)
ax.grid(axis="y", ls="--", alpha=0.35)
ax.annotate("Titik terendah:\n-Rp 42,5 jt (modal kerja)", (0, 0), xytext=(0.7, -30),
            textcoords="data", fontsize=8.5, color=RED, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=RED))
plt.tight_layout()
plt.savefig(f"{OUTDIR}/chart_cashflow.png", dpi=150, bbox_inches="tight")
plt.close()

print("Charts generated: scurve, bobot, komposisi, cashflow")
