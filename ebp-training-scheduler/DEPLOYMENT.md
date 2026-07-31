# Status Deployment — ekabintangperkasa.com

Terakhir diverifikasi: 31 Juli 2026

## Lingkungan

| | |
|---|---|
| Situs | https://www.ekabintangperkasa.com |
| WordPress | 7.0.2 |
| Elementor | 4.2.1 |
| Tema | Page Builder Framework |

## Sudah Terpasang

- **Plugin aktif.** File terverifikasi ada di
  `/wp-content/plugins/ebp-training-scheduler/` dan post type
  `training-schedule` terdaftar di admin.
- **Halaman scheduler live** — page ID `5754`:
  https://www.ekabintangperkasa.com/training-schedule/
  Berisi shortcode `[ebp-training-calendar]`.

Verifikasi tampilan publik (sebagai pengunjung anonim, tanpa cookie login):

| Cek | Hasil |
|---|---|
| Shortcode ter-render (bukan teks mentah) | OK |
| Wadah kalender + legenda status | OK |
| CSS & JS plugin dimuat | OK |
| Konfigurasi REST ter-inject (`ebpScheduler`) | OK |
| Header/nav situs utuh | OK |
| Tombol admin tidak bocor ke publik | OK |
| `GET /wp-json/ebp-scheduler/v1/trainings` | HTTP 200, `[]` (belum ada jadwal) |
| Halaman `/`, `/about-us/`, `/career/` | HTTP 200, tidak terpengaruh |

- **Item menu "Training" live di navbar** — menu item ID `5755`, di menu
  `Primary` (ID `26`), posisi 6 (setelah *Our Product*, sebelum *Contact Us*).
  Mengarah ke `/training-schedule/`.

### Struktur navbar sekarang

| Item | Tujuan |
|---|---|
| Home | `/` |
| About Us | `/about-us/` |
| └ Safety Equipment | `/safety-equipment/` |
| Career | `/career/` |
| Our Product | `#` |
| └ CCU Offshore | `/ccu-offshore/` |
| └ Open Basket | `/open-basket/` |
| **Training** | **`/training-schedule/`** ← baru |
| Contact Us | `https://wa.me/6281314583135` |

Muncul di navbar desktop (`#menu-primary`) dan mobile (`#menu-primary-1`)
sekaligus, karena keduanya memakai menu `Primary` yang sama. Item ter-highlight
sebagai halaman aktif saat dibuka.

Menu lain: **"Menu 2"** (ID `19`) — 1 item, `SCOPE OF WORK`. Bukan navbar utama.

### Pengaturan terverifikasi

| | |
|---|---|
| Plugin di `plugins.php` | baris `active` |
| WhatsApp default | `081210461609` → `https://wa.me/6281210461609` |
| Google Form default | kosong (tombolnya tersembunyi sampai diisi) |

### Regresi

Semua halaman dicek anonim setelah perubahan — `/`, `/about-us/`,
`/safety-equipment/`, `/career/`, `/ccu-offshore/`, `/open-basket/`,
`/training-schedule/`: semuanya HTTP 200, item Training muncul di navbar,
dan tidak ada error/warning PHP yang bocor ke output.

## Langkah Berikutnya

- Input jadwal di **Training Schedule → Add New**. Kalender masih kosong
  sampai ada minimal satu jadwal.
- Isi **Google Form URL** di **Training Schedule → Settings** saat form sudah
  siap. Tombol Google Form otomatis tersembunyi sampai URL diisi; tombol
  WhatsApp sudah aktif dengan nomor default `081210461609`.
  Halaman Settings butuh hak Administrator (`manage_options`).
