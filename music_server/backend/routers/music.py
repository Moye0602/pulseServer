from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.models import User
from backend.models.schemas import (
    AlbumRead, ArtistRead, SearchResults, TrackRead,
)
from backend.services.auth_service import get_current_user
from backend.services import music_service
from backend.config import settings

router = APIRouter(prefix="/music", tags=["music"])


# ── Search ────────────────────────────────────────────────────────────────────

@router.get("/search", response_model=SearchResults)
def search(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    tracks, albums, artists = music_service.search_music(db, q, limit)
    return SearchResults(
        tracks=tracks,
        albums=albums,
        artists=artists,
        query=q,
        total_results=len(tracks) + len(albums) + len(artists),
    )


# ── Tracks ────────────────────────────────────────────────────────────────────

@router.get("/tracks", response_model=list[TrackRead])
def list_tracks(
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return music_service.get_tracks(db, skip=skip, limit=limit)


@router.get("/tracks/popular", response_model=list[TrackRead])
def popular_tracks(
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return music_service.get_popular_tracks(db, limit=limit)


@router.get("/tracks/{track_id}", response_model=TrackRead)
def get_track(
    track_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    track = music_service.get_track(db, track_id)
    if not track:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Track not found")
    return track


@router.get("/tracks/{track_id}/stream")
def stream_track(
    track_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Mock streaming endpoint.
    When mock_audio=True returns metadata; swap for FileResponse + Range headers
    when real audio files are present.
    """
    track = music_service.get_track(db, track_id)
    if not track:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Track not found")

    music_service.increment_play_count(db, track_id)

    if settings.mock_audio:
        return JSONResponse({
            "mock": True,
            "track_id": track_id,
            "title": track.title,
            "duration_sec": track.duration_sec,
            "message": "Set mock_audio=False and provide an audio file to stream real audio.",
        })

    # Real streaming (active when mock_audio=False)
    import os
    from fastapi.responses import FileResponse
    path = os.path.join(settings.audio_dir, track.audio_path or "")
    if not os.path.exists(path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audio file not found on server")
    return FileResponse(path, media_type="audio/mpeg", filename=f"{track.title}.mp3")


# ── Albums ────────────────────────────────────────────────────────────────────

@router.get("/albums", response_model=list[AlbumRead])
def list_albums(
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return music_service.get_albums(db, skip=skip, limit=limit)


@router.get("/albums/{album_id}", response_model=AlbumRead)
def get_album(
    album_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    album = music_service.get_album(db, album_id)
    if not album:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album not found")
    return album


# ── Artists ───────────────────────────────────────────────────────────────────

@router.get("/artists", response_model=list[ArtistRead])
def list_artists(
    skip: int = 0,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return music_service.get_artists(db, skip=skip, limit=limit)


@router.get("/artists/{artist_id}", response_model=ArtistRead)
def get_artist(
    artist_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    artist = music_service.get_artist(db, artist_id)
    if not artist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Artist not found")
    return artist
