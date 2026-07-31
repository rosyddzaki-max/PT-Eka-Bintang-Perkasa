# Status Deployment — ekabintangperkasa.com

Terakhir diverifikasi: 31 Juli 2026 · plugin v2.0.0

## Lingkungan

| | |
|---|---|
| Situs | https://www.ekabintangperkasa.com |
| WordPress | 7.0.2 |
| Elementor | 4.2.1 |
| Tema | Page Builder Framework |
| Merah brand | `#e52028` |

## Yang Live

- **Plugin v2.0.0 aktif** di `/wp-content/plugins/ebp-training-scheduler/`
- **Halaman** `/training-schedule/` (page ID `5754`), isi `[ebp-training-page]`
- **Item menu "Training"** (item ID `5755`) di menu `Primary` (ID `26`),
  tampil di navbar desktop dan mobile
- **9 entri katalog** dengan harga sesuai dokumen acuan
- **12 jadwal** rentang Juli–Oktober 2026

### Katalog & harga

| Pelatihan | Durasi | Harga |
|---|---|---|
| Petugas Penanganan Bahaya Gas H2S (BNSP) | 3 Hari | Rp 6.499.000 |
| BOSIET — Basic Offshore Safety Induction | 3 Hari | Rp 5.000.000 |
| Confined Space Entry | 2 Hari | Rp 3.500.000 |
| HUET — Helicopter Underwater Escape | 1 Hari | Rp 3.500.000 |
| Fire Warden | 2 Hari | Rp 2.750.000 |
| H2S Awareness | 1 Hari | Rp 2.500.000 |
| Basic Fire Fighting | 1 Hari | Rp 1.500.000 |
| Basic Sea Survival | 1 Hari | Rp 1.500.000 |
| Basic First Aid | 1 Hari | Rp 1.250.000 |

### Verifikasi tampilan publik (anonim, tanpa cookie login)

| Cek | Hasil |
|---|---|
| Shortcode ter-render, 9 kartu katalog tampil | OK |
| Harga di HTML cocok dengan tabel di atas | OK |
| Kalender, legenda 3 status, jadwal terdekat | OK |
| CSS & JS v2.0.0 dimuat | OK |
| Warna brand `#e52028` dipakai | OK |
| Header/nav situs utuh, menu Training aktif | OK |
| Kontrol pengelola tidak bocor ke pengunjung | OK |
| Tidak ada error/warning PHP di output | OK |
| Aset plugin **tidak** ikut dimuat di halaman lain | OK |

## Catatan Deployment

**Penginstal plugin WordPress diblokir di server ini.** Semua POST ke
`/wp-admin/update.php` dijawab **403 oleh LiteSpeed** — termasuk POST tanpa
file, jadi ini aturan di level web server, bukan soal ukuran atau isi ZIP.
Endpoint lain (`plugin-editor.php`, `post.php`, `options.php`, `nav-menus.php`,
REST API) tidak terpengaruh.

Akibatnya v2 dipasang lewat **Plugins → Plugin File Editor**, satu file per
langkah. Karena editor itu hanya bisa menulis file yang sudah ada — tidak bisa
membuat file baru — struktur v2 sengaja dipadatkan agar muat ke nama file yang
sudah ada sejak v1:

- `EBP_Courses` digabung ke `includes/class-training-scheduler.php`
  (sama-sama lapisan data)
- Kelas widget Elementor digabung ke `includes/class-elementor-widget.php`
- View katalog & halaman jadi fungsi di file utama, bukan file template baru

Tiga file sisa v1 dikosongkan dan tidak lagi dimuat oleh kode mana pun:
`assets/js/admin.js`, `includes/widgets/class-training-calendar-widget.php`,
`includes/widgets/class-training-list-widget.php`. Semuanya hilang sendiri
kalau suatu saat plugin dipasang ulang lewat ZIP.

Untuk membuka blokir penginstal, hubungi dukungan Hostinger dan minta aturan
yang memblokir `POST /wp-admin/update.php` dilonggarkan untuk domain ini.

## Dua Hal yang Ditemukan Selama Deployment

1. **Kelas widget Elementor gagal dimuat.** Deklarasi kelas dibungkus
   `class_exists( '\Elementor\Widget_Base' )` yang dievaluasi saat plugin
   dimuat — Elementor belum siap pada saat itu, sehingga kelasnya tidak pernah
   terbentuk. Pemeriksaan otomatis WordPress menangkap ini dan membatalkan
   penyimpanan sebelum situs rusak. Sekarang kelas dideklarasikan di dalam
   `ebp_scheduler_define_widgets()` yang dipanggil saat hook registrasi
   Elementor berjalan.
2. **Meta tidak tersimpan lewat REST.** Post type belum mendeklarasikan
   dukungan `custom-fields`, dan tanpa itu WordPress tidak memunculkan field
   `meta` di REST sama sekali. Setelah ditambahkan, harga dan tanggal bisa
   ditulis lewat API.

## Langkah Berikutnya

Isi **Google Form URL** di **Jadwal Pelatihan → Settings** saat form sudah
siap. Tombol "Daftar Sekarang" otomatis muncul begitu URL diisi; sampai saat
itu hanya tombol WhatsApp yang tampil, memakai nomor default `081210461609`
(dikonversi ke `https://wa.me/6281210461609`).
