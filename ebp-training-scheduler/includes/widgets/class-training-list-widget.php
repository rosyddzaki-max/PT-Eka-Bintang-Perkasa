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
		$settings = $this->get_settings_for_display();

		$hide = [];
		if ( 'yes' !== $settings['show_price'] ) {
			$hide[] = '.ebp-training-list-wrapper .card-header .price{display:none}';
		}
		if ( 'yes' !== $settings['show_quota'] ) {
			$hide[] = '.ebp-training-list-wrapper .card-quota{display:none}';
		}
		if ( $hide ) {
			echo '<style>' . implode( '', $hide ) . '</style>';
		}

		$args = [ 'per_page' => (int) $settings['items_per_page'] ];

		include EBP_SCHEDULER_PLUGIN_DIR . 'templates/training-list.php';
	}
}
