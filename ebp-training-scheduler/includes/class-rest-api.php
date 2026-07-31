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

		// Jumlah pendaftar hanya boleh diubah oleh user yang punya hak edit di WordPress.
		// Pendaftaran peserta sendiri lewat Google Form / WhatsApp, bukan endpoint ini,
		// supaya angka kuota tidak bisa dinaikkan sembarang orang dari luar.
		register_rest_route( 'ebp-scheduler/v1', '/trainings/(?P<id>\d+)/registered', [
			'methods'             => 'POST',
			'callback'            => [ __CLASS__, 'update_registered_count' ],
			'permission_callback' => function( $request ) {
				return current_user_can( 'edit_post', (int) $request['id'] );
			},
			'args'                => [
				'registered' => [
					'required'          => true,
					'validate_callback' => function( $value ) {
						return is_numeric( $value ) && (int) $value >= 0;
					},
				],
			],
		] );
	}

	public static function get_trainings( $request ) {
		$trainings = EBP_Training_Scheduler::get_trainings();
		$data      = [];

		foreach ( $trainings as $training ) {
			$meta = EBP_Training_Scheduler::get_training_meta( $training->ID );

			$data[] = [
				'id'            => $training->ID,
				'title'         => $training->post_title,
				'content'       => wp_trim_words( wp_strip_all_tags( $training->post_content ), 20 ),
				'price'         => $meta['price'],
				'capacity'      => (int) $meta['capacity'],
				'registered'    => (int) $meta['registered'],
				'remaining'     => EBP_Training_Scheduler::get_remaining_quota( $training->ID ),
				'start_date'    => $meta['start_date'],
				'end_date'      => $meta['end_date'],
				'status'        => $meta['status'],
				'gform'         => $meta['google_form_url'],
				'whatsapp_link' => EBP_Training_Scheduler::get_whatsapp_link(
					$meta['whatsapp_number'],
					$training->post_title
				),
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
			'id'            => $training->ID,
			'title'         => $training->post_title,
			'content'       => apply_filters( 'the_content', $training->post_content ),
			'price'         => $meta['price'],
			'capacity'      => (int) $meta['capacity'],
			'registered'    => (int) $meta['registered'],
			'remaining'     => EBP_Training_Scheduler::get_remaining_quota( $training_id ),
			'start_date'    => $meta['start_date'],
			'end_date'      => $meta['end_date'],
			'status'        => $meta['status'],
			'gform'         => $meta['google_form_url'],
			'whatsapp_link' => EBP_Training_Scheduler::get_whatsapp_link(
				$meta['whatsapp_number'],
				$training->post_title
			),
		];

		return rest_ensure_response( $data );
	}

	/**
	 * Set jumlah pendaftar untuk sebuah pelatihan (khusus admin/editor).
	 */
	public static function update_registered_count( $request ) {
		$training_id = (int) $request['id'];
		$training    = get_post( $training_id );

		if ( ! $training || 'training-schedule' !== $training->post_type ) {
			return new WP_Error( 'not_found', 'Pelatihan tidak ditemukan', [ 'status' => 404 ] );
		}

		$registered = (int) $request['registered'];
		$capacity   = (int) get_post_meta( $training_id, '_training_capacity', true );

		if ( $capacity > 0 && $registered > $capacity ) {
			return new WP_Error(
				'over_capacity',
				sprintf( 'Jumlah pendaftar (%d) melebihi kapasitas (%d)', $registered, $capacity ),
				[ 'status' => 400 ]
			);
		}

		EBP_Training_Scheduler::update_training_meta( $training_id, [ 'registered' => $registered ] );

		return rest_ensure_response( [
			'success'    => true,
			'registered' => $registered,
			'remaining'  => EBP_Training_Scheduler::get_remaining_quota( $training_id ),
		] );
	}
}
