/**
 * EBP Training Scheduler - Frontend JavaScript
 */

(function() {
  'use strict';

  let currentMonth = new Date();
  let trainings = [];
  let adminMode = false;
  const ADMIN_STORAGE_KEY = 'ebp_admin_mode';

  // Initialize
  document.addEventListener('DOMContentLoaded', function() {
    loadTrainings();
    renderCalendar();
    checkAdminMode();
  });

  // Load trainings from REST API
  async function loadTrainings() {
    try {
      const response = await fetch(ebpScheduler.restUrl + '/trainings');
      trainings = await response.json();
      renderCalendar();
    } catch (error) {
      console.error('Error loading trainings:', error);
    }
  }

  // Render calendar
  function renderCalendar() {
    const year = currentMonth.getFullYear();
    const month = currentMonth.getMonth();
    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);
    const daysInMonth = lastDay.getDate();
    const startDate = new Date(firstDay);
    startDate.setDate(startDate.getDate() - firstDay.getDay());

    // Update month label
    const monthLabel = document.querySelector('.cal-month-label');
    if (monthLabel) {
      const monthName = firstDay.toLocaleDateString('id-ID', { month: 'long', year: 'numeric' });
      monthLabel.textContent = monthName;
    }

    // Render calendar grid
    const calendarGrid = document.querySelector('.calendar-grid');
    if (!calendarGrid) return;

    calendarGrid.innerHTML = '';

    // Day headers
    const dayNames = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'];
    dayNames.forEach(day => {
      const header = document.createElement('div');
      header.className = 'calendar-day-header';
      header.textContent = day;
      header.style.fontWeight = '600';
      header.style.textAlign = 'center';
      header.style.padding = '8px';
      header.style.color = 'var(--muted)';
      calendarGrid.appendChild(header);
    });

    // Calendar days
    const today = new Date();
    let currentDate = new Date(startDate);

    for (let i = 0; i < 42; i++) {
      const day = currentDate.getDate();
      const dayElement = document.createElement('div');
      dayElement.className = 'calendar-day';

      if (currentDate.getMonth() !== month) {
        dayElement.classList.add('other-month');
      }

      if (
        currentDate.getDate() === today.getDate() &&
        currentDate.getMonth() === today.getMonth() &&
        currentDate.getFullYear() === today.getFullYear()
      ) {
        dayElement.classList.add('today');
      }

      const dateStr = currentDate.toISOString().split('T')[0];
      const dayTrainings = trainings.filter(t => {
        const startDate = new Date(t.start_date);
        const endDate = new Date(t.end_date);
        return dateStr >= startDate.toISOString().split('T')[0] &&
               dateStr <= endDate.toISOString().split('T')[0];
      });

      if (dayTrainings.length > 0) {
        dayElement.classList.add('has-events');
      }

      dayElement.innerHTML = `
        <div class="day-number">${day}</div>
        ${dayTrainings.map(t => {
          const status = t.remaining === 0 ? 'red' : (new Date(t.end_date) < today ? 'green' : 'yellow');
          return `<div class="event-indicator ${status}"></div>`;
        }).join('')}
      `;

      dayElement.addEventListener('click', () => showDayDetail(dateStr, dayTrainings));

      calendarGrid.appendChild(dayElement);
      currentDate.setDate(currentDate.getDate() + 1);
    }
  }

  // Show day detail
  function showDayDetail(dateStr, dayTrainings) {
    const dayDetail = document.querySelector('.day-detail');
    if (!dayDetail) return;

    if (dayTrainings.length === 0) {
      dayDetail.classList.remove('active');
      return;
    }

    const date = new Date(dateStr);
    const dateText = date.toLocaleDateString('id-ID', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });

    let html = `
      <div class="day-detail-header">
        <h3>Pelatihan - ${dateText}</h3>
        <button class="day-detail-close" onclick="closeDayDetail()">×</button>
      </div>
    `;

    dayTrainings.forEach(training => {
      const isFull = training.remaining === 0;
      const isEnded = new Date(training.end_date) < new Date();

      html += `
        <div class="training-item">
          <h4>${training.title}</h4>
          <div class="training-item-meta">
            <span>📅 ${training.start_date} s/d ${training.end_date}</span>
            <span>👥 ${training.registered}/${training.capacity}</span>
          </div>
          ${training.price ? `<div class="training-item-price">Rp ${parseInt(training.price).toLocaleString('id-ID')}</div>` : ''}
          <div class="training-item-quota">
            <div class="quota-bar">
              <div class="quota-filled" style="width: ${(training.registered / training.capacity) * 100}%"></div>
            </div>
            <span class="quota-text">${training.remaining} / ${training.capacity} tersedia</span>
          </div>
          <div class="training-item-actions">
            ${training.gform ? `<a href="${training.gform}" target="_blank" class="btn-register btn-gform">📋 Google Form</a>` : ''}
            ${training.whatsapp ? `<a href="https://wa.me/${training.whatsapp.replace(/[^0-9]/g, '')}" target="_blank" class="btn-register btn-whatsapp">💬 WhatsApp</a>` : ''}
          </div>
        </div>
      `;
    });

    dayDetail.innerHTML = html;
    dayDetail.classList.add('active');
  }

  // Close day detail
  window.closeDayDetail = function() {
    const dayDetail = document.querySelector('.day-detail');
    if (dayDetail) {
      dayDetail.classList.remove('active');
    }
  };

  // Change month
  window.changeMonth = function(offset) {
    currentMonth.setMonth(currentMonth.getMonth() + offset);
    renderCalendar();
  };

  // Admin functions
  function checkAdminMode() {
    adminMode = localStorage.getItem(ADMIN_STORAGE_KEY) === 'true';
    updateAdminUI();
  }

  window.openLoginModal = function() {
    const modal = document.querySelector('.modal-overlay') || createLoginModal();
    modal.classList.add('active');
  };

  window.adminLogout = function() {
    localStorage.removeItem(ADMIN_STORAGE_KEY);
    adminMode = false;
    updateAdminUI();
  };

  window.handleAdminLogin = async function() {
    const username = document.getElementById('admin-username')?.value;
    const password = document.getElementById('admin-password')?.value;

    if (!username || !password) {
      alert('Masukkan username dan password');
      return;
    }

    // Simple demo authentication (in production, use proper auth)
    if (username === 'admin' && password === 'admin123') {
      localStorage.setItem(ADMIN_STORAGE_KEY, 'true');
      adminMode = true;
      updateAdminUI();
      document.querySelector('.modal-overlay')?.classList.remove('active');
    } else {
      alert('Username atau password salah');
    }
  };

  function updateAdminUI() {
    const badge = document.getElementById('admin-badge');
    const loginBtn = document.getElementById('admin-login-btn');
    const logoutBtn = document.getElementById('admin-logout-btn');
    const adminPanel = document.getElementById('admin-panel');

    if (badge) badge.style.display = adminMode ? 'inline-block' : 'none';
    if (loginBtn) loginBtn.style.display = adminMode ? 'none' : 'block';
    if (logoutBtn) logoutBtn.style.display = adminMode ? 'block' : 'none';
    if (adminPanel) adminPanel.style.display = adminMode ? 'block' : 'none';
  }

  function createLoginModal() {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
      <div class="modal">
        <h2>🔒 Admin Login</h2>
        <form onsubmit="return false;">
          <div class="form-group">
            <label>Username</label>
            <input type="text" id="admin-username" placeholder="Masukkan username">
          </div>
          <div class="form-group">
            <label>Password</label>
            <input type="password" id="admin-password" placeholder="Masukkan password">
          </div>
          <button type="button" class="btn-submit" onclick="handleAdminLogin()">Login</button>
        </form>
      </div>
    `;
    document.body.appendChild(overlay);
    return overlay;
  }

  // Export for testing
  window.ebpTrainingScheduler = {
    loadTrainings,
    renderCalendar,
    currentMonth,
    trainings
  };
})();
