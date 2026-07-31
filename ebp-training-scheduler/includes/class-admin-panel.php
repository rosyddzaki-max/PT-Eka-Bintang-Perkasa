<?php
/**
 * Layar admin: meta box untuk katalog & jadwal, plus halaman Settings.
 */

class EBP_Admin_Panel {

	public static function init() {
		add_action( 'add_meta_boxes', [ __CLASS__, 'add_meta_boxes' ] );
		add_action( 'save_post', [ __CLASS__, 'save_meta' ], 10, 2 );
		add_action( 'admin_menu', [ __CLASS__, 'add_admin_menu' ] );
		add_action( 'admin_init', [ __CLASS__, 'register_settings' ] );

		// Kolom ringkas di daftar, supaya harga & tanggal terlihat tanpa membuka entri.
		add_filter( 'manage_' . EBP_Courses::POST_TYPE . '_posts_columns', [ __CLASS__, 'course_columns' ] );
		add_action( 'manage_' . EBP_Courses::POST_TYPE . '_posts_custom_column', [ __CLASS__, 'course_column' ], 10, 2 );
		add_filter( 'manage_' . EBP_Training_Scheduler::POST_TYPE . '_posts_columns', [ __CLASS__, 'schedule_columns' ] );
		add_action( 'manage_' . EBP_Training_Scheduler::POST_TYPE . '_posts_custom_column', [ __CLASS__, 'schedule_column' ], 10, 2 );
	}

	public static function add_admin_menu() {
		add_submenu_page(
			'edit.php?post_type=' . EBP_Training_Scheduler::POST_TYPE,
			'Training Scheduler Settings',
			'Settings',
			'manage_options',
			'ebp-training-settings',
			[ __CLASS__, 'render_settings_page' ]
		);
	}

	/* ---------------------------------------------------------------- meta box */

	public static function add_meta_boxes() {
		add_meta_box(
			'ebp_course_details',
			'Detail Pelatihan (harga, durasi, level)',
			[ __CLASS__, 'render_course_box' ],
			EBP_Courses::POST_TYPE,
			'normal',
			'high'
		);

		add_meta_box(
			'ebp_schedule_details',
			'Detail Jadwal',
			[ __CLASS__, 'render_schedule_box' ],
			EBP_Training_Scheduler::POST_TYPE,
			'normal',
			'high'
		);
	}

	public static function render_course_box( $post ) {
		wp_nonce_field( 'ebp_course_save', 'ebp_course_nonce' );
		$m = EBP_Courses::get_meta( $post->ID );
		?>
		<table class="form-table ebp-form">
			<tr>
				<th><label for="course_price">Harga</label></th>
				<td>
					<input type="text" id="course_price" name="course_price" class="regular-text"
						value="<?php echo esc_attr( $m['price'] ); ?>" placeholder="2500000" />
					<p class="description">
						Angka saja, tanpa titik atau &ldquo;Rp&rdquo;. Contoh: <code>2500000</code>
						&rarr; tampil sebagai <strong>Rp 2.500.000</strong>.
					</p>
				</td>
			</tr>
			<tr>
				<th><label for="course_duration">Durasi</label></th>
				<td>
					<input type="text" id="course_duration" name="course_duration" class="regular-text"
						value="<?php echo esc_attr( $m['duration'] ); ?>" placeholder="1 Hari" />
				</td>
			</tr>
			<tr>
				<th><label for="course_level">Level</label></th>
				<td>
					<select id="course_level" name="course_level">
						<option value="">— pilih —</option>
						<?php foreach ( EBP_Courses::levels() as $val => $label ) : ?>
							<option value="<?php echo esc_attr( $val ); ?>" <?php selected( $m['level'], $val ); ?>>
								<?php echo esc_html( $label ); ?>
							</option>
						<?php endforeach; ?>
					</select>
				</td>
			</tr>
			<tr>
				<th><label for="course_category">Kategori</label></th>
				<td>
					<select id="course_category" name="course_category">
						<option value="">— pilih —</option>
						<?php foreach ( EBP_Courses::categories() as $val => $label ) : ?>
							<option value="<?php echo esc_attr( $val ); ?>" <?php selected( $m['category'], $val ); ?>>
								<?php echo esc_html( $label ); ?>
							</option>
						<?php endforeach; ?>
					</select>
					<p class="description">Menentukan tombol filter di halaman publik.</p>
				</td>
			</tr>
			<tr>
				<th><label for="course_badge">Label Sorotan</label></th>
				<td>
					<input type="text" id="course_badge" name="course_badge" class="regular-text"
						value="<?php echo esc_attr( $m['badge'] ); ?>" placeholder="Terpopuler" />
					<p class="description">Opsional. Kosongkan bila tidak perlu.</p>
				</td>
			</tr>
		</table>
		<p class="description">
			Deskripsi pelatihan diisi di kotak editor utama di atas.
		</p>
		<?php
	}

