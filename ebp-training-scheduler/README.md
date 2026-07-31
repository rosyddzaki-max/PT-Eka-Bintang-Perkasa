# EBP Training Scheduler Plugin

Plugin WordPress custom untuk scheduling dan management pelatihan di PT Eka Bintang Perkasa.

## Fitur

- **Katalog pelatihan** — nama, harga, durasi, level, dan deskripsi, terpisah
  dari jadwal sehingga harga cukup diisi sekali
- **Kalender jadwal** dengan status otomatis: Selesai / Terjadwal / Kuota Penuh
- **Sisa kursi** dihitung otomatis dari kapasitas dikurangi pendaftar
- **Pendaftaran** lewat Google Form dan WhatsApp, dengan pesan awal berisi
  nama pelatihan
- **Filter kategori** pada katalog
- **Widget Elementor** dan shortcode, memakai template yang sama
- **Mengikuti tema situs** — mewarisi font tema, warna brand lewat CSS variable
- **Responsif** untuk mobile dan desktop

## Instalasi

1. Upload folder `ebp-training-scheduler` ke `/wp-content/plugins/`
2. Aktifkan plugin di WordPress Admin
3. Setup training di **Training Schedule** menu di sidebar
4. Gunakan Elementor atau shortcode untuk menampilkan di halaman

## Cara Mengubah Nama, Harga, dan Jadwal

Plugin memisahkan **katalog** dari **jadwal**, jadi harga cukup diubah sekali
meski pelatihannya berjalan berkali-kali.

| Yang ingin diubah | Buka menu |
|---|---|
| Nama pelatihan, harga, durasi, level, deskripsi | **Jadwal Pelatihan → Katalog Pelatihan** |
| Tanggal, kapasitas, jumlah pendaftar | **Jadwal Pelatihan → Semua Jadwal** |
| Nomor WhatsApp & Google Form | **Jadwal Pelatihan → Settings** |

### Mengubah harga atau nama pelatihan

1. **Jadwal Pelatihan → Katalog Pelatihan**
2. Klik pelatihan yang ingin diubah
3. Ubah judulnya (itu nama yang tampil), atau isi **Harga** di kotak
   *Detail Pelatihan*. Tulis angka saja: `2500000` → tampil `Rp 2.500.000`
4. **Update**

Semua jadwal yang memakai pelatihan itu langsung ikut berubah.

### Menambah jadwal baru

1. **Jadwal Pelatihan → Tambah Jadwal**
2. Pilih **Pelatihan** dari dropdown — nama dan harga mengikuti katalog
3. Isi **Tanggal Mulai** (dan **Tanggal Selesai** bila lebih dari sehari)
4. Isi **Kapasitas**, lalu **Sudah Mendaftar** saat ada peserta masuk
5. **Publish**

Judul entri hanya untuk memudahkan Anda di daftar admin; yang tampil di
halaman publik adalah nama dari katalog.

### Menambah jenis pelatihan baru

1. **Jadwal Pelatihan → Tambah Pelatihan**
2. Judul = nama pelatihan, editor = deskripsi
3. Isi harga, durasi, level, kategori
4. **Publish**, lalu buat jadwalnya lewat langkah di atas

### Status otomatis

Tidak perlu diatur manual — dihitung dari tanggal dan kuota:

| Warna | Status | Kapan |
|---|---|---|
| Hijau | Selesai | Tanggal selesai sudah lewat |
| Kuning | Terjadwal | Masih akan datang dan kursi tersedia |
| Merah | Kuota Penuh | Jumlah pendaftar mencapai kapasitas |

### Harga khusus untuk satu jadwal

Isi **Harga Khusus** di layar jadwal untuk menimpa harga katalog, misalnya
promo. Kosongkan untuk mengikuti katalog.

## Setup Awal

Buka **Training Schedule → Settings** dan isi:

- **Nomor WhatsApp Default** — boleh format lokal (`081210461609`), otomatis
  dikonversi ke format internasional yang dipakai `wa.me`
- **Google Form URL Default** — boleh dikosongkan dulu; tombol Google Form
  otomatis disembunyikan sampai URL-nya diisi, tombol WhatsApp tetap tampil

Nilai ini dipakai untuk semua pelatihan, jadi tidak perlu diisi ulang tiap
menambah jadwal.

## REST API

Plugin menyediakan REST API untuk integrasi custom:

