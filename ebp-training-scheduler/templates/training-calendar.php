<?php
/**
 * Kalender jadwal pelatihan.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
?>

<div class="ebp-calendar-wrap">
	<div class="ebp-legend">
		<span class="ebp-lg"><i class="ebp-dot ebp-dot--done"></i>Selesai</span>
		<span class="ebp-lg"><i class="ebp-dot ebp-dot--up"></i>Terjadwal — kursi tersedia</span>
		<span class="ebp-lg"><i class="ebp-dot ebp-dot--full"></i>Kuota penuh</span>
	</div>

	<div class="ebp-cal-toolbar">
		<button type="button" class="ebp-cal-nav" data-move="-1" aria-label="Bulan sebelumnya">&lsaquo;</button>
		<span class="ebp-cal-label" aria-live="polite"></span>
		<button type="button" class="ebp-cal-nav" data-move="1" aria-label="Bulan berikutnya">&rsaquo;</button>
	</div>

	<div class="ebp-cal-grid"></div>
	<div class="ebp-day-detail" aria-live="polite"></div>

	<div class="ebp-upcoming">
		<h3>Jadwal terdekat</h3>
		<div class="ebp-upcoming-list"></div>
	</div>

	<?php
	// Hanya user yang login dan punya hak edit yang melihat tautan ini.
	// Pengelolaan dilakukan di WP Admin, di mana WordPress memeriksa hak akses.
	if ( current_user_can( 'edit_posts' ) ) :
		?>
		<div class="ebp-admin-bar">
			<span class="ebp-admin-badge">Anda login sebagai pengelola</span>
			<a class="ebp-btn ebp-btn--ghost"
				href="<?php echo esc_url( admin_url( 'edit.php?post_type=' . EBP_Training_Scheduler::POST_TYPE ) ); ?>">
				Kelola Jadwal
			</a>
			<a class="ebp-btn ebp-btn--ghost"
				href="<?php echo esc_url( admin_url( 'edit.php?post_type=' . EBP_Courses::POST_TYPE ) ); ?>">
				Katalog &amp; Harga
			</a>
		</div>
	<?php endif; ?>
</div>
