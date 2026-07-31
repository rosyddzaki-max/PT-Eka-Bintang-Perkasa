<?php
/**
 * Lapisan data plugin: katalog pelatihan dan jadwal penyelenggaraannya.
 *
 * EBP_Courses  = satu jenis pelatihan (nama, harga, durasi, level).
 * EBP_Training_Scheduler = satu penyelenggaraan pada tanggal tertentu,
 * yang mengambil nama dan harga dari katalog.
 *
 * Keduanya berada dalam satu file karena sama-sama lapisan data dan selalu
 * dipakai bersamaan.
 */
class EBP_Courses {

	const POST_TYPE = 'ebp-course';

	/** Kategori tetap; nilai = label yang tampil di tombol filter. */
	public static function categories() {
		return [
			'h2s'      => 'H2S',
			'survival' => 'Sea Survival',
			'fire'     => 'Fire Fighting',
			'medical'  => 'First Aid & Safety',
			'offshore' => 'Offshore',
		];
	}

	public static function levels() {
		return [
			'Basic'        => 'Basic',
			'Intermediate' => 'Intermediate',
			'Sertifikasi'  => 'Sertifikasi',
		];
	}

	public static function init() {
		add_action( 'init', [ __CLASS__, 'register_post_type' ] );
		add_action( 'init', [ __CLASS__, 'register_meta_fields' ] );
	}

	/**
	 * Daftarkan meta agar bisa dibaca/ditulis lewat REST.
	 * Meta berawalan garis bawah bersifat protected, jadi WordPress mewajibkan
	 * auth_callback — penulisan hanya untuk yang punya hak edit.
	 */
	public static function register_meta_fields() {
		$auth = function () {
			return current_user_can( 'edit_posts' );
		};

		$fields = [
			'_course_price'    => 'integer',
			'_course_duration' => 'string',
			'_course_level'    => 'string',
			'_course_category' => 'string',
			'_course_badge'    => 'string',
		];

		foreach ( $fields as $key => $type ) {
			register_post_meta( self::POST_TYPE, $key, [
				'type'          => $type,
				'single'        => true,
				'show_in_rest'  => true,
				'auth_callback' => $auth,
				'sanitize_callback' => 'integer' === $type
					? 'absint'
					: 'sanitize_text_field',
			] );
		}
	}

	public static function register_post_type() {
		register_post_type( self::POST_TYPE, [
			'label'         => 'Pelatihan',
			'labels'        => [
				'name'          => 'Pelatihan',
				'singular_name' => 'Pelatihan',
				'add_new'       => 'Tambah Pelatihan',
				'add_new_item'  => 'Tambah Pelatihan Baru',
				'edit_item'     => 'Ubah Pelatihan',
				'all_items'     => 'Katalog Pelatihan',
				'search_items'  => 'Cari Pelatihan',
			],
			'description'   => 'Katalog jenis pelatihan beserta harga',
			'supports'      => [ 'title', 'editor', 'thumbnail', 'custom-fields' ],
			'public'        => true,
			'show_ui'       => true,
			'show_in_menu'  => 'edit.php?post_type=training-schedule',
			'show_in_rest'  => true,
			'menu_icon'     => 'dashicons-welcome-learn-more',
			'has_archive'   => false,
			'rewrite'       => [ 'slug' => 'pelatihan' ],
			'capability_type' => 'post',
		] );
	}

	public static function get_courses( $args = [] ) {
		return get_posts( wp_parse_args( $args, [
			'post_type'      => self::POST_TYPE,
			'posts_per_page' => -1,
			'orderby'        => 'menu_order title',
			'order'          => 'ASC',
			'post_status'    => 'publish',
		] ) );
	}

	public static function get_meta( $course_id ) {
		$cats = self::categories();
		$cat  = get_post_meta( $course_id, '_course_category', true );

		return [
			'price'     => get_post_meta( $course_id, '_course_price', true ),
			'duration'  => get_post_meta( $course_id, '_course_duration', true ),
			'level'     => get_post_meta( $course_id, '_course_level', true ),
			'category'  => $cat,
			'cat_label' => isset( $cats[ $cat ] ) ? $cats[ $cat ] : '',
			'badge'     => get_post_meta( $course_id, '_course_badge', true ),
		];
	}

	public static function update_meta( $course_id, $meta ) {
		$map = [
			'price'    => '_course_price',
			'duration' => '_course_duration',
			'level'    => '_course_level',
			'category' => '_course_category',
			'badge'    => '_course_badge',
		];

		foreach ( $map as $key => $meta_key ) {
			if ( ! isset( $meta[ $key ] ) ) {
				continue;
			}
			$value = $meta[ $key ];
			if ( 'price' === $key ) {
				$value = (int) preg_replace( '/[^0-9]/', '', (string) $value );
			} else {
				$value = sanitize_text_field( $value );
			}
			update_post_meta( $course_id, $meta_key, $value );
		}
	}

