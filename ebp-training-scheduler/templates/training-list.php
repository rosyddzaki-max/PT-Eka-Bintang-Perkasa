<?php
/**
 * Training List Template
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$trainings = EBP_Training_Scheduler::get_trainings( [
	'posts_per_page' => isset( $args['per_page'] ) ? $args['per_page'] : 6,
] );
?>

<div class="ebp-training-list-wrapper">
	<div class="training-cards">
		<?php foreach ( $trainings as $training ) : ?>
			<?php
			$meta      = EBP_Training_Scheduler::get_training_meta( $training->ID );
			$remaining = EBP_Training_Scheduler::get_remaining_quota( $training->ID );
			$progress  = $meta['capacity'] > 0 ? ( $meta['registered'] / $meta['capacity'] ) * 100 : 0;
			?>

			<div class="training-card">
				<div class="card-header">
					<h3><?php echo esc_html( $training->post_title ); ?></h3>
					<?php if ( $meta['price'] ) : ?>
						<div class="price">
							Rp <?php echo number_format( (int) $meta['price'], 0, ',', '.' ); ?>
						</div>
					<?php endif; ?>
				</div>

				<div class="card-body">
					<p><?php echo wp_trim_words( wp_strip_all_tags( $training->post_content ), 20 ); ?></p>

					<div class="card-dates">
						<span>📅 <?php echo esc_html( $meta['start_date'] ); ?></span>
						<span><?php esc_html_e( 's/d', 'ebp-training-scheduler' ); ?> <?php echo esc_html( $meta['end_date'] ); ?></span>
					</div>

					<div class="card-quota">
						<div class="quota-bar">
							<div class="quota-filled" style="width: <?php echo esc_attr( $progress ); ?>%"></div>
						</div>
						<span class="quota-text">
							<?php echo esc_html( $remaining ); ?> / <?php echo esc_html( $meta['capacity'] ); ?>
							<?php esc_html_e( 'tersedia', 'ebp-training-scheduler' ); ?>
						</span>
					</div>
				</div>

				<div class="card-footer">
					<?php
					$whatsapp_link = EBP_Training_Scheduler::get_whatsapp_link(
						$meta['whatsapp_number'],
						$training->post_title
					);

					if ( 0 === $remaining ) :
						?>
						<span class="btn-register btn-disabled"><?php esc_html_e( 'Kuota penuh', 'ebp-training-scheduler' ); ?></span>
					<?php else : ?>
						<?php if ( $meta['google_form_url'] ) : ?>
							<a href="<?php echo esc_url( $meta['google_form_url'] ); ?>" target="_blank" rel="noopener noreferrer" class="btn-register btn-gform">
								📋 <?php esc_html_e( 'Daftar', 'ebp-training-scheduler' ); ?>
							</a>
						<?php endif; ?>

						<?php if ( $whatsapp_link ) : ?>
							<a href="<?php echo esc_url( $whatsapp_link ); ?>" target="_blank" rel="noopener noreferrer" class="btn-register btn-whatsapp">
								💬 WhatsApp
							</a>
						<?php endif; ?>

						<?php if ( ! $meta['google_form_url'] && ! $whatsapp_link ) : ?>
							<span class="btn-register btn-disabled"><?php esc_html_e( 'Info pendaftaran menyusul', 'ebp-training-scheduler' ); ?></span>
						<?php endif; ?>
					<?php endif; ?>
				</div>
			</div>
		<?php endforeach; ?>
	</div>

	<?php if ( empty( $trainings ) ) : ?>
		<div style="text-align: center; padding: 40px; color: #999;">
			<?php esc_html_e( 'Tidak ada pelatihan yang tersedia', 'ebp-training-scheduler' ); ?>
		</div>
	<?php endif; ?>
</div>