	public static function render_schedule_box( $post ) {
		wp_nonce_field( 'ebp_schedule_save', 'ebp_schedule_nonce' );
		$m       = EBP_Training_Scheduler::get_training_meta( $post->ID );
		$options = EBP_Courses::options();
		$own     = get_post_meta( $post->ID, '_training_price', true );
		?>
		<table class="form-table ebp-form">
			<tr>
				<th><label for="training_course_id">Pelatihan</label></th>
				<td>
					<?php if ( empty( $options ) ) : ?>
						<p class="ebp-warn">
							Belum ada entri di katalog.
							<a href="<?php echo esc_url( admin_url( 'post-new.php?post_type=' . EBP_Courses::POST_TYPE ) ); ?>">
								Tambah Pelatihan dulu
							</a>, lalu pilih di sini.
						</p>
					<?php else : ?>
						<select id="training_course_id" name="training_course_id">
							<option value="0">— pilih pelatihan —</option>
							<?php foreach ( $options as $id => $label ) : ?>
								<option value="<?php echo esc_attr( $id ); ?>" <?php selected( $m['course_id'], $id ); ?>>
									<?php echo esc_html( $label ); ?>
								</option>
							<?php endforeach; ?>
						</select>
						<p class="description">
							Nama dan harga mengikuti katalog. Ubah harga di
							<strong>Jadwal Pelatihan &rarr; Katalog Pelatihan</strong>
							dan semua jadwalnya ikut berubah.
						</p>
					<?php endif; ?>
				</td>
			</tr>
			<tr>
				<th><label for="start_date">Tanggal Mulai</label></th>
				<td>
					<input type="date" id="start_date" name="start_date"
						value="<?php echo esc_attr( $m['start_date'] ); ?>" required />
				</td>
			</tr>
			<tr>
				<th><label for="end_date">Tanggal Selesai</label></th>
				<td>
					<input type="date" id="end_date" name="end_date"
						value="<?php echo esc_attr( $m['end_date'] ); ?>" />
					<p class="description">Kosongkan bila pelatihan hanya satu hari.</p>
				</td>
			</tr>
			<tr>
				<th><label for="capacity">Kapasitas</label></th>
				<td>
					<input type="number" id="capacity" name="capacity" min="1"
						value="<?php echo esc_attr( $m['capacity'] ); ?>" required />
					<p class="description">Jumlah kursi yang tersedia.</p>
				</td>
			</tr>
			<tr>
				<th><label for="registered">Sudah Mendaftar</label></th>
				<td>
					<input type="number" id="registered" name="registered" min="0"
						value="<?php echo esc_attr( $m['registered'] ); ?>" />
					<p class="description">
						Sisa kursi dihitung otomatis: <strong><?php
							echo esc_html( EBP_Training_Scheduler::get_remaining_quota( $post->ID ) );
						?></strong> tersisa.
						Status berubah menjadi <em>Kuota Penuh</em> saat angka ini mencapai kapasitas.
					</p>
				</td>
			</tr>
			<tr>
				<th><label for="training_price">Harga Khusus</label></th>
				<td>
					<input type="text" id="training_price" name="training_price" class="regular-text"
						value="<?php echo esc_attr( $own ); ?>" placeholder="ikuti harga katalog" />
					<p class="description">
						Kosongkan untuk memakai harga katalog
						<?php if ( $m['price'] ) : ?>
							(saat ini <strong><?php echo esc_html( EBP_Courses::format_price( $m['price'] ) ); ?></strong>)
						<?php endif; ?>.
						Isi hanya bila jadwal ini berharga beda, misalnya promo.
					</p>
				</td>
			</tr>
		</table>
		<?php
	}

