<?php
/**
 * Admin Panel Class untuk manage training
 */

class EBP_Admin_Panel {

	public static function init() {
		add_action( 'add_meta_boxes', [ __CLASS__, 'add_meta_boxes' ] );
		add_action( 'save_post', [ __CLASS__, 'save_training_meta' ] );
		add_action( 'admin_menu', [ __CLASS__, 'add_admin_menu' ] );
		add_action( 'admin_init', [ __CLASS__, 'register_settings' ] );
	}

	public static function add_admin_menu() {
		add_submenu_page(
			'edit.php?post_type=training-schedule',
			'Training Scheduler Settings',
			'Settings',
			'manage_options',
			'ebp-training-settings',
			[ __CLASS__, 'render_settings_page' ]
		);
	}

	public static function register_settings() {
		register_setting( 'ebp_training_settings', 'ebp_default_whatsapp', [
			'type'              => 'string',
			'sanitize_callback' => 'sanitize_text_field',
			'default'           => '',
		] );

		register_setting( 'ebp_training_settings', 'ebp_default_google_form', [
			'type'              => 'string',
			'sanitize_callback' => 'esc_url_raw',
			'default'           => '',
		] );

		add_settings_section(
			'ebp_registration_defaults',
			'Default Registrasi',
			function() {
				echo '<p>Nilai di sini dipakai untuk semua pelatihan yang tidak mengisi nomor WhatsApp / Google Form sendiri. Jadi Anda cukup mengisi sekali di sini.</p>';
			},
			'ebp-training-settings'
		);

		add_settings_field(
			'ebp_default_whatsapp',
			'Nomor WhatsApp Default',
			function() {
				$value     = get_option( 'ebp_default_whatsapp', '' );
				$formatted = EBP_Training_Scheduler::format_whatsapp_number( $value );
				?>
				<input type="text" name="ebp_default_whatsapp" class="regular-text"
					value="<?php echo esc_attr( $value ); ?>" placeholder="081210461609" />
				<p class="description">
					Boleh format lokal (<code>081210461609</code>) — otomatis dikonversi ke format internasional.
					<?php if ( $formatted ) : ?>
						<br>Link yang dipakai: <code>https://wa.me/<?php echo esc_html( $formatted ); ?></code>
					<?php endif; ?>
				</p>
				<?php
			},
			'ebp-training-settings',
			'ebp_registration_defaults'
		);

		add_settings_field(
			'ebp_default_google_form',
			'Google Form URL Default',
			function() {
				$value = get_option( 'ebp_default_google_form', '' );
				?>
				<input type="url" name="ebp_default_google_form" class="regular-text"
					value="<?php echo esc_attr( $value ); ?>" placeholder="https://forms.gle/..." />
				<p class="description">
					Kosongkan dulu kalau Google Form belum siap — tombol Google Form otomatis disembunyikan
					sampai URL-nya diisi. Tombol WhatsApp tetap tampil.
				</p>
				<?php
			},
			'ebp-training-settings',
			'ebp_registration_defaults'
		);
	}

	public static function add_meta_boxes() {
		add_meta_box(
			'training_details',
			'Training Details',
			[ __CLASS__, 'render_training_details' ],
			'training-schedule',
			'normal',
			'high'
		);

		add_meta_box(
			'training_schedule',
			'Schedule & Capacity',
			[ __CLASS__, 'render_training_schedule' ],
			'training-schedule',
			'normal',
			'high'
		);

		add_meta_box(
			'training_registration',
			'Registration Settings',
			[ __CLASS__, 'render_registration_settings' ],
			'training-schedule',
			'normal',
			'high'
		);
	}

	public static function render_training_details( $post ) {
		wp_nonce_field( 'training_details_nonce', 'training_nonce' );

		$price = get_post_meta( $post->ID, '_training_price', true );
		$category = wp_get_post_terms( $post->ID, 'training-category', [ 'fields' => 'ids' ] );

		?>
		<table class="form-table">
			<tr>
				<th><label for="training_price">Harga Pelatihan</label></th>
				<td>
					<input type="number" id="training_price" name="training_price"
						value="<?php echo esc_attr( $price ); ?>"
						placeholder="Masukkan harga" class="regular-text" />
					<p class="description">Format: angka saja (Rp)</p>
				</td>
			</tr>
		</table>
		<?php
	}

