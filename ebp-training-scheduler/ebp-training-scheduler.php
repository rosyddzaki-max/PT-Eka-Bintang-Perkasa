<?php
/**
 * Plugin Name: EBP Training Scheduler
 * Plugin URI: https://ekabintangperkasa.com/
 * Description: Katalog pelatihan beserta harga dan kalender jadwal, dengan pendaftaran via Google Form dan WhatsApp.
 * Version: 2.0.0
 * Author: PT Eka Bintang Perkasa
 * Author URI: https://ekabintangperkasa.com/
 * Text Domain: ebp-training-scheduler
 * Requires at least: 5.0
 * Requires PHP: 7.4
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'EBP_SCHEDULER_PLUGIN_DIR', plugin_dir_path( __FILE__ ) );
define( 'EBP_SCHEDULER_PLUGIN_URL', plugin_dir_url( __FILE__ ) );
define( 'EBP_SCHEDULER_VERSION', '2.0.0' );

require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-training-scheduler.php';
require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-admin-panel.php';
require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-rest-api.php';
require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-elementor-widget.php';

add_action( 'plugins_loaded', function () {
	EBP_Courses::init();
	EBP_Training_Scheduler::init();
	EBP_Admin_Panel::init();
	EBP_REST_API::init();
	EBP_Elementor_Widget::init();
} );

register_activation_hook( __FILE__, function () {
	EBP_Courses::register_post_type();
	EBP_Training_Scheduler::activate();
	flush_rewrite_rules();
} );

register_deactivation_hook( __FILE__, function () {
	flush_rewrite_rules();
} );

/* -------------------------------------------------------------------- aset */

/**
 * Aset publik hanya dimuat pada halaman yang benar-benar memakai plugin ini,
 * supaya halaman lain tidak kebagian CSS/JS yang tidak dipakai.
 */
function ebp_scheduler_enqueue_assets() {
	if ( wp_style_is( 'ebp-scheduler-style', 'enqueued' ) ) {
		return;
	}

	wp_enqueue_style(
		'ebp-scheduler-style',
		EBP_SCHEDULER_PLUGIN_URL . 'assets/css/training-scheduler.css',
		[],
		EBP_SCHEDULER_VERSION
	);

	wp_enqueue_script(
		'ebp-scheduler-script',
		EBP_SCHEDULER_PLUGIN_URL . 'assets/js/training-scheduler.js',
		[],
		EBP_SCHEDULER_VERSION,
		true
	);

	wp_localize_script( 'ebp-scheduler-script', 'ebpScheduler', [
		'restUrl' => rest_url( EBP_REST_API::NS ),
	] );
}

add_action( 'admin_enqueue_scripts', function ( $hook ) {
	$screen = function_exists( 'get_current_screen' ) ? get_current_screen() : null;
	$types  = [ EBP_Courses::POST_TYPE, EBP_Training_Scheduler::POST_TYPE ];

	$relevant = ( $screen && in_array( $screen->post_type, $types, true ) )
		|| false !== strpos( (string) $hook, 'ebp-training' );

	if ( $relevant ) {
		wp_enqueue_style(
			'ebp-scheduler-admin',
			EBP_SCHEDULER_PLUGIN_URL . 'assets/css/admin.css',
			[],
			EBP_SCHEDULER_VERSION
		);
	}
} );

/* ------------------------------------------------------------------- view */

/**
 * Render satu view dan pastikan asetnya termuat.
 *
 * @param string $view page|catalog|calendar|list
 * @param array  $args Diteruskan ke template sebagai $args.
 */
function ebp_scheduler_render( $view, $args = [] ) {
	ebp_scheduler_enqueue_assets();

	ob_start();

	switch ( $view ) {
		case 'page':
			ebp_scheduler_page_view();
			break;
		case 'catalog':
			ebp_scheduler_catalog_view();
			break;
		case 'calendar':
			include EBP_SCHEDULER_PLUGIN_DIR . 'templates/training-calendar.php';
			break;
		case 'list':
			include EBP_SCHEDULER_PLUGIN_DIR . 'templates/training-list.php';
			break;
	}

	return ob_get_clean();
}

