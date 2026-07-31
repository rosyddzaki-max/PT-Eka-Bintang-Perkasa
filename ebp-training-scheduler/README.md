# EBP Training Scheduler Plugin

Plugin WordPress custom untuk scheduling dan management pelatihan di PT Eka Bintang Perkasa.

## Fitur

- 📅 **Kalender interaktif** untuk melihat jadwal pelatihan
- 👥 **Management kuota** peserta dengan tracking otomatis
- 💰 **Harga per pelatihan** dengan format Rupiah
- 📱 **Integrasi WhatsApp** untuk registrasi
- 📋 **Integrasi Google Form** untuk pendaftaran peserta
- 🔐 **Admin panel** untuk manage jadwal pelatihan
- 🎨 **Elementor integration** dengan custom widgets
- 📱 **Responsive design** untuk mobile dan desktop

## Instalasi

1. Upload folder `ebp-training-scheduler` ke `/wp-content/plugins/`
2. Aktifkan plugin di WordPress Admin
3. Setup training di **Training Schedule** menu di sidebar
4. Gunakan Elementor atau shortcode untuk menampilkan di halaman

## Setup Awal (sekali saja)

Buka **Training Schedule → Settings** dan isi:

- **Nomor WhatsApp Default** — boleh format lokal (`081210461609`), otomatis
  dikonversi ke format internasional yang dipakai `wa.me`
- **Google Form URL Default** — boleh dikosongkan dulu; tombol Google Form
  otomatis disembunyikan sampai URL-nya diisi, tombol WhatsApp tetap tampil

Nilai ini dipakai untuk semua pelatihan, jadi tidak perlu diisi ulang tiap
menambah jadwal.

## Setup Pelatihan

1. Pergi ke **Training Schedule** di sidebar
2. Klik **Add New**
3. Isi detail:
   - **Judul**: Nama pelatihan
   - **Konten**: Deskripsi pelatihan
   - **Harga**: Tarif pelatihan (angka saja, mis. `5000000`)
   - **Tanggal Mulai & Selesai**: Periode pelatihan
   - **Kapasitas**: Jumlah kuota peserta
   - **Nomor WhatsApp** *(opsional)*: kosongkan untuk pakai default global
   - **Google Form URL** *(opsional)*: kosongkan untuk pakai default global

### Elementor Widgets
Setelah mengaktifkan plugin, Elementor akan menambahkan:

1. **EBP Training Calendar** - Menampilkan kalender dengan jadwal
2. **EBP Training List** - Menampilkan list pelatihan dalam grid

### Shortcode
```
[ebp-training-calendar]
[ebp-training-list per_page="6"]
```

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

- Tombol "Kelola Jadwal Pelatihan" di frontend hanya tampil untuk user yang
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
├── ebp-training-scheduler.php      # Main plugin file
├── includes/
│   ├── class-training-scheduler.php # Core functionality
│   ├── class-admin-panel.php        # Admin interface
│   ├── class-rest-api.php           # REST API endpoints
│   ├── class-elementor-widget.php   # Elementor integration
│   └── widgets/
│       ├── class-training-calendar-widget.php
│       └── class-training-list-widget.php
├── assets/
│   ├── css/
│   │   ├── training-scheduler.css
│   │   └── admin.css
│   └── js/
│       ├── training-scheduler.js
│       └── admin.js
├── templates/
└── README.md
```

## Customization

### Ubah Warna (CSS Variables)
Edit `assets/css/training-scheduler.css`:

```css
:root {
  --red: #CC1C1C;        /* Warna utama */
  --red-dark: #9B1212;   /* Warna hover */
  --gray-bg: #f5f5f5;    /* Warna background */
}
```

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
