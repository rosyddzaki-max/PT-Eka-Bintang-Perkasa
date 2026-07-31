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

		$this->add_control(
			'show_admin_panel',
			[
				'label'   => 'Show Admin Panel',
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

		?>
		<div class="ebp-training-calendar-wrapper">
			<?php if ( $settings['show_legend'] === 'yes' ) : ?>
				<div class="legend">
					<div class="legend-item">
						<div class="legend-dot green"></div>
						<span>Selesai</span>
					</div>
					<div class="legend-item">
						<div class="legend-dot yellow"></div>
						<span>Terjadwal</span>
					</div>
					<div class="legend-item">
						<div class="legend-dot red"></div>
						<span>Kuota Penuh</span>
					</div>
				</div>
			<?php endif; ?>

			<div class="schedule-toolbar">
				<div class="cal-nav">
					<button class="btn-prev" onclick="changeMonth(-1)">‹</button>
					<span class="cal-month-label"></span>
					<button class="btn-next" onclick="changeMonth(1)">›</button>
				</div>
			</div>

			<div class="calendar-grid"></div>
			<div class="day-detail"></div>

			<?php if ( $settings['show_admin_panel'] === 'yes' ) : ?>
				<div class="admin-bar">
					<span class="admin-badge" style="display:none">🟢 Mode Admin Aktif</span>
					<button class="btn-admin" onclick="openLoginModal()">🔒 Admin Login</button>
				</div>
				<div class="admin-panel" style="display:none">
					<h3>🛠️ Panel Admin — Input & Revisi Jadwal Pelatihan</h3>
					<div class="admin-form">
						<!-- Form admin akan dirender oleh JavaScript -->
					</div>
				</div>
			<?php endif; ?>
		</div>
		<?php
	}
}