	public static function render_training_schedule( $post ) {
		$start_date = get_post_meta( $post->ID, '_training_start_date', true );
		$end_date   = get_post_meta( $post->ID, '_training_end_date', true );
		$capacity   = get_post_meta( $post->ID, '_training_capacity', true );
		$registered = (int) get_post_meta( $post->ID, '_training_registered', true ) ?: 0;

		?>
		<table class="form-table">
			<tr>
				<th><label for="start_date">Tanggal Mulai</label></th>
				<td>
					<input type="date" id="start_date" name="start_date"
						value="<?php echo esc_attr( $start_date ); ?>"
						class="regular-text" required />
				</td>
			</tr>
			<tr>
				<th><label for="end_date">Tanggal Selesai</label></th>
				<td>
					<input type="date" id="end_date" name="end_date"
						value="<?php echo esc_attr( $end_date ); ?>"
						class="regular-text" required />
				</td>
			</tr>
			<tr>
				<th><label for="capacity">Kapasitas (Kuota Peserta)</label></th>
				<td>
					<input type="number" id="capacity" name="capacity"
						value="<?php echo esc_attr( $capacity ); ?>"
						min="1" placeholder="Masukkan kapasitas"
						class="regular-text" required />
				</td>
			</tr>
			<tr>
				<th><label>Pendaftar Saat Ini</label></th>
				<td>
					<p><?php echo esc_html( $registered ); ?> / <?php echo esc_html( $capacity ); ?> peserta</p>
				</td>
			</tr>
		</table>
		<?php
	}

	public static function render_registration_settings( $post ) {
		$whatsapp = get_post_meta( $post->ID, '_whatsapp_number', true );
		$gform    = get_post_meta( $post->ID, '_google_form_url', true );

		?>
		<table class="form-table">
			<tr>
				<th><label for="whatsapp_number">Nomor WhatsApp</label></th>
				<td>
					<input type="text" id="whatsapp_number" name="whatsapp_number"
						value="<?php echo esc_attr( $whatsapp ); ?>"
						placeholder="Contoh: 62812345678" class="regular-text" />
					<p class="description">Nomor yang akan menerima notifikasi registrasi</p>
				</td>
			</tr>
			<tr>
				<th><label for="google_form_url">Google Form URL</label></th>
				<td>
					<input type="url" id="google_form_url" name="google_form_url"
						value="<?php echo esc_attr( $gform ); ?>"
						placeholder="https://forms.gle/..." class="regular-text" />
					<p class="description">Link Google Form untuk registrasi peserta</p>
				</td>
			</tr>
		</table>
		<?php
	}

	public static function save_training_meta( $post_id ) {
		if ( ! isset( $_POST['training_nonce'] ) || ! wp_verify_nonce( $_POST['training_nonce'], 'training_details_nonce' ) ) {
			return;
		}

		if ( wp_is_post_autosave( $post_id ) || wp_is_post_revision( $post_id ) ) {
			return;
		}

		if ( ! current_user_can( 'edit_post', $post_id ) ) {
			return;
		}

		$meta = [];

		if ( isset( $_POST['training_price'] ) ) {
			$meta['price'] = sanitize_text_field( $_POST['training_price'] );
		}
		if ( isset( $_POST['start_date'] ) ) {
			$meta['start_date'] = sanitize_text_field( $_POST['start_date'] );
		}
		if ( isset( $_POST['end_date'] ) ) {
			$meta['end_date'] = sanitize_text_field( $_POST['end_date'] );
		}
		if ( isset( $_POST['capacity'] ) ) {
			$meta['capacity'] = (int) $_POST['capacity'];
		}
		if ( isset( $_POST['whatsapp_number'] ) ) {
			$meta['whatsapp_number'] = sanitize_text_field( $_POST['whatsapp_number'] );
		}
		if ( isset( $_POST['google_form_url'] ) ) {
			$meta['google_form_url'] = esc_url_raw( $_POST['google_form_url'] );
		}

		EBP_Training_Scheduler::update_training_meta( $post_id, $meta );
	}

	public static function render_settings_page() {
		?>
		<div class="wrap">
			<h1>EBP Training Scheduler — Settings</h1>
			<form method="post" action="options.php">
				<?php settings_fields( 'ebp_training_settings' ); ?>
				<?php do_settings_sections( 'ebp-training-settings' ); ?>
				<?php submit_button( 'Simpan Pengaturan' ); ?>
			</form>

			<hr>

			<h2>Cara Menampilkan di Halaman</h2>
			<p>Pakai salah satu shortcode berikut, atau widget Elementor <strong>EBP Training Calendar</strong> / <strong>EBP Training List</strong>:</p>
			<p>
				<code>[ebp-training-calendar]</code> — tampilan kalender<br>
				<code>[ebp-training-list per_page="6"]</code> — tampilan kartu/grid
			</p>
		</div>
		<?php
	}
}
