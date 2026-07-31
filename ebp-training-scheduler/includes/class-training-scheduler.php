<?php
/**
 * Main Training Scheduler Class
 */

class EBP_Training_Scheduler {

	public static function init() {
		add_action( 'init', [ __CLASS__, 'register_post_type' ] );
		add_action( 'init', [ __CLASS__, 'register_taxonomies' ] );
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
		$args = [
			'label'               => 'Training Schedule',
			'description'         => 'Jadwal Pelatihan',
			'supports'            => [ 'title', 'editor', 'thumbnail', 'custom-fields' ],
			'hierarchical'        => false,
			'public'              => true,
			'show_ui'             => true,
			'show_in_menu'        => true,
			'show_in_nav_menus'   => true,
			'show_in_rest'        => true,
			'rest_base'           => 'training-schedule',
			'menu_position'       => 20,
			'menu_icon'           => 'dashicons-calendar-alt',
			'can_export'          => true,
			'has_archive'         => true,
			'exclude_from_search' => false,
			'publicly_queryable'  => true,
			'rewrite'             => [ 'slug' => 'training' ],
			'capability_type'     => 'post',
		];

		register_post_type( 'training-schedule', $args );
	}

	public static function register_taxonomies() {
		$args = [
			'label'            => 'Training Category',
			'description'      => 'Kategori Pelatihan',
			'public'           => true,
			'hierarchical'     => true,
			'show_in_rest'     => true,
			'show_admin_column'=> true,
		];

		register_taxonomy( 'training-category', [ 'training-schedule' ], $args );
	}

	public static function get_trainings( $args = [] ) {
		$defaults = [
			'post_type'      => 'training-schedule',
			'posts_per_page' => -1,
			'orderby'        => 'meta_value',
			'meta_key'       => '_training_start_date',
			'order'          => 'ASC',
		];

		$args = wp_parse_args( $args, $defaults );
		return get_posts( $args );
	}

	public static function get_training_meta( $training_id ) {
		// Nomor WhatsApp dan Google Form bisa diisi per-pelatihan. Kalau kosong,
		// pakai default global dari halaman Settings.
		$whatsapp = get_post_meta( $training_id, '_whatsapp_number', true );
		if ( ! $whatsapp ) {
			$whatsapp = get_option( 'ebp_default_whatsapp', '' );
		}

		$gform = get_post_meta( $training_id, '_google_form_url', true );
		if ( ! $gform ) {
			$gform = get_option( 'ebp_default_google_form', '' );
		}

		return [
			'start_date'      => get_post_meta( $training_id, '_training_start_date', true ),
			'end_date'        => get_post_meta( $training_id, '_training_end_date', true ),
			'price'           => get_post_meta( $training_id, '_training_price', true ),
			'capacity'        => get_post_meta( $training_id, '_training_capacity', true ),
			'registered'      => (int) get_post_meta( $training_id, '_training_registered', true ) ?: 0,
			'whatsapp_number' => $whatsapp,
			'google_form_url' => $gform,
			'status'          => get_post_meta( $training_id, '_training_status', true ) ?: 'upcoming',
		];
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

	public static function update_training_meta( $training_id, $meta ) {
		if ( isset( $meta['start_date'] ) ) {
			update_post_meta( $training_id, '_training_start_date', $meta['start_date'] );
		}
		if ( isset( $meta['end_date'] ) ) {
			update_post_meta( $training_id, '_training_end_date', $meta['end_date'] );
		}
		if ( isset( $meta['price'] ) ) {
			update_post_meta( $training_id, '_training_price', $meta['price'] );
		}
		if ( isset( $meta['capacity'] ) ) {
			update_post_meta( $training_id, '_training_capacity', $meta['capacity'] );
		}
		if ( isset( $meta['registered'] ) ) {
			update_post_meta( $training_id, '_training_registered', (int) $meta['registered'] );
		}
		if ( isset( $meta['whatsapp_number'] ) ) {
			update_post_meta( $training_id, '_whatsapp_number', $meta['whatsapp_number'] );
		}
		if ( isset( $meta['google_form_url'] ) ) {
			update_post_meta( $training_id, '_google_form_url', $meta['google_form_url'] );
		}
		if ( isset( $meta['status'] ) ) {
			update_post_meta( $training_id, '_training_status', $meta['status'] );
		}
	}

	public static function get_remaining_quota( $training_id ) {
		$capacity   = (int) get_post_meta( $training_id, '_training_capacity', true ) ?: 0;
		$registered = (int) get_post_meta( $training_id, '_training_registered', true ) ?: 0;
		return max( 0, $capacity - $registered );
	}

	public static function increment_registered( $training_id ) {
		$current = (int) get_post_meta( $training_id, '_training_registered', true ) ?: 0;
		$capacity = (int) get_post_meta( $training_id, '_training_capacity', true ) ?: 0;

		if ( $current < $capacity ) {
			update_post_meta( $training_id, '_training_registered', $current + 1 );
			return true;
		}

		return false;
	}
}
