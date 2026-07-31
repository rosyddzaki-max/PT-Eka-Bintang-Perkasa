<?php
/**
 * Plugin Name: EBP Training Scheduler
 * Plugin URI: https://ekabintangperkasa.com/
 * Description: Custom plugin untuk scheduling pelatihan dengan integrasi calendar, WhatsApp, dan Google Form
 * Version: 1.0.0
 * Author: PT Eka Bintang Perkasa
 * Author URI: https://ekabintangperkasa.com/
 * Text Domain: ebp-training-scheduler
 * Domain Path: /languages
 * Requires at least: 5.0
 * Requires PHP: 7.4
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'EBP_SCHEDULER_PLUGIN_DIR', plugin_dir_path( __FILE__ ) );
define( 'EBP_SCHEDULER_PLUGIN_URL', plugin_dir_url( __FILE__ ) );
define( 'EBP_SCHEDULER_VERSION', '1.0.0' );

// Include required files
require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-training-scheduler.php';
require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-admin-panel.php';
require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-rest-api.php';
require_once EBP_SCHEDULER_PLUGIN_DIR . 'includes/class-elementor-widget.php';

// Initialize plugin
add_action( 'plugins_loaded', function() {
	EBP_Training_Scheduler::init();
	EBP_Admin_Panel::init();
	EBP_REST_API::init();
	EBP_Elementor_Widget::init();
} );

// Activation hook
register_activation_hook( __FILE__, function() {
	EBP_Training_Scheduler::activate();
	flush_rewrite_rules();
} );

// Deactivation hook
register_deactivation_hook( __FILE__, function() {
	flush_rewrite_rules();
} );

// Enqueue styles and scripts
add_action( 'wp_enqueue_scripts', function() {
	wp_enqueue_style(
		'ebp-scheduler-style',
		EBP_SCHEDULER_PLUGIN_URL . 'assets/css/training-scheduler.css',
		[],
		EBP_SCHEDULER_VERSION
	);

	wp_enqueue_script(
		'ebp-scheduler-script',
		EBP_SCHEDULER_PLUGIN_URL . 'assets/js/training-scheduler.js',
		[ 'jquery' ],
		EBP_SCHEDULER_VERSION,
		true
	);

	wp_localize_script( 'ebp-scheduler-script', 'ebpScheduler', [
		'ajaxUrl' => admin_url( 'admin-ajax.php' ),
		'nonce'   => wp_create_nonce( 'ebp_scheduler_nonce' ),
		'restUrl' => rest_url( 'ebp-scheduler/v1' ),
	] );
} );

// Admin styles and scripts
add_action( 'admin_enqueue_scripts', function( $hook ) {
	if ( strpos( $hook, 'ebp-training' ) === false ) {
		return;
	}

	wp_enqueue_style(
		'ebp-scheduler-admin',
		EBP_SCHEDULER_PLUGIN_URL . 'assets/css/admin.css',
		[],
		EBP_SCHEDULER_VERSION
	);

	wp_enqueue_script(
		'ebp-scheduler-admin',
		EBP_SCHEDULER_PLUGIN_URL . 'assets/js/admin.js',
		[ 'jquery' ],
		EBP_SCHEDULER_VERSION,
		true
	);
} );

// Shortcodes
add_shortcode( 'ebp-training-calendar', function( $atts ) {
	ob_start();
	include EBP_SCHEDULER_PLUGIN_DIR . 'templates/training-calendar.php';
	return ob_get_clean();
} );

add_shortcode( 'ebp-training-list', function( $atts ) {
	$args = shortcode_atts( [
		'per_page' => 6,
	], $atts );

	ob_start();
	include EBP_SCHEDULER_PLUGIN_DIR . 'templates/training-list.php';
	return ob_get_clean();
} );
