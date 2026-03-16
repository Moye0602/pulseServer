"""
Pydantic v2 schemas — separate from ORM models.
'Base' schemas define shared fields.
'Create' schemas are for incoming requests (POST/PUT bodies).
'Read' schemas are for outgoing responses (include id, timestamps, nested objects).
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator


# ── Token ─────────────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: str | None = None


# ── Artist ────────────────────────────────────────────────────────────────────

class ArtistBase(BaseModel):
    name: str
    bio: Optional[str] = None
    genre: Optional[str] = None
    image_url: Optional[str] = None

class ArtistCreate(ArtistBase):
    pass

class ArtistRead(ArtistBase):
    id: str
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Album ─────────────────────────────────────────────────────────────────────

class AlbumBase(BaseModel):
    title: str
    release_year: Optional[int] = None
    genre: Optional[str] = None
    cover_url: Optional[str] = None

class AlbumCreate(AlbumBase):
    artist_ids: list[str] = []

class AlbumRead(AlbumBase):
    id: str
    artists: list[ArtistRead] = []
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Track ─────────────────────────────────────────────────────────────────────

class TrackBase(BaseModel):
    title: str
    duration_sec: Optional[int] = None
    track_number: Optional[int] = None
    genre: Optional[str] = None
    bpm: Optional[float] = None

class TrackCreate(TrackBase):
    album_id: Optional[str] = None
    artist_ids: list[str] = []

class TrackRead(TrackBase):
    id: str
    play_count: int
    album: Optional[AlbumRead] = None
    artists: list[ArtistRead] = []
    created_at: datetime
    model_config = {"from_attributes": True}


# ── User ──────────────────────────────────────────────────────────────────────

class UserProfileBase(BaseModel):
    favorite_genres: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None

class UserProfileUpdate(UserProfileBase):
    pass

class UserProfileRead(UserProfileBase):
    id: str
    updated_at: datetime
    model_config = {"from_attributes": True}


class UserBase(BaseModel):
    username: str
    email: EmailStr
    display_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None

class UserRead(UserBase):
    id: str
    avatar_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    profile: Optional[UserProfileRead] = None
    model_config = {"from_attributes": True}


# ── Playlist ──────────────────────────────────────────────────────────────────

class PlaylistBase(BaseModel):
    name: str
    description: Optional[str] = None
    is_public: bool = False
    cover_url: Optional[str] = None

class PlaylistCreate(PlaylistBase):
    pass

class PlaylistUpdate(PlaylistBase):
    name: Optional[str] = None

class PlaylistRead(PlaylistBase):
    id: str
    owner_id: str
    tracks: list[TrackRead] = []
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


# ── Search ────────────────────────────────────────────────────────────────────

class SearchResults(BaseModel):
    tracks: list[TrackRead] = []
    albums: list[AlbumRead] = []
    artists: list[ArtistRead] = []
    query: str
    total_results: int


# ── Play history ──────────────────────────────────────────────────────────────

class PlayHistoryRead(BaseModel):
    id: str
    track: TrackRead
    played_at: datetime
    duration_listened_sec: Optional[int] = None
    model_config = {"from_attributes": True}
