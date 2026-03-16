"""
seed_db.py — Run once to populate the database with mock data.

Usage:
    python -m scripts.seed_db
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.database import engine, SessionLocal
from backend.models.models import Base, Artist, Album, Track, User, UserProfile
from backend.services.auth_service import hash_password

ARTISTS = [
    {"name": "Arctic Monkeys",  "genre": "Indie Rock",    "bio": "Sheffield rock band formed in 2002."},
    {"name": "Tame Impala",     "genre": "Psychedelic",   "bio": "Kevin Parker's psychedelic project."},
    {"name": "Kendrick Lamar",  "genre": "Hip-Hop",       "bio": "Pulitzer Prize-winning rapper from Compton."},
    {"name": "Billie Eilish",   "genre": "Pop",           "bio": "Grammy-winning singer-songwriter."},
    {"name": "Radiohead",       "genre": "Alternative",   "bio": "Oxford art-rock band."},
]

ALBUMS = [
    {"title": "AM",                  "release_year": 2013, "genre": "Indie Rock",  "artist_idx": 0},
    {"title": "Currents",            "release_year": 2015, "genre": "Psychedelic", "artist_idx": 1},
    {"title": "To Pimp a Butterfly", "release_year": 2015, "genre": "Hip-Hop",     "artist_idx": 2},
    {"title": "When We All Fall Asleep, Where Do We Go?", "release_year": 2019, "genre": "Pop", "artist_idx": 3},
    {"title": "OK Computer",         "release_year": 1997, "genre": "Alternative", "artist_idx": 4},
]

TRACKS = [
    # AM
    {"title": "Do I Wanna Know?",    "duration_sec": 272, "track_number": 1, "bpm": 85.0,  "album_idx": 0, "artist_idx": 0},
    {"title": "R U Mine?",           "duration_sec": 202, "track_number": 2, "bpm": 148.0, "album_idx": 0, "artist_idx": 0},
    {"title": "One for the Road",    "duration_sec": 217, "track_number": 3, "bpm": 135.0, "album_idx": 0, "artist_idx": 0},
    # Currents
    {"title": "Let It Happen",       "duration_sec": 467, "track_number": 1, "bpm": 106.0, "album_idx": 1, "artist_idx": 1},
    {"title": "The Less I Know the Better", "duration_sec": 216, "track_number": 4, "bpm": 115.0, "album_idx": 1, "artist_idx": 1},
    {"title": "Eventually",          "duration_sec": 317, "track_number": 5, "bpm": 93.0,  "album_idx": 1, "artist_idx": 1},
    # To Pimp a Butterfly
    {"title": "King Kunta",          "duration_sec": 234, "track_number": 3, "bpm": 94.0,  "album_idx": 2, "artist_idx": 2},
    {"title": "Alright",             "duration_sec": 219, "track_number": 7, "bpm": 88.0,  "album_idx": 2, "artist_idx": 2},
    # When We All Fall Asleep
    {"title": "bad guy",             "duration_sec": 194, "track_number": 2, "bpm": 135.0, "album_idx": 3, "artist_idx": 3},
    {"title": "bury a friend",       "duration_sec": 193, "track_number": 4, "bpm": 118.0, "album_idx": 3, "artist_idx": 3},
    # OK Computer
    {"title": "Paranoid Android",    "duration_sec": 383, "track_number": 2, "bpm": 82.0,  "album_idx": 4, "artist_idx": 4},
    {"title": "Karma Police",        "duration_sec": 264, "track_number": 6, "bpm": 76.0,  "album_idx": 4, "artist_idx": 4},
    {"title": "No Surprises",        "duration_sec": 228, "track_number": 12,"bpm": 75.0,  "album_idx": 4, "artist_idx": 4},
]

def seed():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        if db.query(Artist).count() > 0:
            print("Database already seeded — skipping.")
            return

        print("Seeding artists...")
        artist_objs = []
        for a in ARTISTS:
            obj = Artist(**a)
            db.add(obj)
            artist_objs.append(obj)
        db.flush()

        print("Seeding albums...")
        album_objs = []
        for al in ALBUMS:
            obj = Album(
                title=al["title"],
                release_year=al["release_year"],
                genre=al["genre"],
            )
            obj.artists.append(artist_objs[al["artist_idx"]])
            db.add(obj)
            album_objs.append(obj)
        db.flush()

        print("Seeding tracks...")
        for t in TRACKS:
            obj = Track(
                title=t["title"],
                duration_sec=t["duration_sec"],
                track_number=t["track_number"],
                bpm=t["bpm"],
                album_id=album_objs[t["album_idx"]].id,
            )
            obj.artists.append(artist_objs[t["artist_idx"]])
            db.add(obj)
        db.flush()

        print("Creating test user (username: testuser / password: testpass1)...")
        user = User(
            username="testuser",
            email="test@musicapp.local",
            display_name="Test User",
            hashed_password=hash_password("testpass1"),
        )
        db.add(user)
        db.flush()
        db.add(UserProfile(user_id=user.id, favorite_genres="Indie Rock,Psychedelic", location="Local"))

        db.commit()
        print("✓ Seed complete.")
        print(f"  {len(ARTISTS)} artists, {len(ALBUMS)} albums, {len(TRACKS)} tracks")
        print("  Test login: testuser / testpass1")

    except Exception as e:
        db.rollback()
        print(f"✗ Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
