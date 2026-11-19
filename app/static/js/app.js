// PlantCare Global Application Scripts
document.addEventListener('DOMContentLoaded', () => {
  // Mobile drawer toggle
  const mobileToggle = document.getElementById('mobileNavToggle');
  const sidebar = document.querySelector('.sidebar');
  if (mobileToggle && sidebar) {
    mobileToggle.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });

    // Close when clicking outside on mobile
    document.addEventListener('click', (e) => {
      if (sidebar.classList.contains('open') && !sidebar.contains(e.target) && !mobileToggle.contains(e.target)) {
        sidebar.classList.remove('open');
      }
    });
  }

  // Periodic notification check for live badge update
  function checkUnreadNotifications() {
    fetch('/api/notifications/unread-count')
      .then(res => res.json())
      .then(data => {
        const badge = document.querySelector('.notif-badge-dot');
        const badgeText = document.querySelector('.badge-unread');
        if (data.unread_count > 0) {
          if (badge) badge.style.display = 'block';
          if (badgeText) {
            badgeText.textContent = data.unread_count;
            badgeText.style.display = 'inline-block';
          }
        } else {
          if (badge) badge.style.display = 'none';
          if (badgeText) badgeText.style.display = 'none';
        }
      })
      .catch(() => {});
  }
  setInterval(checkUnreadNotifications, 30000);

  // Sound Test Button
  const testSoundBtns = document.querySelectorAll('.btn-test-sound');
  testSoundBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const soundSelect = document.getElementById('sound_choice');
      const sound = soundSelect ? soundSelect.value : (btn.dataset.sound || 'chime');
      if (window.botanicalAudio) {
        window.botanicalAudio.play(sound);
      }
    });
  });

  // Generic File Upload Image Preview
  const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
  imageInputs.forEach(input => {
    input.addEventListener('change', (e) => {
      const file = e.target.files[0];
      const previewContainer = document.querySelector(`[data-preview-for="${e.target.id || e.target.name}"]`);
      if (file && previewContainer) {
        const reader = new FileReader();
        reader.onload = (re) => {
          previewContainer.src = re.target.result;
          previewContainer.style.display = 'block';
        };
        reader.readAsDataURL(file);
      }
    });
  });
});
