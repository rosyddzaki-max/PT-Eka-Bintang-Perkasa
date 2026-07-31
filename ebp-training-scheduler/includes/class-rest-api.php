<?php
/**
 * REST API untuk katalog & jadwal pelatihan.
 */

class EBP_REST_API {

	const NS = 'ebp-scheduler/v1';

	public static function init() {
		add_action( 'rest_api_init', [ __CLASS__, 'register_routes' ] );
	}

	public static function register_routes() {
		register_rest_route( self::NS, '/courses', [
			'methods'             => 'GET',
			'callback'            => [ __CLASS__, 'get_courses' ],
			'permission_callback' => '__return_true',
		] );

		register_rest_route( self::NS, '/trainings', [
			'methods'             => 'GET',
			'callback'            => [ __CLASS__, 'get_trainings' ],
			'permission_callback' => '__return_true',
		] );

		register_rest_route( self::NS, '/trainings/(?P<id>\d+)', [
			'methods'             => 'GET',
			'callback'            => [ __CLASS__, 'get_training' ],
			'permission_callback' => '__return_true',
		] );

		// Jumlah pendaftar hanya boleh diubah oleh user yang punya hak edit di WordPress.
		// Pendaftaran peserta sendiri lewat Google Form / WhatsApp, bukan endpoint ini,
		// supaya angka kuota tidak bisa dinaikkan sembarang orang dari luar.
		register_rest_route( self::NS, '/trainings/(?P<id>\d+)/registered', [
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

	public static function get_courses( $request ) {
		$data = [];

		foreach ( EBP_Courses::get_courses() as $course ) {
			$m = EBP_Courses::get_meta( $course->ID );

			$data[] = [
				'id'          => $course->ID,
				'title'       => $course->post_title,
				'description' => wp_strip_all_tags( $course->post_content ),
				'price'       => (int) $m['price'],
				'price_label' => EBP_Courses::format_price( $m['price'] ),
				'duration'    => $m['duration'],
				'level'       => $m['level'],
				'category'    => $m['category'],
				'cat_label'   => $m['cat_label'],
				'badge'       => $m['badge'],
			];
		}

		return rest_ensure_response( [
			'categories' => EBP_Courses::categories(),
			'courses'    => $data,
		] );
	}

	private static function shape( $training ) {
		$meta  = EBP_Training_Scheduler::get_training_meta( $training->ID );
		$title = EBP_Training_Scheduler::get_display_title( $training );

		return [
			'id'            => $training->ID,
			'title'         => $title,
			'course_id'     => $meta['course_id'],
			'category'      => $meta['category'],
			'cat_label'     => $meta['cat_label'],
			'duration'      => $meta['duration'],
			'level'         => $meta['level'],
			'price'         => (int) $meta['price'],
			'price_label'   => EBP_Courses::format_price( $meta['price'] ),
			'capacity'      => (int) $meta['capacity'],
			'registered'    => (int) $meta['registered'],
			'remaining'     => EBP_Training_Scheduler::get_remaining_quota( $training->ID ),
			'start_date'    => $meta['start_date'],
			'end_date'      => $meta['end_date'] ?: $meta['start_date'],
			'status'        => EBP_Training_Scheduler::compute_status( $training->ID ),
			'gform'         => $meta['google_form_url'],
			'whatsapp_link' => EBP_Training_Scheduler::get_whatsapp_link( $meta['whatsapp_number'], $title ),
		];
	}

	public static function get_trainings( $request ) {
		$data = [];
		foreach ( EBP_Training_Scheduler::get_trainings() as $training ) {
			$data[] = self::shape( $training );
		}
		return rest_ensure_response( $data );
	}

	public static function get_training( $request ) {
		$training = get_post( (int) $request['id'] );

		if ( ! $training || EBP_Training_Scheduler::POST_TYPE !== $training->post_type ) {
			return new WP_Error( 'not_found', 'Jadwal tidak ditemukan', [ 'status' => 404 ] );
		}

		$data            = self::shape( $training );
		$data['content'] = apply_filters( 'the_content', $training->post_content );

		return rest_ensure_response( $data );
	}

	/**
	 * Set jumlah pendaftar untuk sebuah jadwal (khusus admin/editor).
	 */
	public static function update_registered_count( $request ) {
		$training_id = (int) $request['id'];
		$training    = get_post( $training_id );

		if ( ! $training || EBP_Training_Scheduler::POST_TYPE !== $training->post_type ) {
			return new WP_Error( 'not_found', 'Jadwal tidak ditemukan', [ 'status' => 404 ] );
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
		update_post_meta( $training_id, '_training_status',
			EBP_Training_Scheduler::compute_status( $training_id ) );

		return rest_ensure_response( [
			'success'    => true,
			'registered' => $registered,
			'remaining'  => EBP_Training_Scheduler::get_remaining_quota( $training_id ),
			'status'     => EBP_Training_Scheduler::compute_status( $training_id ),
		] );
	}
}
