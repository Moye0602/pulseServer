from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.models import User
from backend.models.schemas import (
    PlayHistoryRead, PlaylistCreate, PlaylistRead, PlaylistUpdate,
    UserProfileRead, UserProfileUpdate, UserRead, UserUpdate,
)
from backend.services.auth_service import get_current_user
from backend.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


# ── Current user ──────────────────────────────────────────────────────────────

@router.get("/me", response_model=UserRead)
def get_me(current_user: User = Depends(get_current_user)):
    """Returns the authenticated user's full profile."""
    return current_user


@router.patch("/me", response_model=UserRead)
def update_me(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.update_user(db, current_user, data)


@router.patch("/me/profile", response_model=UserProfileRead)
def update_my_profile(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.update_user_profile(db, current_user, data)


# ── Playlists ─────────────────────────────────────────────────────────────────

@router.get("/me/playlists", response_model=list[PlaylistRead])
def my_playlists(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.get_user_playlists(db, current_user.id)


@router.post("/me/playlists", response_model=PlaylistRead, status_code=status.HTTP_201_CREATED)
def create_playlist(
    data: PlaylistCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.create_playlist(db, current_user, data)


@router.get("/me/playlists/{playlist_id}", response_model=PlaylistRead)
def get_playlist(
    playlist_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    playlist = user_service.get_playlist(db, playlist_id)
    if not playlist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Playlist not found")
    # Allow access to own playlists or any public playlist
    if playlist.owner_id != current_user.id and not playlist.is_public:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Private playlist")
    return playlist


@router.patch("/me/playlists/{playlist_id}", response_model=PlaylistRead)
def update_playlist(
    playlist_id: str,
    data: PlaylistUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.update_playlist(db, playlist_id, current_user, data)


@router.delete("/me/playlists/{playlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_playlist(
    playlist_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_service.delete_playlist(db, playlist_id, current_user)


@router.post("/me/playlists/{playlist_id}/tracks/{track_id}", response_model=PlaylistRead)
def add_track(
    playlist_id: str,
    track_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.add_track_to_playlist(db, playlist_id, track_id, current_user)


@router.delete("/me/playlists/{playlist_id}/tracks/{track_id}", response_model=PlaylistRead)
def remove_track(
    playlist_id: str,
    track_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.remove_track_from_playlist(db, playlist_id, track_id, current_user)


# ── Play history ──────────────────────────────────────────────────────────────

@router.get("/me/history", response_model=list[PlayHistoryRead])
def get_history(
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_service.get_play_history(db, current_user.id, limit=limit)


@router.post("/me/history/{track_id}", response_model=PlayHistoryRead, status_code=status.HTTP_201_CREATED)
def log_play(
    track_id: str,
    duration_sec: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Called by the client when a user plays a track."""
    return user_service.record_play(db, current_user, track_id, duration_sec)
