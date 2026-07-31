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
			<button class="btn-prev" onclick="changeMonth(-1)" aria-label="<?php esc_attr_e( 'Bulan sebelumnya', 'ebp-training-scheduler' ); ?>">‹</button>
			<span class="cal-month-label"></span>
			<button class="btn-next" onclick="changeMonth(1)" aria-label="<?php esc_attr_e( 'Bulan berikutnya', 'ebp-training-scheduler' ); ?>">›</button>
		</div>
	</div>

	<div class="calendar-grid"></div>
	<div class="day-detail"></div>

	<div class="admin-bar">
		<span class="admin-badge" id="admin-badge" style="display:none">🟢 <?php esc_html_e( 'Mode Admin Aktif', 'ebp-training-scheduler' ); ?></span>
		<button class="btn-admin" id="admin-login-btn" onclick="openLoginModal()">🔒 <?php esc_html_e( 'Admin Login', 'ebp-training-scheduler' ); ?></button>
		<button class="btn-logout" id="admin-logout-btn" style="display:none" onclick="adminLogout()">
			<?php esc_html_e( 'Logout', 'ebp-training-scheduler' ); ?>
		</button>
	</div>

	<div class="admin-panel" id="admin-panel" style="display:none">
		<h3>🛠️ <?php esc_html_e( 'Panel Admin — Input & Revisi Jadwal Pelatihan', 'ebp-training-scheduler' ); ?></h3>
		<div class="admin-note">
			<?php esc_html_e( 'Perubahan tersimpan otomatis di browser ini (localStorage). Username/password demo: admin / admin123', 'ebp-training-scheduler' ); ?>
		</div>
		<div class="admin-form">
			<!-- Admin form akan dirender oleh JavaScript -->
		</div>
	</div>
</div>
