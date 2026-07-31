/**
 * EBP Training Scheduler - Frontend JavaScript
 *
 * Catatan: plugin ini tidak punya sistem login sendiri. Hak akses admin
 * sepenuhnya mengikuti login WordPress (dicek di sisi server lewat
 * current_user_can), jadi tidak ada password yang disimpan di file ini.
 */

(function() {
  'use strict';

  var currentMonth = new Date();
  var trainings = [];

  var MONTH_NAMES = [
    'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
    'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'
  ];
  var DAY_NAMES = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'];

  document.addEventListener('DOMContentLoaded', function() {
    if (!document.querySelector('.calendar-grid')) {
      return;
    }
    renderCalendar();
    loadTrainings();
  });

  /** Format tanggal lokal sebagai YYYY-MM-DD (hindari toISOString yang bergeser karena UTC). */
  function toDateKey(date) {
    var m = String(date.getMonth() + 1).padStart(2, '0');
    var d = String(date.getDate()).padStart(2, '0');
    return date.getFullYear() + '-' + m + '-' + d;
  }

  function formatRupiah(value) {
    var number = parseInt(value, 10);
    if (isNaN(number)) {
      return '';
    }
    return 'Rp ' + number.toLocaleString('id-ID');
  }

  function escapeHtml(text) {
    var div = document.createElement('div');
    div.textContent = text == null ? '' : String(text);
    return div.innerHTML;
  }

  async function loadTrainings() {
    try {
      var response = await fetch(ebpScheduler.restUrl + '/trainings');
      if (!response.ok) {
        throw new Error('HTTP ' + response.status);
      }
      trainings = await response.json();
      renderCalendar();
    } catch (error) {
      console.error('EBP Scheduler: gagal memuat jadwal pelatihan', error);
      var grid = document.querySelector('.calendar-grid');
      if (grid && !trainings.length) {
        var notice = document.querySelector('.ebp-load-error');
        if (!notice) {
          notice = document.createElement('div');
          notice.className = 'ebp-load-error';
          notice.textContent = 'Jadwal pelatihan gagal dimuat. Silakan muat ulang halaman.';
          grid.parentNode.insertBefore(notice, grid);
        }
      }
    }
  }

  /** Pelatihan yang aktif pada tanggal tertentu (inklusif start s/d end). */
  function trainingsOnDate(dateKey) {
    return trainings.filter(function(t) {
      if (!t.start_date) {
        return false;
      }
      var end = t.end_date || t.start_date;
      return dateKey >= t.start_date && dateKey <= end;
    });
  }

  /** green = sudah selesai, red = kuota penuh, yellow = masih terjadwal. */
  function trainingStatus(training) {
    var todayKey = toDateKey(new Date());
    var end = training.end_date || training.start_date;

    if (end && end < todayKey) {
      return 'green';
    }
    if (Number(training.remaining) <= 0) {
      return 'red';
    }
    return 'yellow';
  }

  function renderCalendar() {
    var calendarGrid = document.querySelector('.calendar-grid');
    if (!calendarGrid) {
      return;
    }

    var year = currentMonth.getFullYear();
    var month = currentMonth.getMonth();
    var firstDay = new Date(year, month, 1);

    var monthLabel = document.querySelector('.cal-month-label');
    if (monthLabel) {
      monthLabel.textContent = MONTH_NAMES[month] + ' ' + year;
    }

    calendarGrid.innerHTML = '';

    DAY_NAMES.forEach(function(day) {
      var header = document.createElement('div');
      header.className = 'calendar-day-header';
      header.textContent = day;
      calendarGrid.appendChild(header);
    });

    var cursor = new Date(year, month, 1 - firstDay.getDay());
    var todayKey = toDateKey(new Date());

    for (var i = 0; i < 42; i++) {
      var dateKey = toDateKey(cursor);
      var dayTrainings = trainingsOnDate(dateKey);

      var dayElement = document.createElement('div');
      dayElement.className = 'calendar-day';

      if (cursor.getMonth() !== month) {
        dayElement.classList.add('other-month');
      }
      if (dateKey === todayKey) {
        dayElement.classList.add('today');
      }
      if (dayTrainings.length) {
        dayElement.classList.add('has-events');
      }

      var indicators = dayTrainings.map(function(t) {
        return '<div class="event-indicator ' + trainingStatus(t) + '"></div>';
      }).join('');

      dayElement.innerHTML =
        '<div class="day-number">' + cursor.getDate() + '</div>' +
        '<div class="event-indicators">' + indicators + '</div>';

      if (dayTrainings.length) {
        dayElement.setAttribute('role', 'button');
        dayElement.setAttribute('tabindex', '0');
        dayElement.dataset.date = dateKey;
        dayElement.addEventListener('click', onDayActivate);
        dayElement.addEventListener('keydown', function(event) {
          if (event.key === 'Enter' || event.key === ' ') {
            event.preventDefault();
            onDayActivate.call(this, event);
          }
        });
      }

      calendarGrid.appendChild(dayElement);
      cursor.setDate(cursor.getDate() + 1);
    }
  }

  function onDayActivate() {
    var dateKey = this.dataset.date;
    showDayDetail(dateKey, trainingsOnDate(dateKey));
  }

  function showDayDetail(dateKey, dayTrainings) {
    var dayDetail = document.querySelector('.day-detail');
    if (!dayDetail) {
      return;
    }

    if (!dayTrainings.length) {
      dayDetail.classList.remove('active');
      return;
    }

    var parts = dateKey.split('-');
    var date = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    var dateText = date.toLocaleDateString('id-ID', {
      weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
    });

    var html =
      '<div class="day-detail-header">' +
        '<h3>Pelatihan — ' + escapeHtml(dateText) + '</h3>' +
        '<button type="button" class="day-detail-close" aria-label="Tutup">&times;</button>' +
      '</div>';

    dayTrainings.forEach(function(training) {
      var capacity = Number(training.capacity) || 0;
      var registered = Number(training.registered) || 0;
      var remaining = Number(training.remaining) || 0;
      var progress = capacity > 0 ? (registered / capacity) * 100 : 0;
      var isFull = remaining <= 0;
      var price = formatRupiah(training.price);

      html +=
        '<div class="training-item">' +
          '<h4>' + escapeHtml(training.title) + '</h4>' +
          '<div class="training-item-meta">' +
            '<span>📅 ' + escapeHtml(training.start_date) +
              (training.end_date && training.end_date !== training.start_date
                ? ' s/d ' + escapeHtml(training.end_date) : '') +
            '</span>' +
            '<span>👥 ' + registered + '/' + capacity + '</span>' +
          '</div>' +
          (price ? '<div class="training-item-price">' + price + '</div>' : '') +
          '<div class="training-item-quota">' +
            '<div class="quota-bar"><div class="quota-filled" style="width:' + progress + '%"></div></div>' +
            '<span class="quota-text">' +
              (isFull ? 'Kuota penuh' : remaining + ' dari ' + capacity + ' kursi tersedia') +
            '</span>' +
          '</div>' +
          renderActions(training, isFull) +
        '</div>';
    });

    dayDetail.innerHTML = html;
    dayDetail.classList.add('active');

    var closeBtn = dayDetail.querySelector('.day-detail-close');
    if (closeBtn) {
      closeBtn.addEventListener('click', function() {
        dayDetail.classList.remove('active');
      });
    }
  }

  function renderActions(training, isFull) {
    if (isFull) {
      return '<div class="training-item-actions">' +
        '<span class="btn-register btn-disabled">Kuota penuh</span>' +
        '</div>';
    }

    var buttons = '';

    if (training.gform) {
      buttons += '<a href="' + encodeURI(training.gform) + '" target="_blank" rel="noopener noreferrer" ' +
        'class="btn-register btn-gform">📋 Daftar via Google Form</a>';
    }
    if (training.whatsapp_link) {
      buttons += '<a href="' + encodeURI(training.whatsapp_link) + '" target="_blank" rel="noopener noreferrer" ' +
        'class="btn-register btn-whatsapp">💬 Tanya via WhatsApp</a>';
    }

    if (!buttons) {
      return '<div class="training-item-actions">' +
        '<span class="btn-register btn-disabled">Info pendaftaran menyusul</span>' +
        '</div>';
    }

    return '<div class="training-item-actions">' + buttons + '</div>';
  }

  window.changeMonth = function(offset) {
    currentMonth.setDate(1);
    currentMonth.setMonth(currentMonth.getMonth() + offset);
    renderCalendar();
  };
})();
