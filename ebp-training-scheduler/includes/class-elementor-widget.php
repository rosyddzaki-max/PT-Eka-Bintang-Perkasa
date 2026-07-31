<?php
/**
 * Elementor Widget untuk Training Scheduler
 */

class EBP_Elementor_Widget {

	public static function init() {
		add_action( 'elementor/widgets/register', [ __CLASS__, 'register_widgets' ] );
		add_action( 'elementor/frontend/after_register_scripts', [ __CLASS__, 'register_widget_scripts' ] );
	}

	public static function register_widgets( $widgets_manager ) {
		if ( class_exists( 'Elementor\Widget_Base' ) ) {
			require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/widgets/class-training-calendar-widget.php';
			require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/widgets/class-training-list-widget.php';

			$widgets_manager->register( new EBP_Training_Calendar_Widget() );
			$widgets_manager->register( new EBP_Training_List_Widget() );
		}
	}

	public static function register_widget_scripts() {
		wp_enqueue_script(
			'ebp-calendar-js',
			'https://cdn.jsdelivr.net/npm/calendar@1.1.1/build/calendar.min.js',
			[],
			'1.1.1',
			true
		);
	}
}
