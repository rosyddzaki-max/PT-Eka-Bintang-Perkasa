/**
 * EBP Training Scheduler - Admin JavaScript
 */

(function() {
  'use strict';

  document.addEventListener('DOMContentLoaded', function() {
    // Auto-fill capacity calculation
    const capacityField = document.getElementById('capacity');
    const registeredField = document.querySelector('input[name="registered"]');

    if (capacityField) {
      capacityField.addEventListener('change', function() {
        calculateRemaining();
      });
    }
  });

  function calculateRemaining() {
    const capacity = parseInt(document.getElementById('capacity')?.value) || 0;
    const registered = parseInt(document.getElementById('registered')?.value) || 0;
    const remaining = Math.max(0, capacity - registered);

    const remainingDisplay = document.querySelector('.remaining-quota');
    if (remainingDisplay) {
      remainingDisplay.textContent = `${remaining} / ${capacity} tersedia`;
    }
  }

  window.calculateRemaining = calculateRemaining;
})();