	/* ------------------------------------------------------------------- save */

	public static function save_meta( $post_id, $post ) {
		if ( wp_is_post_autosave( $post_id ) || wp_is_post_revision( $post_id ) ) {
			return;
		}
		if ( ! current_user_can( 'edit_post', $post_id ) ) {
			return;
		}

		if ( EBP_Courses::POST_TYPE === $post->post_type ) {
			if ( ! isset( $_POST['ebp_course_nonce'] )
				|| ! wp_verify_nonce( $_POST['ebp_course_nonce'], 'ebp_course_save' ) ) {
				return;
			}
			EBP_Courses::update_meta( $post_id, [
				'price'    => isset( $_POST['course_price'] ) ? $_POST['course_price'] : '',
				'duration' => isset( $_POST['course_duration'] ) ? $_POST['course_duration'] : '',
				'level'    => isset( $_POST['course_level'] ) ? $_POST['course_level'] : '',
				'category' => isset( $_POST['course_category'] ) ? $_POST['course_category'] : '',
				'badge'    => isset( $_POST['course_badge'] ) ? $_POST['course_badge'] : '',
			] );
			return;
		}

		if ( EBP_Training_Scheduler::POST_TYPE === $post->post_type ) {
			if ( ! isset( $_POST['ebp_schedule_nonce'] )
				|| ! wp_verify_nonce( $_POST['ebp_schedule_nonce'], 'ebp_schedule_save' ) ) {
				return;
			}

			$meta = [];
			foreach ( [
				'training_course_id' => 'course_id',
				'start_date'         => 'start_date',
				'end_date'           => 'end_date',
				'capacity'           => 'capacity',
				'registered'         => 'registered',
				'training_price'     => 'price',
			] as $field => $key ) {
				if ( isset( $_POST[ $field ] ) ) {
					$meta[ $key ] = $_POST[ $field ];
				}
			}

			// Tanggal selesai tidak boleh mendahului tanggal mulai.
			if ( ! empty( $meta['start_date'] ) && ! empty( $meta['end_date'] )
				&& $meta['end_date'] < $meta['start_date'] ) {
				$meta['end_date'] = $meta['start_date'];
			}
			if ( empty( $meta['end_date'] ) && ! empty( $meta['start_date'] ) ) {
				$meta['end_date'] = $meta['start_date'];
			}

			// Pendaftar tidak boleh melebihi kapasitas.
			if ( isset( $meta['registered'], $meta['capacity'] ) ) {
				$cap = (int) $meta['capacity'];
				if ( $cap > 0 ) {
					$meta['registered'] = min( (int) $meta['registered'], $cap );
				}
			}

			EBP_Training_Scheduler::update_training_meta( $post_id, $meta );
			update_post_meta( $post_id, '_training_status',
				EBP_Training_Scheduler::compute_status( $post_id ) );
		}
	}

	/* ---------------------------------------------------------------- kolom */

	public static function course_columns( $cols ) {
		$new = [];
		foreach ( $cols as $k => $v ) {
			$new[ $k ] = $v;
			if ( 'title' === $k ) {
				$new['ebp_price']    = 'Harga';
				$new['ebp_duration'] = 'Durasi';
				$new['ebp_cat']      = 'Kategori';
			}
		}
		return $new;
	}

	public static function course_column( $col, $post_id ) {
		$m = EBP_Courses::get_meta( $post_id );
		if ( 'ebp_price' === $col ) {
			echo $m['price']
				? '<strong>' . esc_html( EBP_Courses::format_price( $m['price'] ) ) . '</strong>'
				: '<em style="color:#b32d2e">belum diisi</em>';
		} elseif ( 'ebp_duration' === $col ) {
			echo esc_html( $m['duration'] ?: '—' );
		} elseif ( 'ebp_cat' === $col ) {
			echo esc_html( $m['cat_label'] ?: '—' );
		}
	}

