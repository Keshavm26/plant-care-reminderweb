from datetime import datetime, date, timedelta
import json
from app import create_app
from app.extensions import db
from app.models import (
    User, UserPreference, Plant, PlantLibrary,
    WateringSchedule, FertilizerSchedule, CareActivity,
    Notification, GrowthRecord, PlantHealthReport
)

LIBRARY_SEEDS = [
    {
        'name': 'Tulsi (Holy Basil)',
        'scientific_name': 'Ocimum tenuiflorum',
        'category': 'Medicinal Plants',
        'photo_url': 'default_plant.png',
        'description': 'Revered medicinal aromatic perennial in the Lamiaceae family. Widely cultivated for herbal teas, respiratory wellness, and adaptogenic properties.',
        'watering_guide': 'Water daily in hot dry weather or every 2 days when top inch of soil feels dry. Sensitive to waterlogging.',
        'sunlight_guide': 'Full direct sun (at least 4 to 6 hours daily) for optimal essential oil concentration.',
        'soil_guide': 'Rich, fertile, well-draining loam with high organic compost content and pH between 6.0 and 7.5.',
        'fertilizer_guide': 'Feed with balanced liquid seaweed or compost tea every 14 days during active growing months.',
        'care_tips': 'Pinch off flower blossoms regularly to encourage bushy foliage and prevent premature woody senescence.',
        'default_watering_days': 2,
        'default_fertilizer_days': 14,
        'difficulty_level': 'Easy'
    },
    {
        'name': 'Rose Bush',
        'scientific_name': 'Rosa rubiginosa',
        'category': 'Flowering Plants',
        'photo_url': 'default_plant.png',
        'description': 'Classic woody perennial flowering shrub renowned for exquisite blooms, pleasant fragrance, and ornamental elegance in gardens and large containers.',
        'watering_guide': 'Deep watering every 3 to 4 days at the base of the plant. Keep foliage dry to prevent black spot fungal disease.',
        'sunlight_guide': 'Full direct sun (minimum 6 hours daily). Good morning sun dries overnight dew rapidly.',
        'soil_guide': 'Rich, slightly acidic (pH 6.0-6.5), moisture-retentive yet free-draining soil with abundant aged manure.',
        'fertilizer_guide': 'Apply potassium and phosphorus-rich rose food every 14 days during spring and bloom season.',
        'care_tips': 'Deadhead spent flowers above a 5-leaflet leaf node. Inspect periodically for aphids and black spot.',
        'default_watering_days': 3,
        'default_fertilizer_days': 14,
        'difficulty_level': 'Moderate'
    },
    {
        'name': 'Aloe Vera',
        'scientific_name': 'Aloe barbadensis miller',
        'category': 'Medicinal Plants',
        'photo_url': 'default_plant.png',
        'description': 'Evergreen succulent plant species with thick fleshy serrated leaves filled with soothing therapeutic gel used for skincare and minor burns.',
        'watering_guide': 'Soak and dry method: water deeply every 10 to 14 days. Allow the potting soil to dry out completely between waterings.',
        'sunlight_guide': 'Bright indirect sunlight or partial sun. Direct harsh midday summer sun may scorch leaf tips orange-brown.',
        'soil_guide': 'Gritty, porous cactus and succulent potting mix containing perlite, pumice, or coarse horticultural sand.',
        'fertilizer_guide': 'Minimal feeding: apply half-strength organic succulent fertilizer once every 30 to 60 days in spring.',
        'care_tips': 'Always use containers with ample drainage holes. Overwatering is the primary threat to root health.',
        'default_watering_days': 10,
        'default_fertilizer_days': 30,
        'difficulty_level': 'Easy'
    },
    {
        'name': 'Money Plant (Golden Pothos)',
        'scientific_name': 'Epipremnum aureum',
        'category': 'Indoor Plants',
        'photo_url': 'default_plant.png',
        'description': 'Hardy, fast-growing trailing vine with heart-shaped variegated leaves. Renowned for indoor air-purifying qualities and effortless adaptability.',
        'watering_guide': 'Water every 5 to 7 days when the top 2 inches of soil feel dry. Tolerates occasional missed waterings.',
        'sunlight_guide': 'Low to medium indirect light. Tolerates fluorescent lighting; avoid prolonged direct harsh sun.',
        'soil_guide': 'Standard aerated peat-based potting soil with perlite for adequate root aeration.',
        'fertilizer_guide': 'Feed with balanced liquid foliage fertilizer (10-10-10) once a month during spring and summer.',
        'care_tips': 'Easily propagated by placing vine stem cuttings in clean water. Wipe dust off leaves monthly to boost photosynthesis.',
        'default_watering_days': 5,
        'default_fertilizer_days': 30,
        'difficulty_level': 'Easy'
    },
    {
        'name': 'Snake Plant (Mother-in-Law Tongue)',
        'scientific_name': 'Dracaena trifasciata',
        'category': 'Succulents',
        'photo_url': 'default_plant.png',
        'description': 'Architectural houseplant with stiff, upright, sword-like leaves banded with green and yellow margins. Outstanding resilience and low maintenance.',
        'watering_guide': 'Water sparingly every 14 days in warm seasons, and every 21 to 30 days during cooler winter months.',
        'sunlight_guide': 'Tolerates anything from deep shade and dim office corners to bright indirect sun.',
        'soil_guide': 'Fast-draining cactus and succulent mix to prevent rhizome saturation.',
        'fertilizer_guide': 'Light feeding once in spring and once in mid-summer with half-strength houseplant food.',
        'care_tips': 'One of the most indestructible indoor plants. If in doubt, withhold water for another few days.',
        'default_watering_days': 14,
        'default_fertilizer_days': 60,
        'difficulty_level': 'Easy'
    },
    {
        'name': 'Monstera Deliciosa (Swiss Cheese Plant)',
        'scientific_name': 'Monstera deliciosa',
        'category': 'Indoor Plants',
        'photo_url': 'default_plant.png',
        'description': 'Iconic tropical foliage plant famous for large glossy perforated leaves (fenestrations) and aerial roots that climb moss poles.',
        'watering_guide': 'Water thoroughly every 7 days, allowing top 50% of the potting medium to dry out before re-irrigating.',
        'sunlight_guide': 'Bright, filtered, indirect light. Gentle morning sun fosters dramatic leaf fenestrations.',
        'soil_guide': 'Chunky tropical aroid mix containing orchid bark, peat moss, perlite, and worm castings.',
        'fertilizer_guide': 'Apply balanced liquid fertilizer (20-20-20 at half strength) every 14 days during active growing phase.',
        'care_tips': 'Provide a sturdy moss pole or trellis for support. Clean leaves regularly and mist or maintain 60%+ humidity.',
        'default_watering_days': 7,
        'default_fertilizer_days': 14,
        'difficulty_level': 'Moderate'
    },
    {
        'name': 'Peace Lily',
        'scientific_name': 'Spathiphyllum wallisii',
        'category': 'Indoor Plants',
        'photo_url': 'default_plant.png',
        'description': 'Elegant foliage plant with dark glossy leaves and striking white spathe blooms. Excellent indoor visual communicator of hydration needs.',
        'watering_guide': 'Keep soil consistently damp but never waterlogged. Typically requires watering every 4 to 5 days.',
        'sunlight_guide': 'Low to medium indirect light. Direct sunlight scorches the tender white spathes and foliage.',
        'soil_guide': 'Rich, loose potting medium with good water retention and aeration.',
        'fertilizer_guide': 'Apply dilute liquid plant food every 6 weeks during spring and summer.',
        'care_tips': 'The plant droops dramatically when thirsty and rebounds within hours after watering. Sensitive to cold drafts.',
        'default_watering_days': 4,
        'default_fertilizer_days': 30,
        'difficulty_level': 'Easy'
    },
    {
        'name': 'Hibiscus',
        'scientific_name': 'Hibiscus rosa-sinensis',
        'category': 'Flowering Plants',
        'photo_url': 'default_plant.png',
        'description': 'Showy tropical shrub with vibrant trumpet-shaped blossoms in red, pink, orange, and yellow that attract pollinators.',
        'watering_guide': 'Water every 2 days during peak summer heat or daily if potted in porous terra cotta in full sun.',
        'sunlight_guide': 'Full direct sun for at least 6 to 8 hours daily to stimulate continuous flowering.',
        'soil_guide': 'Well-draining, slightly acidic soil enriched with compost and organic mulch.',
        'fertilizer_guide': 'High-potassium fertilizer (e.g. 7-2-12) every 14 days to sustain continuous bud formation.',
        'care_tips': 'Prune in early spring to shape growth and encourage branching for more flowering sites.',
        'default_watering_days': 2,
        'default_fertilizer_days': 14,
        'difficulty_level': 'Moderate'
    }
]

