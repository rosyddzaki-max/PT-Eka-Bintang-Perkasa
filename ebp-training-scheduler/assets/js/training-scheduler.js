/**
 * EBP Training Scheduler — tampilan publik.
 *
 * Tidak ada sistem login di sini. Hak akses pengelola mengikuti login
 * WordPress dan diperiksa di sisi server, jadi tidak ada kredensial
 * apa pun di file ini.
 */

(function () {
  'use strict';

  var MONTHS = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
    'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];
  var DOW = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'];

  var trainings = [];
  var cursor = new Date();
  var selectedKey = null;

  document.addEventListener('DOMContentLoaded', function () {
    initCatalogFilter();
    if (document.querySelector('.ebp-cal-grid')) {
      cursor.setDate(1);
      renderCalendar();
      bindNav();
      loadTrainings();
    }
  });

  /* ------------------------------------------------------------- utilitas */

  /** YYYY-MM-DD dari komponen tanggal lokal — toISOString() akan bergeser ke UTC. */
  function dateKey(date) {
    return date.getFullYear() + '-' +
      String(date.getMonth() + 1).padStart(2, '0') + '-' +
      String(date.getDate()).padStart(2, '0');
  }

  function parseKey(key) {
    var p = String(key).split('-');
    return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
  }

  function todayKey() {
    return dateKey(new Date());
  }

  function esc(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function longDate(key) {
    var d = parseKey(key);
    return DOW[d.getDay()] + ', ' + d.getDate() + ' ' + MONTHS[d.getMonth()] + ' ' + d.getFullYear();
  }

  function shortRange(training) {
    var s = parseKey(training.start_date);
    var out = s.getDate() + ' ' + MONTHS[s.getMonth()].slice(0, 3);
    if (training.end_date && training.end_date !== training.start_date) {
      var e = parseKey(training.end_date);
      out += '–' + e.getDate() + ' ' + MONTHS[e.getMonth()].slice(0, 3);
    }
    return out;
  }

  /* --------------------------------------------------- filter katalog */

  function initCatalogFilter() {
    var buttons = document.querySelectorAll('.ebp-filter');
    if (!buttons.length) return;

    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var cat = btn.dataset.cat;

        buttons.forEach(function (b) { b.classList.toggle('is-active', b === btn); });

        document.querySelectorAll('.ebp-course').forEach(function (card) {
          card.hidden = !(cat === 'all' || card.dataset.cat === cat);
        });
      });
    });
  }

  /* ------------------------------------------------------------ data */

  function loadTrainings() {
    if (typeof ebpScheduler === 'undefined') return;

    fetch(ebpScheduler.restUrl + '/trainings')
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (data) {
        trainings = Array.isArray(data) ? data.filter(function (t) { return t.start_date; }) : [];
        renderCalendar();
        renderUpcoming();
      })
      .catch(function (err) {
        console.error('EBP Scheduler: gagal memuat jadwal', err);
        showError();
      });
  }

  function showError() {
    var grid = document.querySelector('.ebp-cal-grid');
    if (!grid || document.querySelector('.ebp-error')) return;
    var box = document.createElement('div');
    box.className = 'ebp-error';
    box.textContent = 'Jadwal pelatihan gagal dimuat. Silakan muat ulang halaman.';
    grid.parentNode.insertBefore(box, grid);
  }

  function onDate(key) {
    return trainings.filter(function (t) {
      var end = t.end_date || t.start_date;
      return key >= t.start_date && key <= end;
    });
  }

  function statusOf(training) {
    if (training.status) return training.status;
    var end = training.end_date || training.start_date;
    if (end < todayKey()) return 'done';
    return Number(training.remaining) <= 0 ? 'full' : 'upcoming';
  }

  var DOT = { done: 'ebp-dot--done', full: 'ebp-dot--full', upcoming: 'ebp-dot--up' };

  /* -------------------------------------------------------- kalender */

  function bindNav() {
    document.querySelectorAll('.ebp-cal-nav').forEach(function (btn) {
      btn.addEventListener('click', function () {
        cursor.setDate(1);
        cursor.setMonth(cursor.getMonth() + Number(btn.dataset.move));
        renderCalendar();
      });
    });
  }

  function renderCalendar() {
    var grid = document.querySelector('.ebp-cal-grid');
    if (!grid) return;

    var year = cursor.getFullYear();
    var month = cursor.getMonth();

    var label = document.querySelector('.ebp-cal-label');
    if (label) label.textContent = MONTHS[month] + ' ' + year;

    grid.innerHTML = '';

    DOW.forEach(function (name) {
      var cell = document.createElement('div');
      cell.className = 'ebp-dow';
      cell.textContent = name;
      grid.appendChild(cell);
    });

    var first = new Date(year, month, 1);
    var walk = new Date(year, month, 1 - first.getDay());
    var today = todayKey();

    // 6 baris x 7 kolom menampung bulan terpanjang tanpa terpotong.
    for (var i = 0; i < 42; i++) {
      var key = dateKey(walk);
      var items = onDate(key);
      var cell = document.createElement('div');

      cell.className = 'ebp-day';
      if (walk.getMonth() !== month) cell.classList.add('ebp-day--out');
      if (key === today) cell.classList.add('ebp-day--today');
      if (key === selectedKey) cell.classList.add('ebp-day--sel');

      var dots = items.map(function (t) {
        return '<i class="ebp-dot ' + (DOT[statusOf(t)] || 'ebp-dot--up') + '"></i>';
      }).join('');

      cell.innerHTML = '<span class="ebp-day-num">' + walk.getDate() + '</span>' +
        '<span class="ebp-day-dots">' + dots + '</span>';

      if (items.length) {
        cell.classList.add('ebp-day--has');
        cell.dataset.key = key;
        cell.setAttribute('role', 'button');
        cell.setAttribute('tabindex', '0');
        cell.setAttribute('aria-label', longDate(key) + ' — ' + items.length + ' pelatihan');
        cell.addEventListener('click', openDay);
        cell.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            openDay.call(this);
          }
        });
      }

      grid.appendChild(cell);
      walk.setDate(walk.getDate() + 1);
    }
  }

  function openDay() {
    selectedKey = this.dataset.key;
    renderDetail(selectedKey, onDate(selectedKey));
    renderCalendar();
    var box = document.querySelector('.ebp-day-detail');
    if (box) box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  /* ---------------------------------------------------------- detail */

  function renderDetail(key, items) {
    var box = document.querySelector('.ebp-day-detail');
    if (!box) return;

    if (!items.length) {
      box.innerHTML = '';
      return;
    }

    var html = '<div class="ebp-dd-head">' +
      '<h3>' + esc(longDate(key)) + '</h3>' +
      '<button type="button" class="ebp-dd-close" aria-label="Tutup">&times;</button>' +
      '</div>';

    items.forEach(function (t) {
      var status = statusOf(t);
      var capacity = Number(t.capacity) || 0;
      var registered = Number(t.registered) || 0;
      var remaining = Number(t.remaining) || 0;
      var pct = capacity > 0 ? Math.min(100, (registered / capacity) * 100) : 0;

      var fill = 'ebp-quota-fill';
      if (status === 'full') fill += ' ebp-quota-fill--full';
      if (status === 'done') fill += ' ebp-quota-fill--done';

      var quotaText = status === 'done'
        ? 'Pelatihan sudah selesai'
        : (remaining <= 0
          ? 'Kuota penuh — ' + registered + '/' + capacity + ' peserta'
          : remaining + ' dari ' + capacity + ' kursi tersedia');

      var meta = [];
      if (t.cat_label) meta.push(esc(t.cat_label));
      if (t.duration) meta.push(esc(t.duration));
      if (t.level) meta.push(esc(t.level));
      meta.push(esc(shortRange(t)));

      html += '<div class="ebp-item">' +
        '<div class="ebp-item-top">' +
          '<h4>' + esc(t.title) + '</h4>' +
          (t.price_label ? '<span class="ebp-item-price">' + esc(t.price_label) + '</span>' : '') +
        '</div>' +
        '<div class="ebp-item-meta"><span>' + meta.join('</span><span>') + '</span></div>' +
        '<div class="ebp-quota">' +
          '<div class="ebp-quota-bar"><div class="' + fill + '" style="width:' + pct + '%"></div></div>' +
          '<span class="ebp-quota-text">' + esc(quotaText) + '</span>' +
        '</div>' +
        actions(t, status) +
        '</div>';
    });

    box.innerHTML = html;

    var close = box.querySelector('.ebp-dd-close');
    if (close) {
      close.addEventListener('click', function () {
        box.innerHTML = '';
        selectedKey = null;
        renderCalendar();
      });
    }
  }

  function actions(training, status) {
    if (status === 'done') {
      return '<div class="ebp-actions"><span class="ebp-btn ebp-btn--off">Sudah selesai</span></div>';
    }
    if (status === 'full') {
      var wa = training.whatsapp_link
        ? '<a class="ebp-btn ebp-btn--wa" href="' + encodeURI(training.whatsapp_link) +
          '" target="_blank" rel="noopener noreferrer">Tanya jadwal berikutnya</a>'
        : '';
      return '<div class="ebp-actions">' +
        '<span class="ebp-btn ebp-btn--off">Kuota penuh</span>' + wa + '</div>';
    }

    var buttons = '';
    if (training.gform) {
      buttons += '<a class="ebp-btn ebp-btn--primary" href="' + encodeURI(training.gform) +
        '" target="_blank" rel="noopener noreferrer">Daftar Sekarang</a>';
    }
    if (training.whatsapp_link) {
      buttons += '<a class="ebp-btn ebp-btn--wa" href="' + encodeURI(training.whatsapp_link) +
        '" target="_blank" rel="noopener noreferrer">Tanya via WhatsApp</a>';
    }
    if (!buttons) {
      buttons = '<span class="ebp-btn ebp-btn--off">Info pendaftaran menyusul</span>';
    }

    return '<div class="ebp-actions">' + buttons + '</div>';
  }

  /* ------------------------------------------------ jadwal terdekat */

  function renderUpcoming() {
    var list = document.querySelector('.ebp-upcoming-list');
    if (!list) return;

    var today = todayKey();
    var next = trainings
      .filter(function (t) { return (t.end_date || t.start_date) >= today; })
      .sort(function (a, b) { return a.start_date.localeCompare(b.start_date); })
      .slice(0, 5);

    if (!next.length) {
      list.innerHTML = '';
      return;
    }

    list.innerHTML = next.map(function (t) {
      var remaining = Number(t.remaining) || 0;
      var quota = statusOf(t) === 'full'
        ? 'Kuota penuh'
        : remaining + ' kursi tersisa';

      return '<div class="ebp-up-row">' +
        '<span class="ebp-up-date">' + esc(shortRange(t)) + '</span>' +
        '<span class="ebp-up-title">' + esc(t.title) + '</span>' +
        '<span class="ebp-up-price">' + esc(t.price_label || '') + '</span>' +
        '<span class="ebp-up-quota">' + esc(quota) + '</span>' +
        '</div>';
    }).join('');
  }
})();