	public static function schedule_columns( $cols ) {
		$new = [];
		foreach ( $cols as $k => $v ) {
			$new[ $k ] = $v;
			if ( 'title' === $k ) {
				$new['ebp_course'] = 'Pelatihan';
				$new['ebp_dates']  = 'Tanggal';
				$new['ebp_quota']  = 'Kuota';
				$new['ebp_status'] = 'Status';
			}
		}
		return $new;
	}

	public static function schedule_column( $col, $post_id ) {
		$m = EBP_Training_Scheduler::get_training_meta( $post_id );

		if ( 'ebp_course' === $col ) {
			if ( $m['course_id'] ) {
				printf(
					'<a href="%s">%s</a><br><small>%s</small>',
					esc_url( get_edit_post_link( $m['course_id'] ) ),
					esc_html( $m['course_title'] ),
					esc_html( EBP_Courses::format_price( $m['price'] ) )
				);
			} else {
				echo '<em style="color:#b32d2e">belum dipilih</em>';
			}
		} elseif ( 'ebp_dates' === $col ) {
			$start = $m['start_date'];
			$end   = $m['end_date'];
			echo esc_html( $start ?: '—' );
			if ( $end && $end !== $start ) {
				echo ' &rarr; ' . esc_html( $end );
			}
		} elseif ( 'ebp_quota' === $col ) {
			printf(
				'%d / %d<br><small>%d tersisa</small>',
				(int) $m['registered'],
				(int) $m['capacity'],
				EBP_Training_Scheduler::get_remaining_quota( $post_id )
			);
		} elseif ( 'ebp_status' === $col ) {
			$labels = [
				'done'     => [ 'Selesai', '#16a34a' ],
				'full'     => [ 'Kuota Penuh', '#dc2626' ],
				'upcoming' => [ 'Terjadwal', '#ca8a04' ],
			];
			$st = EBP_Training_Scheduler::compute_status( $post_id );
			$l  = isset( $labels[ $st ] ) ? $labels[ $st ] : [ $st, '#666' ];
			printf(
				'<span style="display:inline-block;padding:2px 8px;border-radius:10px;'
				. 'background:%s;color:#fff;font-size:11px;font-weight:600">%s</span>',
				esc_attr( $l[1] ),
				esc_html( $l[0] )
			);
		}
	}

	/* ------------------------------------------------------------- settings */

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
				echo '<p>Nilai di sini dipakai untuk semua jadwal yang tidak mengisi nomor '
					. 'WhatsApp / Google Form sendiri. Jadi Anda cukup mengisi sekali di sini.</p>';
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
					Boleh format lokal (<code>081210461609</code>) — otomatis dikonversi.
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
					Kosongkan dulu kalau Google Form belum siap — tombol Google Form otomatis
					disembunyikan sampai URL-nya diisi. Tombol WhatsApp tetap tampil.
				</p>
				<?php
			},
			'ebp-training-settings',
			'ebp_registration_defaults'
		);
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
			<p>Pakai salah satu shortcode berikut, atau widget Elementor dengan nama sama:</p>
			<table class="widefat striped" style="max-width:760px">
				<thead><tr><th>Shortcode</th><th>Menampilkan</th></tr></thead>
				<tbody>
					<tr>
						<td><code>[ebp-training-page]</code></td>
						<td>Katalog pelatihan + kalender jadwal (halaman lengkap)</td>
					</tr>
					<tr>
						<td><code>[ebp-training-catalog]</code></td>
						<td>Hanya katalog pelatihan beserta harga</td>
					</tr>
					<tr>
						<td><code>[ebp-training-calendar]</code></td>
						<td>Hanya kalender jadwal</td>
					</tr>
					<tr>
						<td><code>[ebp-training-list]</code></td>
						<td>Jadwal dalam bentuk kartu/grid</td>
					</tr>
				</tbody>
			</table>
		</div>
		<?php
	}
}