def seed_database(flask_app=None):
    target_app = flask_app or create_app()
    with target_app.app_context():
        print("Initializing database tables...")
        db.create_all()

        # Seed Plant Library
        print("Seeding Botanical Library...")
        for item in LIBRARY_SEEDS:
            existing = PlantLibrary.query.filter_by(name=item['name']).first()
            if not existing:
                lib_item = PlantLibrary(**item)
                db.session.add(lib_item)
        db.session.commit()

        # Seed Demo User
        print("Checking demo user...")
        demo_email = 'demo@plantcare.com'
        user = User.query.filter_by(email=demo_email).first()
        if not user:
            user = User(
                full_name='Botanist Alex',
                email=demo_email
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            # Preferences
            pref = user.get_or_create_preferences()
            pref.sound_enabled = True
            pref.sound_choice = 'chime'
            pref.demo_mode = True
            db.session.commit()
            print(f"Created demo user: {demo_email} / password123")

        # Seed Demo Plants if user has none
        if user.plants.count() == 0:
            print("Seeding demo plants for Botanist Alex...")
            now = datetime.utcnow()
            today = date.today()

            # Plant 1: Rose (Due Today for water)
            rose = Plant(
                user_id=user.id,
                name='Balcony Rose Bush',
                category='Flowering Plants',
                species='Rosa rubiginosa',
                photo_path='default_plant.png',
                planting_date=today - timedelta(days=60),
                location='Balcony',
                watering_frequency_days=3,
                fertilizer_frequency_days=14,
                sunlight='Full Direct Sun',
                soil_type='Rich organic compost mix',
                notes='Red hybrid tea rose. Pruned early this month.',
                health_status='Healthy'
            )
            db.session.add(rose)
            db.session.flush()

            # Schedule: due today
            w1 = WateringSchedule(
                plant_id=rose.id,
                frequency_days=3,
                last_watered_date=now - timedelta(days=3),
                next_watered_date=now,
                is_active=True
            )
            db.session.add(w1)

            f1 = FertilizerSchedule(
                plant_id=rose.id,
                fertilizer_type='Organic Rose Food (8-4-10)',
                frequency_days=14,
                last_fertilized_date=now - timedelta(days=14),
                next_fertilized_date=now,
                is_active=True
            )
            db.session.add(f1)

            # Plant 2: Tulsi (Healthy, due in 1 day)
            tulsi = Plant(
                user_id=user.id,
                name='Holy Tulsi',
                category='Medicinal Plants',
                species='Ocimum tenuiflorum',
                photo_path='default_plant.png',
                planting_date=today - timedelta(days=45),
                location='Outdoor Garden',
                watering_frequency_days=2,
                fertilizer_frequency_days=14,
                sunlight='Full Direct Sun',
                soil_type='Well-draining potting mix',
                notes='Aromatic Krishna Tulsi specimen. Harvested leaves for tea.',
                health_status='Healthy'
            )
            db.session.add(tulsi)
            db.session.flush()

            w2 = WateringSchedule(
                plant_id=tulsi.id,
                frequency_days=2,
                last_watered_date=now - timedelta(days=1),
                next_watered_date=now + timedelta(days=1),
                is_active=True
            )
            db.session.add(w2)

            # Plant 3: Aloe Vera (Succulent, due in 6 days)
            aloe = Plant(
                user_id=user.id,
                name='Kitchen Aloe Vera',
                category='Medicinal Plants',
                species='Aloe barbadensis miller',
                photo_path='default_plant.png',
                planting_date=today - timedelta(days=90),
                location='Indoor',
                watering_frequency_days=10,
                fertilizer_frequency_days=30,
                sunlight='Indirect Bright Light',
                soil_type='Succulent / Cactus gritty mix',
                notes='Planted in terracotta pot near the east-facing window.',
                health_status='Healthy'
            )
            db.session.add(aloe)
            db.session.flush()

            w3 = WateringSchedule(
                plant_id=aloe.id,
                frequency_days=10,
                last_watered_date=now - timedelta(days=4),
                next_watered_date=now + timedelta(days=6),
                is_active=True
            )
            db.session.add(w3)

            # Plant 4: Golden Pothos (Money Plant)
            pothos = Plant(
                user_id=user.id,
                name='Desk Golden Pothos',
                category='Indoor Plants',
                species='Epipremnum aureum',
                photo_path='default_plant.png',
                planting_date=today - timedelta(days=120),
                location='Indoor',
                watering_frequency_days=5,
                fertilizer_frequency_days=30,
                sunlight='Partial Shade',
                soil_type='Well-draining potting mix',
                notes='Climbing nicely along shelf bookcase.',
                health_status='Healthy'
            )
            db.session.add(pothos)
            db.session.flush()

            w4 = WateringSchedule(
                plant_id=pothos.id,
                frequency_days=5,
                last_watered_date=now - timedelta(days=2),
                next_watered_date=now + timedelta(days=3),
                is_active=True
            )
            db.session.add(w4)

            # Care activities
            a1 = CareActivity(
                user_id=user.id,
                plant_id=rose.id,
                activity_type='Watering',
                completion_date=now - timedelta(days=3),
                notes='Deep morning root watering with rainwater.'
            )
            a2 = CareActivity(
                user_id=user.id,
                plant_id=tulsi.id,
                activity_type='Watering',
                completion_date=now - timedelta(days=1),
                notes='Routine watering at base.'
            )
            a3 = CareActivity(
                user_id=user.id,
                plant_id=pothos.id,
                activity_type='Pruning',
                completion_date=now - timedelta(days=7),
                notes='Trimmed yellowing lower stem and propagated cutting.'
            )
            db.session.add_all([a1, a2, a3])

            # Seed Growth records for height chart
            g1 = GrowthRecord(
                user_id=user.id,
                plant_id=rose.id,
                photo_path='images/default_plant.png',
                observation_date=today - timedelta(days=30),
                height_cm=20.0,
                growth_condition='Good',
                notes='Initial planting measurement.'
            )
            g2 = GrowthRecord(
                user_id=user.id,
                plant_id=rose.id,
                photo_path='images/default_plant.png',
                observation_date=today - timedelta(days=15),
                height_cm=24.5,
                growth_condition='Good',
                notes='First lateral branches emerged.'
            )
            g3 = GrowthRecord(
                user_id=user.id,
                plant_id=rose.id,
                photo_path='images/default_plant.png',
                observation_date=today,
                height_cm=29.0,
                growth_condition='Excellent',
                notes='Healthy new flower buds formed.'
            )
            db.session.add_all([g1, g2, g3])

            # Seed an in-app notification
            n1 = Notification(
                user_id=user.id,
                plant_id=rose.id,
                title='PlantCare – Watering Reminder',
                message='Your Balcony Rose Bush needs attention today. Time to check its soil and watering needs!',
                notification_type='watering_due',
                is_read=False,
                link_url='/watering',
                created_at=now
            )
            db.session.add(n1)

            db.session.commit()
            print("Demo plants, schedules, care history, and growth metrics created successfully.")

        print("Database seeding completed successfully.")

if __name__ == '__main__':
    seed_database()
