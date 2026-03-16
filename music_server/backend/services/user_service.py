"""
User service — all DB operations for users, profiles, playlists, and play history.
"""

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from backend.models.models import User, UserProfile, Playlist, PlayHistory, Track
from backend.models.schemas import UserCreate, UserUpdate, UserProfileUpdate, PlaylistCreate, PlaylistUpdate
from backend.services.auth_service import hash_password


# ── Users ─────────────────────────────────────────────────────────────────────

def create_user(db: Session, data: UserCreate) -> User:
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")

    user = User(
        username=data.username,
        email=data.email,
        display_name=data.display_name or data.username,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.flush()  # get user.id before creating profile

    # Auto-create an empty profile for every new user
    profile = UserProfile(user_id=user.id)
    db.add(profile)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: str) -> User | None:
    return (
        db.query(User)
        .options(joinedload(User.profile))
        .filter(User.id == user_id)
        .first()
    )


def update_user(db: Session, user: User, data: UserUpdate) -> User:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


def update_user_profile(db: Session, user: User, data: UserProfileUpdate) -> UserProfile:
    profile = user.profile
    if not profile:
        profile = UserProfile(user_id=user.id)
        db.add(profile)

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return profile


def record_login(db: Session, user: User) -> None:
    user.last_login = datetime.utcnow()
    db.commit()


# ── Playlists ─────────────────────────────────────────────────────────────────

def create_playlist(db: Session, owner: User, data: PlaylistCreate) -> Playlist:
    playlist = Playlist(owner_id=owner.id, **data.model_dump())
    db.add(playlist)
    db.commit()
    db.refresh(playlist)
    return playlist


def get_user_playlists(db: Session, user_id: str) -> list[Playlist]:
    return (
        db.query(Playlist)
        .options(joinedload(Playlist.tracks))
        .filter(Playlist.owner_id == user_id)
        .all()
    )


def get_playlist(db: Session, playlist_id: str) -> Playlist | None:
    return (
        db.query(Playlist)
        .options(joinedload(Playlist.tracks))
        .filter(Playlist.id == playlist_id)
        .first()
    )


def _assert_playlist_owner(playlist: Playlist | None, user: User) -> Playlist:
    if not playlist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Playlist not found")
    if playlist.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your playlist")
    return playlist


def update_playlist(db: Session, playlist_id: str, user: User, data: PlaylistUpdate) -> Playlist:
    playlist = _assert_playlist_owner(get_playlist(db, playlist_id), user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(playlist, field, value)
    db.commit()
    db.refresh(playlist)
    return playlist


def delete_playlist(db: Session, playlist_id: str, user: User) -> None:
    playlist = _assert_playlist_owner(get_playlist(db, playlist_id), user)
    db.delete(playlist)
    db.commit()


def add_track_to_playlist(db: Session, playlist_id: str, track_id: str, user: User) -> Playlist:
    playlist = _assert_playlist_owner(get_playlist(db, playlist_id), user)
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Track not found")
    if track not in playlist.tracks:
        playlist.tracks.append(track)
        db.commit()
    db.refresh(playlist)
    return playlist


def remove_track_from_playlist(db: Session, playlist_id: str, track_id: str, user: User) -> Playlist:
    playlist = _assert_playlist_owner(get_playlist(db, playlist_id), user)
    track = db.query(Track).filter(Track.id == track_id).first()
    if track and track in playlist.tracks:
        playlist.tracks.remove(track)
        db.commit()
    db.refresh(playlist)
    return playlist


# ── Play history ──────────────────────────────────────────────────────────────

def record_play(db: Session, user: User, track_id: str, duration_sec: int | None = None) -> PlayHistory:
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Track not found")

    entry = PlayHistory(user_id=user.id, track_id=track_id, duration_listened_sec=duration_sec)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def get_play_history(db: Session, user_id: str, limit: int = 50) -> list[PlayHistory]:
    return (
        db.query(PlayHistory)
        .options(joinedload(PlayHistory.track))
        .filter(PlayHistory.user_id == user_id)
        .order_by(PlayHistory.played_at.desc())
        .limit(limit)
        .all()
    )
