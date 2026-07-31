<?php
/**
 * Training Calendar Widget untuk Elementor
 */

class EBP_Training_Calendar_Widget extends \Elementor\Widget_Base {

	public function get_name() {
		return 'ebp-training-calendar';
	}

	public function get_title() {
		return 'EBP Training Calendar';
	}

	public function get_icon() {
		return 'eicon-calendar';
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
			'show_legend',
			[
				'label'   => 'Show Legend',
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
			'primary_color',
			[
				'label'   => 'Primary Color',
				'type'    => \Elementor\Controls_Manager::COLOR,
				'default' => '#CC1C1C',
			]
		);

		$this->end_controls_section();
	}

	protected function render() {
		$settings = $this->get_settings_for_display();

		if ( 'yes' !== $settings['show_legend'] ) {
			echo '<style>.ebp-training-calendar-wrapper .legend{display:none}</style>';
		}

		include EBP_SCHEDULER_PLUGIN_DIR . 'templates/training-calendar.php';
	}
}
