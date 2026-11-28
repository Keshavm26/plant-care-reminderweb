# PlantCare – Complete Plant Care Reminder & Management Web Application

> *"Your plants, your care, their happy growth."*

[![Live Demo](https://img.shields.io/badge/Live%20Demo-plant--care--reminderweb.onrender.com-2E7D32?style=for-the-badge&logo=render)](https://plant-care-reminderweb.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.10%2B-174C35?style=flat&logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-123D2B?style=flat&logo=flask)](https://flask.palletsprojects.com/)
[![PWA](https://img.shields.io/badge/PWA-Ready-2E7D32?style=flat)](https://web.dev/progressive-web-apps/)
[![WebPush](https://img.shields.io/badge/Web%20Push-VAPID-A8BFA3?style=flat)](https://www.w3.org/TR/push-api/)

🌿 **Live Web Application URL**: [https://plant-care-reminderweb.onrender.com](https://plant-care-reminderweb.onrender.com)
🔑 **Demo Credentials**: `demo@plantcare.com` / `password123`


PlantCare is a full-stack, production-grade botanical management and reminder web application developed for college community presentations and real-world gardening. It allows gardeners, students, and plant enthusiasts to maintain flourishing indoor and outdoor flora through scheduled watering, nutrient management, interactive care calendars, growth tracking, audio alerts, Google Gemini-powered disease diagnostics, and background Web Push notifications that trigger even when the browser tab is closed.

---

## 🌿 Core Features

1. **User Authentication & Session Security**:
   - Secure registration, login, logout, password hashing (`Werkzeug`), session management (`Flask-Login`), and development token reset workflows.
   - Strict user ownership isolation: users only see and manage their own botanical records.

2. **Personalized Dashboard**:
   - Real-time statistics: Total Plants, Needs Water, Upcoming Tasks (7 days), Healthy Plants.
   - "Today's Care Tasks" with one-click "Mark Done" action.
   - My Plants gallery preview, upcoming care schedule, and chronological care timeline.
   - Comprehensive empty states guiding the user to register plants.

3. **Plant Management (CRUD)**:
   - Detailed registration: name, category, species, photograph upload with instant preview, planting date, indoor/outdoor location, sunlight requirements, soil type, and notes.
   - Dynamic watering intervals: every day, every 2, 3, 5, 7, 10, 14 days, or custom interval.
   - Automatic generation of recurring `WateringSchedule` and `FertilizerSchedule` records.

4. **Botanical Library**:
   - Searchable, categorized repository (Indoor, Outdoor, Flowering, Medicinal, Succulents, Vegetables).
   - Pre-seeded with common plants: Tulsi, Rose, Aloe Vera, Money Plant, Snake Plant, Monstera Deliciosa, Peace Lily, Hibiscus.
   - One-click "Adopt to My Plants" modal that pre-populates optimal watering and fertilizing cadences.

5. **Automatic Watering & Fertilizer Reminders**:
   - Segmented into **Overdue**, **Due Today**, **Upcoming**, and **Completed**.
   - One-click actions: "Mark as Watered", "Mark as Fertilized", "Snooze Reminder" (1 to 3 days), and "Adjust Frequency".
   - Seamlessly updates next due dates and registers verified entries in the Care Activity history.

6. **Interactive Care Calendar**:
   - Powered by FullCalendar.
   - Visual color-coded events for Watering (Forest Green), Fertilizer (Leaf Green), and Completed activities (Sage Green).
   - Interactive modals showing task specifics and quick action buttons.

7. **In-App Notification Centre**:
   - Stores notifications for watering due, fertilizer due, overdue tasks, health reports, and growth logs.
   - Real-time unread badge counter in top navigation and desktop sidebar.
   - Filter by type, mark single/all as read, delete alerts.

8. **Background Web Push Notifications (Closed-Tab Operation)**:
   - Native Service Worker (`service-worker.js`) and Web App Manifest (`manifest.json`).
   - Web Push API with VAPID cryptographic authentication (`pywebpush`).
   - APScheduler background worker continuously checking due dates and dispatching push notifications.
   - Notifications reach the user's OS even when the website is closed.
   - Multi-device support with device removal and "Send Test Push" diagnostic button.

9. **Botanical Audio Alert Sounds**:
   - Synthesized using the HTML5 Web Audio API (zero external sound file latency or broken links).
   - Three pleasant, non-intrusive sound choices: *Gentle Botanical Chime* (F5-A5-C6), *Deep Forest Bell*, and *Morning Breeze*.
   - Settings toggle to enable/disable sound, select tone, and preview sound.

10. **AI Plant Health Checker (Google Gemini + Search Grounding)**:
    - Upload a photo of an affected plant or leaf.
    - Diagnoses possible disease, confidence level, visible symptoms, causes, organic treatments, and prevention tips.
    - Integrated with Google Gemini Vision API (`gemini-1.5-flash`).
    - Intelligent botanical fallback engine when offline or no API key is set (clearly labeled as Demo/Offline analysis).
    - Google Search integration with verified university extension and botanical citations (RHS, UC Davis, UF IFAS, Missouri Botanical Garden).

11. **Smart Watering Decision Engine**:
    - Interactive wizard that guides the user to perform a manual soil finger test (Dry, Slightly Moist, Wet).
    - Combines soil condition, plant species, and elapsed days since last watering to output safe advice: *"Water may be needed"*, *"Wait and check later"*, or *"Avoid watering now"*.

12. **Plant Growth & Milestone Tracker**:
    - Log growth records with date, photograph, plant height in cm, and condition (*Excellent*, *Good*, *Average*, *Poor*).
    - Side-by-side photographic comparison: initial planting photo vs latest growth photo.
    - Dynamic Chart.js line graph mapping height trajectory over time.

13. **College Presentation Demo Mode**:
    - Pre-seeded with test user (`demo@plantcare.com` / `password123`) and 4 sample plants.
    - "Simulate Due Reminder" button to instantly trigger a reminder without waiting days.
    - "Test Web Push" button to test browser notification delivery on the spot.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.10+, Flask 3.x, Flask-SQLAlchemy, Flask-Login, Flask-WTF, WTForms, APScheduler, pywebpush, Cryptography, Pillow.
- **Frontend**: HTML5, CSS3, Vanilla JavaScript, Jinja2, Bootstrap 5, FullCalendar 6, Chart.js, Lucide & Bootstrap Icons.
- **Database**: SQLite (default local development and college demo), ready for PostgreSQL.
- **PWA**: Web App Manifest, Service Worker, Push API, Notifications API, Web Audio API.
- **AI & Search**: Google Gemini API (`google-generativeai`), Google Custom Search API.

---

## 📁 Project File Structure

```
plantcare/
├── app/
│   ├── __init__.py                # App factory, blueprints registration, context processors
│   ├── extensions.py              # db, login_manager, csrf, scheduler instances
│   ├── models.py                  # 13 SQLAlchemy models (User, Plant, Schedules, etc.)
│   ├── forms.py                   # Secure Flask-WTF form classes
│   │
│   ├── auth/                      # Authentication routes (login, register, reset)
│   ├── dashboard/                 # Personalized dashboard & statistics
│   ├── plants/                    # Plant collection CRUD & quick actions
│   ├── library/                   # Botanical information library & adopt feature
│   ├── watering/                  # Watering schedule management & snooze
│   ├── fertilizer/                # Fertilizer schedule management & snooze
│   ├── calendar/                  # Interactive FullCalendar view & API
│   ├── notifications/             # In-app notification center
│   ├── push/                      # Web Push VAPID keys, subscribe & test APIs
│   ├── history/                   # Complete care activity history
│   ├── health/                    # AI plant health analysis & report archive
│   ├── smart_watering/            # Interactive soil decision engine
│   ├── growth/                    # Plant growth tracking & Chart.js graph
│   ├── profile/                   # Botanist profile & password change
│   ├── settings/                  # Reminder preferences, devices, and sound options
│   │
│   ├── services/
│   │   ├── reminder_service.py    # Recalculates due dates, logs care activities
│   │   ├── notification_service.py# In-app notification creation & deduplication
│   │   ├── push_service.py        # VAPID generation, Web Push dispatch
│   │   ├── scheduler_service.py   # APScheduler job checking due reminders
│   │   ├── plant_health_service.py# Gemini Vision analysis & botanical fallback
│   │   ├── search_service.py      # Google Search integration & scientific citations
│   │   └── image_service.py       # Safe upload validation & UUID storage
│   │
│   ├── templates/                 # Jinja2 HTML templates matching Botanical Design System
│   │   ├── base.html
│   │   ├── auth/
│   │   ├── dashboard/
│   │   ├── plants/
│   │   ├── library/
│   │   ├── watering/
│   │   ├── fertilizer/
│   │   ├── calendar/
│   │   ├── notifications/
│   │   ├── history/
│   │   ├── health/
│   │   ├── smart_watering/
│   │   ├── growth/
│   │   ├── profile/
│   │   └── settings/
│   │
│   └── static/
│       ├── css/style.css          # Botanical palette & responsive layouts
│       ├── js/app.js              # Global UI, drawer, live badge checker
│       ├── js/push.js             # Web Push subscription & permission handler
│       ├── js/audio.js            # Web Audio API botanical synthesizer
│       ├── images/                # Default avatar, plant placeholders, PWA icons
│       ├── uploads/               # Dynamic user uploads (plants, health, growth)
│       ├── manifest.json          # PWA installable manifest
│       └── service-worker.js      # Background Push listener & notification router
│
├── instance/
│   └── plantcare.db               # SQLite database
├── tests/
│   └── test_app.py                # Comprehensive automated unit & integration test suite
├── config.py                      # Development, Testing, and Production configs
├── requirements.txt               # Pinned Python dependencies
├── run.py                         # Application entrypoint
├── scheduler.py                   # Standalone background worker (production)
├── seed.py                        # Database initialization & demo data seeder
├── .env.example                   # Environment variable template
├── .gitignore                     # Git exclusions
└── README.md                      # Complete documentation
```

---

## 🚀 Installation & Local Setup

### 1. Prerequisites
- Python 3.10, 3.11, 3.12, or 3.15 installed.
- Git.

### 2. Clone or Enter the Project Directory
```powershell
cd "c:\Users\Laptop adda manipal\Desktop\team s"
```

### 3. Create and Activate Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell restricts script execution, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`)*

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Copy `.env.example` to `.env`:
```powershell
copy .env.example .env
```
Open `.env` in a text editor. The default values work out of the box for local development.

---

## 🗄️ Database Initialization & Demo Seeding

Run the seed script to create all database tables and populate the botanical library and demo accounts:

```powershell
python seed.py
```

This creates:
- 8 Botanical Library species (Tulsi, Rose, Aloe Vera, Money Plant, Snake Plant, Monstera, Peace Lily, Hibiscus).
- **Pre-configured Demo Account**:
  - **Email**: `demo@plantcare.com`
  - **Password**: `password123`
  - Pre-loaded with 4 plants, active watering schedules, past care history, growth milestones, and sample notifications.

---

## ▶️ Running the Application

Start the Flask development server:
```powershell
python run.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```
Log in using `demo@plantcare.com` / `password123` or register a new user account.

---

## 🧪 Running Automated Tests

Execute the automated test suite covering authentication, plant CRUD, reminder calculations, push subscription handling, and AI fallbacks:

```powershell
python -m unittest tests/test_app.py
```

All 16 tests will execute and report `OK`.

---

## 🔔 Testing Web Push Notifications (Closed Tab Behavior)

Web Push is a key requirement of PlantCare. Reminders can be delivered even when the website is closed.

### How it works:
1. Log in to PlantCare at `http://localhost:5000` (or `http://127.0.0.1:5000`). Note: Modern browsers permit Web Push over `localhost` without HTTPS; for production, HTTPS is required.
2. Go to **Settings** (`/settings`).
3. Click the green **"Enable Push Notifications"** button.
4. When prompted by your browser, click **"Allow"** to grant notification permissions.
5. Your browser generates a cryptographic PushSubscription and securely stores it in the PlantCare database.
6. Click **"Send Test Notification"**:
   - You will hear the selected botanical alert chime.
   - A system notification will appear on your desktop.
7. **Testing with Tab Closed**:
   - Close the PlantCare browser tab (or minimize the browser).
   - In another browser window or via the Demo button, trigger a simulated reminder:
     - Click **"Simulate Due Watering Reminder"** in Settings or Top Header.
     - Within seconds, your desktop OS will display a system notification:
       > **PlantCare – Watering Reminder**
       > *Your Balcony Rose Bush plant needs attention today. Time to check its soil and watering needs!*
   - Clicking the notification will automatically re-open the PlantCare app directly to the care page!

> ⚠️ **Important Local Development Note**: A local Flask application cannot send scheduled push notifications if the Python terminal process (`python run.py`) is stopped. Keep the terminal process running during demonstrations.

---

## 🤖 Configuring Live Google Gemini AI & Google Search

PlantCare works smoothly out of the box using its built-in intelligent botanical pathology diagnostic engine. To connect live Google Gemini Multimodal Vision AI:

1. Obtain an API key from [Google AI Studio](https://aistudio.google.com/).
2. Add your key to `.env`:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
3. (Optional) For live Google Search grounding:
   - Obtain a Google Custom Search API Key and Search Engine ID (`cx`).
   - Add them to `.env`:
     ```env
     GOOGLE_SEARCH_API_KEY=your_google_search_key
     GOOGLE_SEARCH_CX=your_search_engine_cx
     ```
4. Restart `python run.py`. Uploading any plant photo in **Plant Health Checker** will now use live Gemini Vision AI.

---

## 📱 Progressive Web App (PWA) Mobile Installation

PlantCare is configured as an installable Progressive Web App:
- **Android (Chrome/Edge)**: Open the URL, tap the browser menu (three dots), and select **"Add to Home Screen"** or **"Install PlantCare"**.
- **Desktop (Chrome/Edge)**: Click the install icon in the address bar to install PlantCare as a standalone desktop application.
- **iOS (Safari 16.4+)**: Tap the Share button and select **"Add to Home Screen"**. Note: iOS requires adding to Home Screen to enable Web Push.

---

## 🌐 Production Deployment Guide

For a live college demonstration or permanent online deployment:

1. **Hosting Platform**: Deploy on Render, Railway, PythonAnywhere, Heroku, or a VPS (Ubuntu + Nginx + Gunicorn).
2. **Persistent Scheduler**:
   - In production, run the standalone background worker:
     ```bash
     python scheduler.py
     ```
   - Or use a background worker process defined in your platform's `Procfile`:
     ```
     web: gunicorn run:app
     worker: python scheduler.py
     ```
3. **HTTPS**: Deploy under HTTPS (mandatory for production Web Push API).
4. **VAPID Keys**: Generate production keys using `pywebpush` or let PlantCare auto-generate them in `.env`.

---

## 🎓 College Demonstration Checklist

For a live presentation, follow this sequence:
1. **Introduction**: Show the nature-inspired Botanical Design System, logo, and tagline.
2. **Dashboard**: Highlight statistics (Total Plants, Needs Water, Upcoming Tasks) and Today's Tasks.
3. **Registering a Plant**: Go to *Add New Plant*, upload a photo, select *Every 3 days* watering, and submit. Point out that real recurring database schedules are generated.
4. **Plant Library**: Show the searchable library. Click *Tulsi* or *Monstera*, view the care guide, and click *Add to My Plants*.
5. **Care Schedules & Actions**: Go to *Watering Reminder*, show the Due/Overdue sections, click *Mark as Watered*, and show how the next date recalculates automatically.
6. **Smart Watering Decision**: Navigate to *Smart Watering*, select a plant, choose *Wet Soil*, and explain the scientific reasoning against overwatering.
7. **Growth Tracker**: Show the side-by-side photo comparison and dynamic Chart.js height trajectory graph.
8. **AI Health Checker**: Upload a leaf photo, show the disease diagnostic report, treatment suggestions, and supporting reference citations.
9. **Push Notifications & Sound**: Click *Enable Notifications*, play the *Gentle Botanical Chime*, and trigger *Simulate Due Reminder* to showcase real-time notification delivery.

---

## 📄 License & Academic Integrity

This project is created for educational and community use. Built with Python Flask, SQLAlchemy, FullCalendar, Chart.js, and Web Push.
