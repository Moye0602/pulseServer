"""
Music service — all DB queries related to tracks, albums, and artists.
Routers call these functions rather than writing SQL directly,
keeping business logic separate from HTTP handling.
"""

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from backend.models.models import Artist, Album, Track


# ── Search ────────────────────────────────────────────────────────────────────

def search_music(db: Session, query: str, limit: int = 20):
    """
    Full-text search across tracks, albums, and artists.
    SQLite uses LIKE; swap to pg_trgm or Elasticsearch when scaling.
    """
    pattern = f"%{query}%"

    tracks = (
        db.query(Track)
        .options(joinedload(Track.artists), joinedload(Track.album))
        .filter(Track.title.ilike(pattern))
        .limit(limit)
        .all()
    )

    albums = (
        db.query(Album)
        .options(joinedload(Album.artists))
        .filter(Album.title.ilike(pattern))
        .limit(limit)
        .all()
    )

    artists = (
        db.query(Artist)
        .filter(
            or_(Artist.name.ilike(pattern), Artist.genre.ilike(pattern))
        )
        .limit(limit)
        .all()
    )

    return tracks, albums, artists


# ── Tracks ────────────────────────────────────────────────────────────────────

def get_track(db: Session, track_id: str) -> Track | None:
    return (
        db.query(Track)
        .options(joinedload(Track.artists), joinedload(Track.album))
        .filter(Track.id == track_id)
        .first()
    )


def get_tracks(db: Session, skip: int = 0, limit: int = 50) -> list[Track]:
    return (
        db.query(Track)
        .options(joinedload(Track.artists), joinedload(Track.album))
        .offset(skip)
        .limit(limit)
        .all()
    )


def increment_play_count(db: Session, track_id: str) -> None:
    db.query(Track).filter(Track.id == track_id).update(
        {Track.play_count: Track.play_count + 1}
    )
    db.commit()


def get_popular_tracks(db: Session, limit: int = 20) -> list[Track]:
    return (
        db.query(Track)
        .options(joinedload(Track.artists), joinedload(Track.album))
        .order_by(Track.play_count.desc())
        .limit(limit)
        .all()
    )


# ── Albums ────────────────────────────────────────────────────────────────────

def get_album(db: Session, album_id: str) -> Album | None:
    return (
        db.query(Album)
        .options(joinedload(Album.artists), joinedload(Album.tracks))
        .filter(Album.id == album_id)
        .first()
    )


def get_albums(db: Session, skip: int = 0, limit: int = 50) -> list[Album]:
    return (
        db.query(Album)
        .options(joinedload(Album.artists))
        .offset(skip)
        .limit(limit)
        .all()
    )


# ── Artists ───────────────────────────────────────────────────────────────────

def get_artist(db: Session, artist_id: str) -> Artist | None:
    return (
        db.query(Artist)
        .options(joinedload(Artist.albums), joinedload(Artist.tracks))
        .filter(Artist.id == artist_id)
        .first()
    )


def get_artists(db: Session, skip: int = 0, limit: int = 50) -> list[Artist]:
    return db.query(Artist).offset(skip).limit(limit).all()
