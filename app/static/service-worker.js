// PlantCare Service Worker - Background Web Push & PWA
const CACHE_NAME = 'plantcare-cache-v1';
const OFFLINE_URL = '/';

self.addEventListener('install', (event) => {
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cache) => {
          if (cache !== CACHE_NAME) {
            return caches.delete(cache);
          }
        })
      );
    }).then(() => self.clients.claim())
  );
});

// Background Push Notification Listener
self.addEventListener('push', (event) => {
  let data = {
    title: 'PlantCare – Botanical Reminder',
    body: 'Time to check on your plants and maintain their healthy growth!',
    icon: '/static/images/icons/icon-192.png',
    badge: '/static/images/icons/icon-72.png',
    url: '/dashboard'
  };

  if (event.data) {
    try {
      const parsed = event.data.json();
      data = Object.assign(data, parsed);
    } catch (e) {
      data.body = event.data.text();
    }
  }

  const notificationOptions = {
    body: data.body,
    icon: data.icon || '/static/images/icons/icon-192.png',
    badge: data.badge || '/static/images/icons/icon-72.png',
    vibrate: [150, 80, 150],
    data: {
      url: (data.data && data.data.url) || data.url || '/dashboard'
    },
    actions: [
      { action: 'open', title: 'Open PlantCare' },
      { action: 'close', title: 'Dismiss' }
    ]
  };

  event.waitUntil(
    self.registration.showNotification(data.title, notificationOptions)
  );
});

// Notification Click Handler - Navigates to the relevant task
self.addEventListener('notificationclick', (event) => {
  event.notification.close();

  if (event.action === 'close') {
    return;
  }

  const targetUrl = (event.notification.data && event.notification.data.url) || '/dashboard';

  event.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true }).then((windowClients) => {
      for (let client of windowClients) {
        if (client.url.includes(self.registration.scope) && 'focus' in client) {
          client.navigate(targetUrl);
          return client.focus();
        }
      }
      if (clients.openWindow) {
        return clients.openWindow(targetUrl);
      }
    })
  );
});
