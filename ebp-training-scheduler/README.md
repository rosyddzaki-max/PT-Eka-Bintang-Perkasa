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

## Setup Pelatihan

### Admin Panel
1. Pergi ke **Training Schedule** di sidebar
2. Klik **Add New**
3. Isi detail:
   - **Judul**: Nama pelatihan
   - **Konten**: Deskripsi pelatihan
   - **Harga**: Tarif pelatihan (Rp)
   - **Tanggal Mulai & Selesai**: Periode pelatihan
   - **Kapasitas**: Jumlah kuota peserta
   - **Nomor WhatsApp**: Untuk notifikasi registrasi
   - **Google Form URL**: Link form pendaftaran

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
Mendapatkan semua pelatihan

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
    "whatsapp": "62812345678",
    "gform": "https://forms.gle/..."
  }
]
```

### GET /wp-json/ebp-scheduler/v1/trainings/{id}
Mendapatkan detail satu pelatihan

### POST /wp-json/ebp-scheduler/v1/trainings/register
Registrasi ke pelatihan

```json
{
  "training_id": 123
}
```

Response:
```json
{
  "success": true,
  "message": "Berhasil terdaftar",
  "registered": 4,
  "remaining": 8,
  "whatsapp": "62812345678",
  "gform": "https://forms.gle/..."
}
```

## Admin Features

### Login Admin
- Username: `admin`
- Password: `admin123`
- (Ganti di production)

### Fitur Admin
- Input/edit jadwal pelatihan
- Monitor kuota peserta
- Tracking pendaftaran real-time
- Export data pelatihan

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

### Ubah Kapasitas Default
Edit `includes/class-training-scheduler.php`:

```php
'capacity' => 30 // ubah nilai default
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
- Pastikan format nomor: `62812345678` (tanpa +/-/spasi)
- Gunakan nomor yang sudah ada di WhatsApp

## Support

Untuk bantuan atau issue, silakan hubungi:
- Email: rosyddzaki@gmail.com
- Website: https://ekabintangperkasa.com/

## Version

**v1.0.0** - Initial Release

## License

GPL v2 or later
