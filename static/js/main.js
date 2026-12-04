/**
 * EduTrack — Core Interactive Scripts
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Mobile Sidebar Toggle
  const toggleBtn = document.getElementById('mobileMenuToggle');
  const sidebar = document.getElementById('appSidebar');

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', function () {
      sidebar.classList.toggle('show');
    });

    // Close when clicking outside on small screens
    document.addEventListener('click', function (e) {
      if (window.innerWidth <= 992) {
        if (!sidebar.contains(e.target) && !toggleBtn.contains(e.target) && sidebar.classList.contains('show')) {
          sidebar.classList.remove('show');
        }
      }
    });
  }

  // 2. Auto-dismiss Alert Messages after 5 seconds
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(function (alert) {
    const closeBtn = alert.querySelector('.alert-close');
    if (closeBtn) {
      closeBtn.addEventListener('click', function () {
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 250);
      });
    }

    setTimeout(function () {
      alert.style.opacity = '0';
      alert.style.transition = 'opacity 0.3s ease';
      setTimeout(() => alert.remove(), 300);
    }, 5000);
  });

  // 3. Attendance Helper: Mark All Present / Mark All Absent
  const markAllPresentBtn = document.getElementById('markAllPresentBtn');
  const markAllAbsentBtn = document.getElementById('markAllAbsentBtn');

  if (markAllPresentBtn) {
    markAllPresentBtn.addEventListener('click', function () {
      const presentRadios = document.querySelectorAll('input[type="radio"][value="Present"]');
      presentRadios.forEach(radio => radio.checked = true);
    });
  }

  if (markAllAbsentBtn) {
    markAllAbsentBtn.addEventListener('click', function () {
      const absentRadios = document.querySelectorAll('input[type="radio"][value="Absent"]');
      absentRadios.forEach(radio => radio.checked = true);
    });
  }

  // 4. Client-side Live Table Filter
  const liveSearchInputs = document.querySelectorAll('[data-table-search]');
  liveSearchInputs.forEach(input => {
    const targetTableId = input.getAttribute('data-table-search');
    const targetTable = document.getElementById(targetTableId);
    if (!targetTable) return;

    input.addEventListener('keyup', function () {
      const term = input.value.toLowerCase().trim();
      const rows = targetTable.querySelectorAll('tbody tr');

      rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(term) ? '' : 'none';
      });
    });
  });
});