/** Halaman lengkap: katalog + kalender, masing-masing dengan judul bagian. */
function ebp_scheduler_page_view() {
	?>
	<div class="ebp-page">
		<section class="ebp-section">
			<header class="ebp-sec-head">
				<span class="ebp-eyebrow">Katalog Pelatihan</span>
				<h2>Program &amp; <em>biaya pelatihan</em></h2>
				<p>
					Program pelatihan keselamatan untuk personel offshore dan industri.
					Biaya di bawah berlaku per peserta.
				</p>
			</header>
			<?php ebp_scheduler_catalog_view(); ?>
		</section>

		<section class="ebp-section ebp-section--alt">
			<header class="ebp-sec-head">
				<span class="ebp-eyebrow">Kalender Pelatihan</span>
				<h2>Jadwal &amp; <em>ketersediaan kursi</em></h2>
				<p>Klik tanggal bertanda untuk melihat detail program, sisa kursi, dan mendaftar.</p>
			</header>
			<?php include EBP_SCHEDULER_PLUGIN_DIR . 'templates/training-calendar.php'; ?>
		</section>
	</div>
	<?php
}

/** Kartu katalog: nama, kategori, durasi, level, deskripsi, harga. */
function ebp_scheduler_catalog_view() {
	$courses    = EBP_Courses::get_courses();
	$categories = EBP_Courses::categories();

	// Hanya tampilkan tombol filter untuk kategori yang benar-benar terpakai.
	$used = [];
	foreach ( $courses as $course ) {
		$cat = get_post_meta( $course->ID, '_course_category', true );
		if ( $cat && isset( $categories[ $cat ] ) ) {
			$used[ $cat ] = $categories[ $cat ];
		}
	}
	?>
	<div class="ebp-catalog">
		<?php if ( empty( $courses ) ) : ?>
			<p class="ebp-empty">Katalog pelatihan belum diisi.</p>
		<?php else : ?>

			<?php if ( count( $used ) > 1 ) : ?>
				<div class="ebp-filters" role="group" aria-label="Filter kategori pelatihan">
					<button type="button" class="ebp-filter is-active" data-cat="all">Semua</button>
					<?php foreach ( $used as $slug => $label ) : ?>
						<button type="button" class="ebp-filter" data-cat="<?php echo esc_attr( $slug ); ?>">
							<?php echo esc_html( $label ); ?>
						</button>
					<?php endforeach; ?>
				</div>
			<?php endif; ?>

			<div class="ebp-course-grid">
				<?php foreach ( $courses as $course ) : ?>
					<?php
					$m       = EBP_Courses::get_meta( $course->ID );
					$excerpt = wp_trim_words( wp_strip_all_tags( $course->post_content ), 28 );
					?>
					<article class="ebp-course" data-cat="<?php echo esc_attr( $m['category'] ); ?>">
						<?php if ( $m['badge'] ) : ?>
							<span class="ebp-badge"><?php echo esc_html( $m['badge'] ); ?></span>
						<?php endif; ?>

						<header class="ebp-course-head">
							<?php if ( $m['cat_label'] ) : ?>
								<span class="ebp-cat"><?php echo esc_html( $m['cat_label'] ); ?></span>
							<?php endif; ?>
							<h3><?php echo esc_html( $course->post_title ); ?></h3>
						</header>

						<ul class="ebp-course-meta">
							<?php if ( $m['duration'] ) : ?>
								<li><span aria-hidden="true">&#128339;</span> <?php echo esc_html( $m['duration'] ); ?></li>
							<?php endif; ?>
							<?php if ( $m['level'] ) : ?>
								<li><span aria-hidden="true">&#128246;</span> <?php echo esc_html( $m['level'] ); ?></li>
							<?php endif; ?>
						</ul>

						<?php if ( $excerpt ) : ?>
							<p class="ebp-course-desc"><?php echo esc_html( $excerpt ); ?></p>
						<?php endif; ?>

						<div class="ebp-course-price">
							<div>
								<span class="ebp-price-label">Biaya per peserta</span>
								<span class="ebp-price-value">
									<?php echo esc_html( EBP_Courses::format_price( $m['price'] ) ?: 'Hubungi kami' ); ?>
								</span>
							</div>
						</div>
					</article>
				<?php endforeach; ?>
			</div>

			<p class="ebp-note">
				Harga dapat berubah dan belum termasuk PPN kecuali dinyatakan lain.
				Untuk pelatihan <em>in-house</em> atau grup, hubungi kami untuk penawaran khusus.
			</p>
		<?php endif; ?>
	</div>
	<?php
}

/* -------------------------------------------------------------- shortcode */

add_shortcode( 'ebp-training-page', function () {
	return ebp_scheduler_render( 'page' );
} );

add_shortcode( 'ebp-training-catalog', function () {
	return ebp_scheduler_render( 'catalog' );
} );

add_shortcode( 'ebp-training-calendar', function () {
	return ebp_scheduler_render( 'calendar' );
} );

add_shortcode( 'ebp-training-list', function ( $atts ) {
	return ebp_scheduler_render( 'list', shortcode_atts( [ 'per_page' => 6 ], $atts ) );
} );
