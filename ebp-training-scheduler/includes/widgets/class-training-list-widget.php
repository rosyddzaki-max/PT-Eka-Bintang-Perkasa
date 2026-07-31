<?php
/**
 * Training List Widget untuk Elementor
 */

class EBP_Training_List_Widget extends \Elementor\Widget_Base {

	public function get_name() {
		return 'ebp-training-list';
	}

	public function get_title() {
		return 'EBP Training List';
	}

	public function get_icon() {
		return 'eicon-list-check';
	}

	public function get_categories() {
		return [ 'general' ];
	}

	protected function register_controls() {
		$this->start_controls_section(
			'content_section',
			[
				'label' => 'Settings',
				'tab'   => \Elementor\Controls_Manager::TAB_CONTENT,
			]
		);

		$this->add_control(
			'items_per_page',
			[
				'label'   => 'Items Per Page',
				'type'    => \Elementor\Controls_Manager::NUMBER,
				'default' => 6,
				'min'     => 1,
				'max'     => 50,
			]
		);

		$this->add_control(
			'show_price',
			[
				'label'   => 'Show Price',
				'type'    => \Elementor\Controls_Manager::SWITCHER,
				'default' => 'yes',
			]
		);

		$this->add_control(
			'show_quota',
			[
				'label'   => 'Show Quota',
				'type'    => \Elementor\Controls_Manager::SWITCHER,
				'default' => 'yes',
			]
		);

		$this->end_controls_section();

		$this->start_controls_section(
			'style_section',
			[
				'label' => 'Style',
				'tab'   => \Elementor\Controls_Manager::TAB_STYLE,
			]
		);

		$this->add_control(
			'card_background',
			[
				'label'   => 'Card Background',
				'type'    => \Elementor\Controls_Manager::COLOR,
				'default' => '#ffffff',
			]
		);

		$this->end_controls_section();
	}

	protected function render() {
		$settings  = $this->get_settings_for_display();
		$trainings = EBP_Training_Scheduler::get_trainings( [
			'posts_per_page' => $settings['items_per_page'],
		] );

		?>
		<div class="ebp-training-list-wrapper">
			<div class="training-cards">
				<?php foreach ( $trainings as $training ) : ?>
					<?php
					$meta = EBP_Training_Scheduler::get_training_meta( $training->ID );
					$remaining = EBP_Training_Scheduler::get_remaining_quota( $training->ID );
					?>
					<div class="training-card">
						<div class="card-header">
							<h3><?php echo esc_html( $training->post_title ); ?></h3>
							<?php if ( $settings['show_price'] === 'yes' ) : ?>
								<div class="price">Rp <?php echo number_format( (int) $meta['price'] ); ?></div>
							<?php endif; ?>
						</div>

						<div class="card-body">
							<p><?php echo wp_trim_words( $training->post_content, 20 ); ?></p>

							<div class="card-dates">
								<span>📅 <?php echo esc_html( $meta['start_date'] ); ?></span>
								<span>s/d <?php echo esc_html( $meta['end_date'] ); ?></span>
							</div>

							<?php if ( $settings['show_quota'] === 'yes' ) : ?>
								<div class="card-quota">
									<div class="quota-bar">
										<div class="quota-filled" style="width: <?php echo ( $meta['registered'] / $meta['capacity'] ) * 100; ?>%"></div>
									</div>
									<span class="quota-text"><?php echo esc_html( $remaining ); ?> / <?php echo esc_html( $meta['capacity'] ); ?> tersedia</span>
								</div>
							<?php endif; ?>
						</div>

						<div class="card-footer">
							<a href="<?php echo esc_url( $meta['google_form_url'] ); ?>" target="_blank" class="btn-register btn-gform">
								📋 Google Form
							</a>
							<a href="https://wa.me/<?php echo esc_attr( str_replace( [ '-', ' ', '+' ], '', $meta['whatsapp_number'] ) ); ?>" target="_blank" class="btn-register btn-whatsapp">
								💬 WhatsApp
							</a>
						</div>
					</div>
				<?php endforeach; ?>
			</div>
		</div>
		<?php
	}
}
