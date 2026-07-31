<?php
/**
 * Widget Elementor untuk EBP Training Scheduler.
 *
 * Setiap widget merender output yang sama dengan shortcode-nya, supaya markup
 * hanya punya satu sumber kebenaran.
 *
 * Kelas widget dideklarasikan di dalam ebp_scheduler_define_widgets(), bukan di
 * tingkat file. Alasannya: induknya (\Elementor\Widget_Base) belum tersedia
 * saat plugin dimuat, jadi deklarasi di tingkat file akan gagal — sementara
 * saat hook elementor/widgets/register berjalan, Elementor sudah siap.
 * Fungsi biasa dipakai karena PHP melarang deklarasi kelas bersarang di dalam
 * method sebuah kelas.
 */

class EBP_Elementor_Widget {

	public static function init() {
		add_action( 'elementor/widgets/register', [ __CLASS__, 'register_widgets' ] );
	}

	public static function register_widgets( $widgets_manager ) {
		if ( ! class_exists( '\Elementor\Widget_Base' ) ) {
			return;
		}

		ebp_scheduler_define_widgets();

		$widgets_manager->register( new EBP_Widget_Page() );
		$widgets_manager->register( new EBP_Widget_Catalog() );
		$widgets_manager->register( new EBP_Widget_Calendar() );
		$widgets_manager->register( new EBP_Widget_List() );
	}
}

function ebp_scheduler_define_widgets() {
	if ( class_exists( 'EBP_Widget_Page' ) ) {
		return;
	}

	abstract class EBP_Widget_Base extends \Elementor\Widget_Base {

		/** Nama view yang dipakai ebp_scheduler_render(). */
		abstract protected function view();

		public function get_categories() {
			return [ 'general' ];
		}

		public function get_keywords() {
			return [ 'ebp', 'pelatihan', 'training', 'jadwal', 'harga', 'schedule' ];
		}

		protected function render() {
			echo ebp_scheduler_render( $this->view() );
		}
	}

	class EBP_Widget_Page extends EBP_Widget_Base {
		protected function view()   { return 'page'; }
		public function get_name()  { return 'ebp-training-page'; }
		public function get_title() { return 'EBP Halaman Pelatihan'; }
		public function get_icon()  { return 'eicon-single-page'; }
	}

	class EBP_Widget_Catalog extends EBP_Widget_Base {
		protected function view()   { return 'catalog'; }
		public function get_name()  { return 'ebp-training-catalog'; }
		public function get_title() { return 'EBP Katalog & Harga'; }
		public function get_icon()  { return 'eicon-price-list'; }
	}

	class EBP_Widget_Calendar extends EBP_Widget_Base {
		protected function view()   { return 'calendar'; }
		public function get_name()  { return 'ebp-training-calendar'; }
		public function get_title() { return 'EBP Kalender Jadwal'; }
		public function get_icon()  { return 'eicon-calendar'; }
	}

	class EBP_Widget_List extends EBP_Widget_Base {
		protected function view()   { return 'list'; }
		public function get_name()  { return 'ebp-training-list'; }
		public function get_title() { return 'EBP Jadwal (Kartu)'; }
		public function get_icon()  { return 'eicon-posts-grid'; }
	}
}