	/** Daftar ringkas untuk dropdown di layar jadwal. */
	public static function options() {
		$out = [];
		foreach ( self::get_courses() as $c ) {
			$m = self::get_meta( $c->ID );
			$out[ $c->ID ] = sprintf(
				'%s — %s',
				$c->post_title,
				$m['price'] ? 'Rp ' . number_format( (int) $m['price'], 0, ',', '.' ) : 'harga belum diisi'
			);
		}
		return $out;
	}

	public static function format_price( $price ) {
		$price = (int) $price;
		return $price ? 'Rp ' . number_format( $price, 0, ',', '.' ) : '';
	}
}

class EBP_Training_Scheduler {

	const POST_TYPE = 'training-schedule';

	public static function init() {
		add_action( 'init', [ __CLASS__, 'register_post_type' ] );
		add_action( 'init', [ __CLASS__, 'register_taxonomies' ] );
		add_action( 'init', [ __CLASS__, 'register_meta_fields' ] );
	}

	/** Lihat catatan yang sama di EBP_Courses::register_meta_fields(). */
	public static function register_meta_fields() {
		$auth = function () {
			return current_user_can( 'edit_posts' );
		};

		$fields = [
			'_training_course_id'  => 'integer',
			'_training_capacity'   => 'integer',
			'_training_registered' => 'integer',
			'_training_start_date' => 'string',
			'_training_end_date'   => 'string',
			'_training_price'      => 'string',
			'_training_status'     => 'string',
		];

		foreach ( $fields as $key => $type ) {
			register_post_meta( self::POST_TYPE, $key, [
				'type'          => $type,
				'single'        => true,
				'show_in_rest'  => true,
				'auth_callback' => $auth,
				'sanitize_callback' => 'integer' === $type
					? 'absint'
					: 'sanitize_text_field',
			] );
		}
	}

	public static function activate() {
		self::register_post_type();
		self::register_taxonomies();

		// Nilai awal supaya tombol WhatsApp langsung berfungsi setelah aktivasi.
		// Bisa diubah kapan saja di Training Schedule > Settings.
		add_option( 'ebp_default_whatsapp', '081210461609' );
		add_option( 'ebp_default_google_form', '' );
	}

	public static function register_post_type() {
		register_post_type( self::POST_TYPE, [
			'label'               => 'Jadwal Pelatihan',
			'labels'              => [
				'name'          => 'Jadwal Pelatihan',
				'singular_name' => 'Jadwal',
				'add_new'       => 'Tambah Jadwal',
				'add_new_item'  => 'Tambah Jadwal Baru',
				'edit_item'     => 'Ubah Jadwal',
				'all_items'     => 'Semua Jadwal',
				'search_items'  => 'Cari Jadwal',
			],
			'description'         => 'Jadwal penyelenggaraan pelatihan',
			'supports'            => [ 'title', 'editor', 'custom-fields' ],
			'hierarchical'        => false,
			'public'              => true,
			'show_ui'             => true,
			'show_in_menu'        => true,
			'show_in_nav_menus'   => false,
			'show_in_rest'        => true,
			'rest_base'           => 'training-schedule',
			'menu_position'       => 20,
			'menu_icon'           => 'dashicons-calendar-alt',
			'can_export'          => true,
			'has_archive'         => false,
			'exclude_from_search' => false,
			'publicly_queryable'  => true,
			'rewrite'             => [ 'slug' => 'jadwal-pelatihan' ],
			'capability_type'     => 'post',
		] );
	}

	public static function register_taxonomies() {
		register_taxonomy( 'training-category', [ self::POST_TYPE ], [
			'label'             => 'Training Category',
			'description'       => 'Kategori Pelatihan',
			'public'            => true,
			'hierarchical'      => true,
			'show_in_rest'      => true,
			'show_admin_column' => true,
		] );
	}

	public static function get_trainings( $args = [] ) {
		return get_posts( wp_parse_args( $args, [
			'post_type'      => self::POST_TYPE,
			'posts_per_page' => -1,
			'orderby'        => 'meta_value',
			'meta_key'       => '_training_start_date',
			'order'          => 'ASC',
			'post_status'    => 'publish',
		] ) );
	}