### GET /wp-json/ebp-scheduler/v1/trainings
Mendapatkan semua pelatihan (publik, read-only)

```json
[
  {
    "id": 123,
    "title": "Basic Fireman Training",
    "price": "5000000",
    "capacity": 12,
    "registered": 3,
    "remaining": 9,
    "start_date": "2026-08-10",
    "end_date": "2026-08-11",
    "status": "upcoming",
    "gform": "https://forms.gle/...",
    "whatsapp_link": "https://wa.me/6281210461609?text=Halo%2C%20saya%20ingin%20mendaftar..."
  }
]
```

### GET /wp-json/ebp-scheduler/v1/trainings/{id}
Mendapatkan detail satu pelatihan (publik, read-only)

### POST /wp-json/ebp-scheduler/v1/trainings/{id}/registered
Update jumlah pendaftar. **Butuh login WordPress dengan hak edit** — endpoint ini
tidak bisa dipanggil anonim, supaya angka kuota tidak bisa dinaikkan orang luar.

```json
{ "registered": 4 }
```

Response:
```json
{ "success": true, "registered": 4, "remaining": 8 }
```

Pendaftaran peserta sendiri tidak lewat API ini — peserta mendaftar via Google Form
atau WhatsApp, lalu admin memperbarui angka pendaftar di WP Admin.

## Hak Akses Admin

Plugin ini **tidak punya sistem login sendiri**. Hak akses sepenuhnya mengikuti
login WordPress:

- Tombol pengelolaan di frontend hanya tampil untuk user yang
  sudah login dan punya hak `edit_posts`
- Semua penambahan/perubahan jadwal dilakukan di WP Admin, di mana WordPress
  sendiri yang memeriksa hak akses dan nonce
- Tidak ada password yang disimpan di file plugin

### Fitur Admin
- Input/edit jadwal pelatihan lewat WP Admin
- Set harga, kapasitas, dan jumlah pendaftar per pelatihan
- Default WhatsApp & Google Form global di **Training Schedule → Settings**

## Struktur File

```
ebp-training-scheduler/
├── ebp-training-scheduler.php       # Bootstrap, shortcode, view katalog & halaman
├── includes/
│   ├── class-training-scheduler.php # EBP_Courses + EBP_Training_Scheduler (data)
│   ├── class-admin-panel.php        # Meta box, kolom daftar, halaman Settings
│   ├── class-rest-api.php           # Endpoint REST
│   └── class-elementor-widget.php   # Registrasi + kelas widget Elementor
├── assets/
│   ├── css/training-scheduler.css   # Tampilan publik
│   ├── css/admin.css                # Tampilan layar admin
│   └── js/training-scheduler.js     # Filter katalog + kalender
├── templates/
│   ├── training-calendar.php
│   └── training-list.php
├── DEPLOYMENT.md
└── README.md
```

## Customization

### Ubah Warna (CSS Variables)
Edit `assets/css/training-scheduler.css`:

```css
.ebp-page, .ebp-catalog, .ebp-calendar-wrap {
  --ebp-red: #e52028;       /* merah brand situs */
  --ebp-red-dark: #c0161d;  /* warna hover */
  --ebp-alt: #f7f7f8;       /* latar bagian kalender */
}
```

Font tidak diatur di CSS plugin — sengaja diwarisi dari tema agar menyatu.

### Tambah Fields Baru
1. Tambahkan field di `class-admin-panel.php`
2. Tambahkan meta key di `class-training-scheduler.php`
3. Update REST API di `class-rest-api.php`

## Troubleshooting

### Calendar tidak muncul
- Pastikan Elementor atau shortcode digunakan
- Clear browser cache
- Cek console untuk error JavaScript

### Google Form link tidak bekerja
- Verifikasi URL format: `https://forms.gle/...`
- Test link di browser baru

### WhatsApp tidak bisa dihubungi
- Nomor lokal (`081210461609`) sudah otomatis dikonversi ke `6281210461609`,
  jadi tidak perlu diubah manual
- Pastikan nomor tersebut memang terdaftar di WhatsApp
- Cek nilai di **Training Schedule → Settings**; link yang dipakai ditampilkan
  di bawah kolom input

## Support

Untuk bantuan atau issue, silakan hubungi:
- Email: rosyddzaki@gmail.com
- Website: https://ekabintangperkasa.com/

## Version

**v1.0.0** - Initial Release

## License

GPL v2 or later
