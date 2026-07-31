<?php
/**
 * Jadwal pelatihan dalam bentuk kartu/grid.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$per_page  = isset( $args['per_page'] ) ? (int) $args['per_page'] : 6;
$trainings = EBP_Training_Scheduler::get_trainings( [ 'posts_per_page' => $per_page ] );
?>

<div class="ebp-catalog">
	<?php if ( empty( $trainings ) ) : ?>
		<p class="ebp-empty">Belum ada jadwal pelatihan.</p>
	<?php else : ?>
		<div class="ebp-course-grid">
			<?php foreach ( $trainings as $training ) : ?>
				<?php
				$m         = EBP_Training_Scheduler::get_training_meta( $training->ID );
				$title     = EBP_Training_Scheduler::get_display_title( $training );
				$status    = EBP_Training_Scheduler::compute_status( $training->ID );
				$remaining = EBP_Training_Scheduler::get_remaining_quota( $training->ID );
				$pct       = $m['capacity'] > 0
					? min( 100, ( $m['registered'] / $m['capacity'] ) * 100 )
					: 0;
				$wa        = EBP_Training_Scheduler::get_whatsapp_link( $m['whatsapp_number'], $title );
				?>

				<article class="ebp-course">
					<header class="ebp-course-head">
						<?php if ( $m['cat_label'] ) : ?>
							<span class="ebp-cat"><?php echo esc_html( $m['cat_label'] ); ?></span>
						<?php endif; ?>
						<h3><?php echo esc_html( $title ); ?></h3>
					</header>

					<ul class="ebp-course-meta">
						<li>
							<span aria-hidden="true">📅</span>
							<?php
							echo esc_html( $m['start_date'] );
							if ( $m['end_date'] && $m['end_date'] !== $m['start_date'] ) {
								echo ' &rarr; ' . esc_html( $m['end_date'] );
							}
							?>
						</li>
						<?php if ( $m['duration'] ) : ?>
							<li><span aria-hidden="true">🕒</span> <?php echo esc_html( $m['duration'] ); ?></li>
						<?php endif; ?>
					</ul>

					<div class="ebp-quota">
						<div class="ebp-quota-bar">
							<div class="ebp-quota-fill<?php echo 'full' === $status ? ' ebp-quota-fill--full' : ( 'done' === $status ? ' ebp-quota-fill--done' : '' ); ?>"
								style="width: <?php echo esc_attr( $pct ); ?>%"></div>
						</div>
						<span class="ebp-quota-text">
							<?php
							if ( 'done' === $status ) {
								esc_html_e( 'Pelatihan sudah selesai', 'ebp-training-scheduler' );
							} elseif ( 0 === $remaining ) {
								esc_html_e( 'Kuota penuh', 'ebp-training-scheduler' );
							} else {
								printf(
									/* translators: 1: sisa kursi, 2: kapasitas */
									esc_html__( '%1$d dari %2$d kursi tersedia', 'ebp-training-scheduler' ),
									(int) $remaining,
									(int) $m['capacity']
								);
							}
							?>
						</span>
					</div>

					<div class="ebp-course-price">
						<div>
							<span class="ebp-price-label">Biaya per peserta</span>
							<span class="ebp-price-value">
								<?php echo esc_html( EBP_Courses::format_price( $m['price'] ) ?: 'Hubungi kami' ); ?>
							</span>
						</div>
					</div>

					<div class="ebp-actions" style="margin-top:14px">
						<?php if ( 'done' === $status ) : ?>
							<span class="ebp-btn ebp-btn--off">Sudah selesai</span>
						<?php elseif ( 0 === $remaining ) : ?>
							<span class="ebp-btn ebp-btn--off">Kuota penuh</span>
						<?php else : ?>
							<?php if ( $m['google_form_url'] ) : ?>
								<a class="ebp-btn ebp-btn--primary" target="_blank" rel="noopener noreferrer"
									href="<?php echo esc_url( $m['google_form_url'] ); ?>">Daftar</a>
							<?php endif; ?>
							<?php if ( $wa ) : ?>
								<a class="ebp-btn ebp-btn--wa" target="_blank" rel="noopener noreferrer"
									href="<?php echo esc_url( $wa ); ?>">WhatsApp</a>
							<?php endif; ?>
							<?php if ( ! $m['google_form_url'] && ! $wa ) : ?>
								<span class="ebp-btn ebp-btn--off">Info pendaftaran menyusul</span>
							<?php endif; ?>
						<?php endif; ?>
					</div>
				</article>
			<?php endforeach; ?>
		</div>
	<?php endif; ?>
</div>