	public static function get_training_meta( $training_id ) {
		// Nomor WhatsApp dan Google Form bisa diisi per-jadwal. Kalau kosong,
		// pakai default global dari halaman Settings.
		$whatsapp = get_post_meta( $training_id, '_whatsapp_number', true );
		if ( ! $whatsapp ) {
			$whatsapp = get_option( 'ebp_default_whatsapp', '' );
		}

		$gform = get_post_meta( $training_id, '_google_form_url', true );
		if ( ! $gform ) {
			$gform = get_option( 'ebp_default_google_form', '' );
		}

		$course_id = (int) get_post_meta( $training_id, '_training_course_id', true );
		$course    = $course_id ? get_post( $course_id ) : null;
		if ( $course && EBP_Courses::POST_TYPE !== $course->post_type ) {
			$course = null;
		}

		$course_meta = $course ? EBP_Courses::get_meta( $course->ID ) : [];

		// Harga per-jadwal menimpa harga katalog bila diisi.
		$own_price = get_post_meta( $training_id, '_training_price', true );
		$price     = ( '' !== $own_price && null !== $own_price )
			? $own_price
			: ( isset( $course_meta['price'] ) ? $course_meta['price'] : '' );

		return [
			'course_id'       => $course ? $course->ID : 0,
			'course_title'    => $course ? $course->post_title : '',
			'duration'        => isset( $course_meta['duration'] ) ? $course_meta['duration'] : '',
			'level'           => isset( $course_meta['level'] ) ? $course_meta['level'] : '',
			'category'        => isset( $course_meta['category'] ) ? $course_meta['category'] : '',
			'cat_label'       => isset( $course_meta['cat_label'] ) ? $course_meta['cat_label'] : '',
			'start_date'      => get_post_meta( $training_id, '_training_start_date', true ),
			'end_date'        => get_post_meta( $training_id, '_training_end_date', true ),
			'price'           => $price,
			'capacity'        => (int) get_post_meta( $training_id, '_training_capacity', true ),
			'registered'      => (int) get_post_meta( $training_id, '_training_registered', true ),
			'whatsapp_number' => $whatsapp,
			'google_form_url' => $gform,
			'status'          => get_post_meta( $training_id, '_training_status', true ) ?: 'upcoming',
		];
	}

	/** Nama yang ditampilkan: judul katalog kalau ada, kalau tidak judul post-nya. */
	public static function get_display_title( $training ) {
		$course_id = (int) get_post_meta( $training->ID, '_training_course_id', true );
		if ( $course_id ) {
			$course = get_post( $course_id );
			if ( $course && EBP_Courses::POST_TYPE === $course->post_type ) {
				return $course->post_title;
			}
		}
		return $training->post_title;
	}

	public static function update_training_meta( $training_id, $meta ) {
		$map = [
			'course_id'       => '_training_course_id',
			'start_date'      => '_training_start_date',
			'end_date'        => '_training_end_date',
			'price'           => '_training_price',
			'capacity'        => '_training_capacity',
			'registered'      => '_training_registered',
			'whatsapp_number' => '_whatsapp_number',
			'google_form_url' => '_google_form_url',
			'status'          => '_training_status',
		];

		foreach ( $map as $key => $meta_key ) {
			if ( ! array_key_exists( $key, $meta ) ) {
				continue;
			}
			$value = $meta[ $key ];

			switch ( $key ) {
				case 'course_id':
				case 'capacity':
				case 'registered':
					$value = (int) $value;
					break;
				case 'price':
					$value = '' === trim( (string) $value )
						? ''
						: (int) preg_replace( '/[^0-9]/', '', (string) $value );
					break;
				case 'google_form_url':
					$value = esc_url_raw( $value );
					break;
				default:
					$value = sanitize_text_field( $value );
			}

			update_post_meta( $training_id, $meta_key, $value );
		}
	}

	public static function get_remaining_quota( $training_id ) {
		$capacity   = (int) get_post_meta( $training_id, '_training_capacity', true );
		$registered = (int) get_post_meta( $training_id, '_training_registered', true );
		return max( 0, $capacity - $registered );
	}

	/**
	 * Status tampilan: done (sudah lewat), full (kuota habis), upcoming.
	 */
	public static function compute_status( $training_id ) {
		$meta  = self::get_training_meta( $training_id );
		$end   = $meta['end_date'] ?: $meta['start_date'];
		$today = current_time( 'Y-m-d' );

		if ( $end && $end < $today ) {
			return 'done';
		}
		if ( $meta['capacity'] > 0 && $meta['registered'] >= $meta['capacity'] ) {
			return 'full';
		}
		return 'upcoming';
	}

	/**
	 * Ubah nomor lokal (0812...) menjadi format internasional yang dipakai wa.me (62812...).
	 */
	public static function format_whatsapp_number( $number ) {
		$digits = preg_replace( '/[^0-9]/', '', (string) $number );

		if ( '' === $digits ) {
			return '';
		}

		if ( strpos( $digits, '0' ) === 0 ) {
			$digits = '62' . substr( $digits, 1 );
		}

		return $digits;
	}

	/**
	 * Link wa.me lengkap, dengan pesan awal berisi nama pelatihan.
	 */
	public static function get_whatsapp_link( $number, $training_title = '' ) {
		$formatted = self::format_whatsapp_number( $number );

		if ( '' === $formatted ) {
			return '';
		}

		$url = 'https://wa.me/' . $formatted;

		if ( $training_title ) {
			$message = sprintf(
				'Halo, saya ingin mendaftar pelatihan "%s". Mohon informasi selanjutnya.',
				$training_title
			);
			$url = add_query_arg( 'text', rawurlencode( $message ), $url );
		}

		return $url;
	}
}
