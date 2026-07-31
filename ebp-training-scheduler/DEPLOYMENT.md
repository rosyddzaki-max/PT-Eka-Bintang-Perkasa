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

## Belum Selesai — Butuh Akun Administrator

**Item "Training Schedule" belum masuk ke menu navigasi atas.**

Akun yang dipakai untuk deployment (`editor editor 2`) berperan **Editor**,
tidak punya kapabilitas `edit_theme_options`. Terkonfirmasi lewat dua jalur:

- `GET /wp-admin/nav-menus.php` → **HTTP 403**
- `POST /wp-json/wp/v2/menu-items` → **HTTP 403**,
  `rest_cannot_create` — "Sorry, you are not allowed to create posts as this user."

Membaca menu diizinkan, menulis tidak. Ini batas hak akses WordPress yang sah,
bukan bug — jadi hanya Administrator yang bisa menambahkannya.

### Struktur menu saat ini

Menu **"Primary"** (ID `26`) adalah navbar atas:

| Urutan | Item | Tujuan |
|---|---|---|
| 1 | Home | `/` |
| 2 | About Us | `/about-us/` |
| — | └ Safety Equipment | `/safety-equipment/` |
| 4 | Career | `/career/` |
| 5 | Our Product | `#` |
| — | └ CCU Offshore | `/ccu-offshore/` |
| — | └ Open Basket | `/open-basket/` |

Menu lain: **"Menu 2"** (ID `19`) — 1 item, `SCOPE OF WORK`. Bukan navbar utama.

### Langkah yang perlu dijalankan Administrator

1. WP Admin → **Appearance → Menus**
2. Pilih menu **Primary** di dropdown "Select a menu to edit"
3. Panel kiri **Pages** → centang **Training Schedule** → **Add to Menu**
4. Geser posisinya (misal setelah *Career*) → **Save Menu**

Item akan muncul di navbar desktop dan mobile sekaligus, karena keduanya
memakai menu `Primary` yang sama.

## Langkah Berikutnya

- Input jadwal di **Training Schedule → Add New**. Kalender masih kosong
  sampai ada minimal satu jadwal.
- Isi **Google Form URL** di **Training Schedule → Settings** saat form sudah
  siap. Tombol Google Form otomatis tersembunyi sampai URL diisi; tombol
  WhatsApp sudah aktif dengan nomor default `081210461609`.
  Halaman Settings butuh hak Administrator (`manage_options`).
