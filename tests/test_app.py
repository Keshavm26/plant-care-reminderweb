import unittest
import os
import json
from datetime import datetime, date, timedelta
from app import create_app
from app.extensions import db
from config import TestConfig
from app.models import (
    User, UserPreference, Plant, PlantLibrary,
    WateringSchedule, FertilizerSchedule, CareActivity,
    Notification, PushSubscription, NotificationDeliveryLog,
    GrowthRecord, PlantHealthReport
)
from app.services.reminder_service import (
    create_initial_schedules, mark_plant_watered,
    mark_plant_fertilized, snooze_reminder
)
from app.services.notification_service import (
    create_notification, mark_notification_read,
    mark_all_notifications_read, delete_notification, get_unread_count
)
from app.services.push_service import save_or_update_subscription
from app.services.search_service import search_disease_information
from app.services.plant_health_service import analyze_plant_health

class PlantCareTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Create a test user
        self.user = User(full_name='Test Botanist', email='test@plantcare.com')
        self.user.set_password('SecretPass123')
        db.session.add(self.user)
        db.session.commit()
        self.user.get_or_create_preferences()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def login(self, email='test@plantcare.com', password='SecretPass123'):
        return self.client.post('/login', data={
            'email': email,
            'password': password
        }, follow_redirects=True)

    # 1. Authentication Tests
    def test_user_registration(self):
        response = self.client.post('/register', data={
            'full_name': 'New User',
            'email': 'newuser@plantcare.com',
            'password': 'Password123',
            'confirm_password': 'Password123',
            'terms': True
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        user = User.query.filter_by(email='newuser@plantcare.com').first()
        self.assertIsNotNone(user)
        self.assertTrue(user.check_password('Password123'))

    def test_duplicate_registration_fails(self):
        response = self.client.post('/register', data={
            'full_name': 'Duplicate User',
            'email': 'test@plantcare.com',
            'password': 'Password123',
            'confirm_password': 'Password123',
            'terms': True
        }, follow_redirects=True)
        self.assertIn(b'already exists', response.data)

    def test_user_login_and_logout(self):
        login_res = self.login()
        self.assertIn(b'Dashboard', login_res.data)
        
        logout_res = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'logged out safely', logout_res.data)

    def test_protected_routes_require_login(self):
        response = self.client.get('/dashboard', follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.headers['Location'])

    # 2. Plant CRUD & Ownership Tests
    def test_add_plant_creates_schedules(self):
        self.login()
        res = self.client.post('/plants/add', data={
            'name': 'Indoor Monstera',
            'category': 'Indoor Plants',
            'species': 'Monstera deliciosa',
            'location': 'Indoor',
            'watering_frequency': '3',
            'fertilizer_frequency': '14',
            'sunlight': 'Indirect Bright Light',
            'soil_type': 'Well-draining potting mix',
            'notes': 'Placed by balcony'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        
        plant = Plant.query.filter_by(name='Indoor Monstera', user_id=self.user.id).first()
        self.assertIsNotNone(plant)
        self.assertEqual(plant.watering_frequency_days, 3)
        
        # Check that automatic schedule was created
        w_sched = plant.current_watering_schedule
        self.assertIsNotNone(w_sched)
        self.assertEqual(w_sched.frequency_days, 3)
        
        f_sched = plant.current_fertilizer_schedule
        self.assertIsNotNone(f_sched)
        self.assertEqual(f_sched.frequency_days, 14)

        # Verify viewing detail page works without SQL error
        detail_res = self.client.get(f'/plants/{plant.id}')
        self.assertEqual(detail_res.status_code, 200)

    def test_adopt_plant_from_library(self):
        lib_item = PlantLibrary(
            name='Test Fiddle Leaf',
            scientific_name='Ficus lyrata',
            category='Indoor Plants',
            description='Test description',
            watering_guide='Water weekly',
            sunlight_guide='Bright light',
            soil_guide='Potting soil',
            fertilizer_guide='Monthly',
            care_tips='Avoid drafts',
            default_watering_days=7,
            default_fertilizer_days=30
        )
        db.session.add(lib_item)
        db.session.commit()

        self.login()
        res = self.client.post(f'/library/{lib_item.id}/adopt', data={
            'custom_name': 'My Fiddle Leaf',
            'location': 'Indoor'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'My Fiddle Leaf', res.data)

    def test_plant_ownership_isolation(self):
        # Create second user
        other_user = User(full_name='Other Person', email='other@plantcare.com')
        other_user.set_password('Pass456')
        db.session.add(other_user)
        db.session.commit()
        
        # Plant owned by other_user
        other_plant = Plant(user_id=other_user.id, name='Other Plant')
        db.session.add(other_plant)
        db.session.commit()
        
        # Login as self.user and try to view or edit other_plant
        self.login()
        res = self.client.get(f'/plants/{other_plant.id}')
        self.assertEqual(res.status_code, 404)

    # 3. Reminder & Care Logic Tests
    def test_mark_plant_watered_updates_dates_and_activity(self):
        plant = Plant(user_id=self.user.id, name='Fern', watering_frequency_days=4)
        db.session.add(plant)
        db.session.commit()
        create_initial_schedules(plant)
        
        success, msg = mark_plant_watered(plant.id, self.user.id, notes='Test watering')
        self.assertTrue(success)
        
        sched = plant.current_watering_schedule
        self.assertIsNotNone(sched.last_watered_date)
        self.assertGreater(sched.next_watered_date, sched.last_watered_date)
        
        # Verify CareActivity was logged
        act = CareActivity.query.filter_by(plant_id=plant.id, activity_type='Watering').first()
        self.assertIsNotNone(act)
        self.assertEqual(act.notes, 'Test watering')

    def test_mark_plant_fertilized_updates_dates(self):
        plant = Plant(user_id=self.user.id, name='Bonsai', fertilizer_frequency_days=10)
        db.session.add(plant)
        db.session.commit()
        create_initial_schedules(plant)
        
        success, msg = mark_plant_fertilized(plant.id, self.user.id, fertilizer_type='Organic Fish Emulsion')
        self.assertTrue(success)
        
        sched = plant.current_fertilizer_schedule
        self.assertEqual(sched.fertilizer_type, 'Organic Fish Emulsion')

    def test_snooze_reminder(self):
        plant = Plant(user_id=self.user.id, name='Peace Lily')
        db.session.add(plant)
        db.session.commit()
        sched = create_initial_schedules(plant)
        
        success, msg = snooze_reminder('watering', sched.id, self.user.id, days=2)
        self.assertTrue(success)
        self.assertIsNotNone(sched.snooze_until)

    # 4. In-App Notification System Tests
    def test_notification_creation_and_deduplication(self):
        plant = Plant(user_id=self.user.id, name='Snake Plant')
        db.session.add(plant)
        db.session.commit()
        
        notif1 = create_notification(
            user_id=self.user.id,
            title='Watering Alert',
            message='Snake Plant needs water',
            notification_type='watering_due',
            plant_id=plant.id
        )
        self.assertIsNotNone(notif1)
        self.assertEqual(get_unread_count(self.user.id), 1)
        
        # Second identical notification created same day should deduplicate
        notif2 = create_notification(
            user_id=self.user.id,
            title='Watering Alert',
            message='Snake Plant needs water',
            notification_type='watering_due',
            plant_id=plant.id
        )
        self.assertEqual(notif1.id, notif2.id)
        self.assertEqual(get_unread_count(self.user.id), 1)

    def test_mark_notifications_read(self):
        n = create_notification(self.user.id, 'Notice', 'Test message')
        self.assertEqual(get_unread_count(self.user.id), 1)
        
        mark_notification_read(n.id, self.user.id)
        self.assertEqual(get_unread_count(self.user.id), 0)

    # 5. Push Subscription Management Tests
    def test_push_subscription_saving(self):
        sub_data = {
            'endpoint': 'https://push.example.com/sub/12345',
            'keys': {
                'p256dh': 'BNcRdreALRFXTkOOUHK1EtK2wtaz5Ry4YfYCA_0QT9t0A3q8-XoX_K_4YI3dK9N7e8W5e6',
                'auth': 'tBHItJI5svbpez7KI4CCXg'
            }
        }
        sub, msg = save_or_update_subscription(self.user.id, sub_data, user_agent='Chrome Desktop')
        self.assertIsNotNone(sub)
        self.assertTrue(sub.is_active)
        
        saved = PushSubscription.query.filter_by(endpoint=sub_data['endpoint']).first()
        self.assertIsNotNone(saved)
        self.assertEqual(saved.user_id, self.user.id)

    # 6. Smart Watering Decision Logic Tests
    def test_smart_watering_recommendations(self):
        plant = Plant(user_id=self.user.id, name='Aloe Test', category='Succulents', watering_frequency_days=10)
        db.session.add(plant)
        db.session.commit()
        
        self.login()
        # Test wet soil
        res = self.client.post('/smart-watering', data={
            'plant_id': plant.id,
            'soil_condition': 'wet'
        })
        self.assertIn(b'Avoid watering now', res.data)
        
        # Test dry soil
        res_dry = self.client.post('/smart-watering', data={
            'plant_id': plant.id,
            'soil_condition': 'dry'
        })
        self.assertIn(b'Water may be needed', res_dry.data)

    # 7. AI Health & Search Fallback Tests
    def test_botanical_search_sources(self):
        sources, is_live = search_disease_information(disease_name='Leaf Spot Disease', plant_name='Rose')
        self.assertIsInstance(sources, list)
        self.assertGreater(len(sources), 0)
        self.assertIn('title', sources[0])
        self.assertIn('link', sources[0])
        self.assertIn('snippet', sources[0])

    def test_plant_health_offline_fallback(self):
        # Test fallback analysis without api key
        res, sources, is_demo = analyze_plant_health(
            image_abs_path='fake_path.jpg',
            user_entered_name='Rose',
            symptom_description='brown circular spots on foliage'
        )
        self.assertTrue(is_demo)
        self.assertIn('possible_problem', res)
        self.assertIn('treatment_suggestions', res)
        self.assertIsInstance(res['visible_symptoms'], list)

    # 8. Calendar Events Endpoint Test
    def test_calendar_events_api(self):
        plant = Plant(user_id=self.user.id, name='Basil', watering_frequency_days=2)
        db.session.add(plant)
        db.session.commit()
        create_initial_schedules(plant)
        
        self.login()
        res = self.client.get('/api/calendar/events')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        self.assertIn('Water Basil', data[0]['title'])

if __name__ == '__main__':
    unittest.main()
