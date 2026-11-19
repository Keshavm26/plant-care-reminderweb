// PlantCare Web Push Registration & Management
function urlBase64ToUint8Array(base64String) {
  const padding = '='.repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding)
    .replace(/\-/g, '+')
    .replace(/_/g, '/');

  const rawData = window.atob(base64);
  const outputArray = new Uint8Array(rawData.length);

  for (let i = 0; i < rawData.length; ++i) {
    outputArray[i] = rawData.charCodeAt(i);
  }
  return outputArray;
}

const PlantCarePush = {
  swRegistration: null,

  async init() {
    if ('serviceWorker' in navigator && 'PushManager' in window) {
      try {
        this.swRegistration = await navigator.serviceWorker.register('/static/service-worker.js');
        console.log('[PlantCare] Service Worker registered successfully.');
        this.updateUIStatus();
      } catch (err) {
        console.warn('[PlantCare] Service Worker registration failed:', err);
      }
    } else {
      console.warn('[PlantCare] Push messaging is not supported in this browser.');
    }
  },

  async updateUIStatus() {
    const badge = document.getElementById('pushStatusBadge');
    const enableBtn = document.getElementById('btnEnablePush');
    
    if (!('Notification' in window)) {
      if (badge) badge.innerHTML = '<span class="badge bg-secondary">Unsupported</span>';
      return;
    }

    if (Notification.permission === 'granted') {
      if (badge) badge.innerHTML = '<span class="badge bg-success">Active & Subscribed</span>';
      if (enableBtn) enableBtn.textContent = 'Notifications Enabled';
      if (enableBtn) enableBtn.disabled = true;
    } else if (Notification.permission === 'denied') {
      if (badge) badge.innerHTML = '<span class="badge bg-danger">Blocked by Browser</span>';
      if (enableBtn) enableBtn.textContent = 'Permission Blocked';
      if (enableBtn) enableBtn.disabled = true;
    } else {
      if (badge) badge.innerHTML = '<span class="badge bg-warning text-dark">Permission Needed</span>';
      if (enableBtn) enableBtn.textContent = 'Enable Notifications';
      if (enableBtn) enableBtn.disabled = false;
    }
  },

  async subscribeUser() {
    if (!this.swRegistration) {
      alert('Service Worker is not ready yet. Please refresh the page.');
      return;
    }

    try {
      // 1. Request permission
      const permission = await Notification.requestPermission();
      if (permission !== 'granted') {
        alert('Notification permission was not granted. Please enable it in browser site settings.');
        this.updateUIStatus();
        return;
      }

      // 2. Fetch VAPID public key
      const keyRes = await fetch('/api/push/public-key');
      const keyData = await keyRes.json();
      if (!keyData.publicKey) {
        alert('Server VAPID public key could not be loaded.');
        return;
      }

      const applicationServerKey = urlBase64ToUint8Array(keyData.publicKey);

      // 3. Subscribe with PushManager
      const subscription = await this.swRegistration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: applicationServerKey
      });

      // 4. Send subscription to Flask backend
      const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');
      const saveRes = await fetch('/api/push/subscribe', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken || ''
        },
        body: JSON.stringify(subscription)
      });

      const resJson = await saveRes.json();
      if (resJson.success) {
        alert('Device successfully registered for background push notifications!');
        this.updateUIStatus();
        window.location.reload();
      } else {
        alert('Could not save push subscription: ' + (resJson.error || 'Unknown error'));
      }
    } catch (err) {
      console.error('Failed to subscribe the user:', err);
      alert('Subscription failed: ' + err.message);
    }
  },

  async sendTestPush() {
    try {
      const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');
      const res = await fetch('/api/push/test', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken || ''
        }
      });
      const data = await res.json();
      if (data.success) {
        // Also play test sound if enabled
        if (window.botanicalAudio) {
          window.botanicalAudio.play('chime');
        }
        alert(data.message);
      } else {
        alert('Test notification failed: ' + data.error);
      }
    } catch (e) {
      alert('Error sending test notification: ' + e.message);
    }
  },

  async simulateDueReminder() {
    try {
      const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');
      const res = await fetch('/api/push/simulate-due', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken || ''
        }
      });
      const data = await res.json();
      if (data.success) {
        if (window.botanicalAudio) {
          window.botanicalAudio.play('chime');
        }
        alert(data.message);
        setTimeout(() => window.location.reload(), 1500);
      } else {
        alert('Simulation notice: ' + data.error);
      }
    } catch (e) {
      alert('Error: ' + e.message);
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  PlantCarePush.init();

  const enableBtn = document.getElementById('btnEnablePush');
  if (enableBtn) {
    enableBtn.addEventListener('click', () => PlantCarePush.subscribeUser());
  }

  const testPushBtn = document.getElementById('btnTestPush');
  if (testPushBtn) {
    testPushBtn.addEventListener('click', () => PlantCarePush.sendTestPush());
  }

  const simDueBtn = document.getElementById('btnSimulateDue');
  if (simDueBtn) {
    simDueBtn.addEventListener('click', () => PlantCarePush.simulateDueReminder());
  }
});
