<?php
/**
 * REST API untuk Training Scheduler
 */

class EBP_REST_API {

	public static function init() {
		add_action( 'rest_api_init', [ __CLASS__, 'register_routes' ] );
	}

	public static function register_routes() {
		register_rest_route( 'ebp-scheduler/v1', '/trainings', [
			'methods'             => 'GET',
			'callback'            => [ __CLASS__, 'get_trainings' ],
			'permission_callback' => '__return_true',
		] );

		register_rest_route( 'ebp-scheduler/v1', '/trainings/(?P<id>\d+)', [
			'methods'             => 'GET',
			'callback'            => [ __CLASS__, 'get_training' ],
			'permission_callback' => '__return_true',
		] );

		register_rest_route( 'ebp-scheduler/v1', '/trainings/register', [
			'methods'             => 'POST',
			'callback'            => [ __CLASS__, 'register_training' ],
			'permission_callback' => '__return_true',
		] );
	}

	public static function get_trainings( $request ) {
		$trainings = EBP_Training_Scheduler::get_trainings();
		$data      = [];

		foreach ( $trainings as $training ) {
			$meta = EBP_Training_Scheduler::get_training_meta( $training->ID );

			$data[] = [
				'id'       => $training->ID,
				'title'    => $training->post_title,
				'content'  => wp_trim_words( $training->post_content, 20 ),
				'price'    => $meta['price'],
				'capacity' => $meta['capacity'],
				'registered' => $meta['registered'],
				'remaining' => EBP_Training_Scheduler::get_remaining_quota( $training->ID ),
				'start_date' => $meta['start_date'],
				'end_date' => $meta['end_date'],
				'status' => $meta['status'],
				'whatsapp' => $meta['whatsapp_number'],
				'gform' => $meta['google_form_url'],
			];
		}

		return rest_ensure_response( $data );
	}

	public static function get_training( $request ) {
		$training_id = $request['id'];
		$training    = get_post( $training_id );

		if ( ! $training || $training->post_type !== 'training-schedule' ) {
			return new WP_Error( 'not_found', 'Training not found', [ 'status' => 404 ] );
		}

		$meta = EBP_Training_Scheduler::get_training_meta( $training_id );

		$data = [
			'id'       => $training->ID,
			'title'    => $training->post_title,
			'content'  => $training->post_content,
			'price'    => $meta['price'],
			'capacity' => $meta['capacity'],
			'registered' => $meta['registered'],
			'remaining' => EBP_Training_Scheduler::get_remaining_quota( $training_id ),
			'start_date' => $meta['start_date'],
			'end_date' => $meta['end_date'],
			'status' => $meta['status'],
			'whatsapp' => $meta['whatsapp_number'],
			'gform' => $meta['google_form_url'],
		];

		return rest_ensure_response( $data );
	}

	public static function register_training( $request ) {
		$body = $request->get_json_params();

		if ( ! isset( $body['training_id'] ) ) {
			return new WP_Error( 'invalid', 'Training ID required', [ 'status' => 400 ] );
		}

		$training_id = absint( $body['training_id'] );
		$training    = get_post( $training_id );

		if ( ! $training || $training->post_type !== 'training-schedule' ) {
			return new WP_Error( 'not_found', 'Training not found', [ 'status' => 404 ] );
		}

		$meta = EBP_Training_Scheduler::get_training_meta( $training_id );

		if ( $meta['registered'] >= $meta['capacity'] ) {
			return new WP_Error( 'full', 'Quota sudah penuh', [ 'status' => 400 ] );
		}

		if ( EBP_Training_Scheduler::increment_registered( $training_id ) ) {
			$updated_meta = EBP_Training_Scheduler::get_training_meta( $training_id );

			return rest_ensure_response( [
				'success' => true,
				'message' => 'Berhasil terdaftar',
				'registered' => $updated_meta['registered'],
				'remaining' => EBP_Training_Scheduler::get_remaining_quota( $training_id ),
				'whatsapp' => $meta['whatsapp_number'],
				'gform' => $meta['google_form_url'],
			] );
		}

		return new WP_Error( 'error', 'Gagal mendaftar', [ 'status' => 500 ] );
	}
}
