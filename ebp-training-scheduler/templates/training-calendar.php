<?php
/**
 * Training Calendar Template
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
?>

<div class="ebp-training-calendar-wrapper">
	<div class="legend">
		<div class="legend-item">
			<div class="legend-dot green"></div>
			<span><?php esc_html_e( 'Selesai', 'ebp-training-scheduler' ); ?></span>
		</div>
		<div class="legend-item">
			<div class="legend-dot yellow"></div>
			<span><?php esc_html_e( 'Terjadwal', 'ebp-training-scheduler' ); ?></span>
		</div>
		<div class="legend-item">
			<div class="legend-dot red"></div>
			<span><?php esc_html_e( 'Kuota Penuh', 'ebp-training-scheduler' ); ?></span>
		</div>
	</div>

	<div class="schedule-toolbar">
		<div class="cal-nav">
			<button type="button" class="btn-prev" onclick="changeMonth(-1)" aria-label="<?php esc_attr_e( 'Bulan sebelumnya', 'ebp-training-scheduler' ); ?>">&lsaquo;</button>
			<span class="cal-month-label"></span>
			<button type="button" class="btn-next" onclick="changeMonth(1)" aria-label="<?php esc_attr_e( 'Bulan berikutnya', 'ebp-training-scheduler' ); ?>">&rsaquo;</button>
		</div>
	</div>

	<div class="calendar-grid"></div>
	<div class="day-detail"></div>

	<?php
	// Hanya user yang benar-benar login di WordPress dan punya hak edit yang
	// melihat tautan ini. Pengelolaan jadwal dilakukan di WP Admin, di mana
	// pemeriksaan hak akses dan nonce ditangani WordPress.
	if ( current_user_can( 'edit_posts' ) ) :
		?>
		<div class="admin-bar">
			<span class="admin-badge">
				<?php esc_html_e( 'Anda login sebagai pengelola', 'ebp-training-scheduler' ); ?>
			</span>
			<a class="btn-admin" href="<?php echo esc_url( admin_url( 'edit.php?post_type=training-schedule' ) ); ?>">
				<?php esc_html_e( 'Kelola Jadwal Pelatihan', 'ebp-training-scheduler' ); ?>
			</a>
			<a class="btn-admin" href="<?php echo esc_url( admin_url( 'post-new.php?post_type=training-schedule' ) ); ?>">
				<?php esc_html_e( 'Tambah Pelatihan', 'ebp-training-scheduler' ); ?>
			</a>
		</div>
	<?php endif; ?>
</div>
