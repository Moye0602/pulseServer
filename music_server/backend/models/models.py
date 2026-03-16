"""
ORM models — one class per database table.
Foreign keys are explicit so the schema is ready for Postgres with no changes.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey,
    Integer, String, Table, Column, Text,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from backend.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


# ── Many-to-many join tables ─────────────────────────────────────────────────

playlist_tracks = Table(
    "playlist_tracks",
    Base.metadata,
    Column("playlist_id", String, ForeignKey("playlists.id"), primary_key=True),
    Column("track_id",    String, ForeignKey("tracks.id"),    primary_key=True),
    Column("position",    Integer, default=0),
    Column("added_at",    DateTime, default=datetime.utcnow),
)

track_artists = Table(
    "track_artists",
    Base.metadata,
    Column("track_id",  String, ForeignKey("tracks.id"),   primary_key=True),
    Column("artist_id", String, ForeignKey("artists.id"),  primary_key=True),
)

album_artists = Table(
    "album_artists",
    Base.metadata,
    Column("album_id",  String, ForeignKey("albums.id"),   primary_key=True),
    Column("artist_id", String, ForeignKey("artists.id"),  primary_key=True),
)


# ── Core music entities ───────────────────────────────────────────────────────

class Artist(Base):
    __tablename__ = "artists"

    id:         Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    name:       Mapped[str] = mapped_column(String, nullable=False, index=True)
    bio:        Mapped[str | None] = mapped_column(Text)
    genre:      Mapped[str | None] = mapped_column(String)
    image_url:  Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    albums:  list["Album"]  = relationship("Album",  secondary=album_artists,  back_populates="artists")
    tracks:  list["Track"]  = relationship("Track",  secondary=track_artists,  back_populates="artists")


class Album(Base):
    __tablename__ = "albums"

    id:           Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    title:        Mapped[str] = mapped_column(String, nullable=False, index=True)
    release_year: Mapped[int | None] = mapped_column(Integer)
    genre:        Mapped[str | None] = mapped_column(String)
    cover_url:    Mapped[str | None] = mapped_column(String)
    created_at:   Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    artists: list["Artist"] = relationship("Artist", secondary=album_artists, back_populates="albums")
    tracks:  list["Track"]  = relationship("Track",  back_populates="album")


class Track(Base):
    __tablename__ = "tracks"

    id:           Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    title:        Mapped[str] = mapped_column(String, nullable=False, index=True)
    duration_sec: Mapped[int | None] = mapped_column(Integer)     # seconds
    track_number: Mapped[int | None] = mapped_column(Integer)
    genre:        Mapped[str | None] = mapped_column(String)
    bpm:          Mapped[float | None] = mapped_column(Float)
    audio_path:   Mapped[str | None] = mapped_column(String)      # relative path under audio_dir
    play_count:   Mapped[int] = mapped_column(Integer, default=0)
    created_at:   Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    album_id: Mapped[str | None] = mapped_column(String, ForeignKey("albums.id"))
    album:    "Album" = relationship("Album", back_populates="tracks")
    artists:  list["Artist"] = relationship("Artist", secondary=track_artists, back_populates="tracks")
    history:  list["PlayHistory"] = relationship("PlayHistory", back_populates="track")


# ── User entities ─────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id:             Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    username:       Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    email:          Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    display_name:   Mapped[str | None] = mapped_column(String)
    avatar_url:     Mapped[str | None] = mapped_column(String)
    is_active:      Mapped[bool] = mapped_column(Boolean, default=True)
    created_at:     Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_login:     Mapped[datetime | None] = mapped_column(DateTime)

    playlists: list["Playlist"]   = relationship("Playlist",   back_populates="owner")
    history:   list["PlayHistory"] = relationship("PlayHistory", back_populates="user")
    profile:   "UserProfile | None" = relationship("UserProfile", back_populates="user", uselist=False)


class UserProfile(Base):
    """Extended user preferences — separated so the users table stays lean."""
    __tablename__ = "user_profiles"

    id:              Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    user_id:         Mapped[str] = mapped_column(String, ForeignKey("users.id"), unique=True)
    favorite_genres: Mapped[str | None] = mapped_column(String)   # comma-separated, simple for now
    bio:             Mapped[str | None] = mapped_column(Text)
    location:        Mapped[str | None] = mapped_column(String)
    updated_at:      Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: "User" = relationship("User", back_populates="profile")


class Playlist(Base):
    __tablename__ = "playlists"

    id:          Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    name:        Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    is_public:   Mapped[bool] = mapped_column(Boolean, default=False)
    cover_url:   Mapped[str | None] = mapped_column(String)
    created_at:  Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at:  Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"))
    owner:    "User" = relationship("User", back_populates="playlists")
    tracks:   list["Track"] = relationship("Track", secondary=playlist_tracks)


class PlayHistory(Base):
    __tablename__ = "play_history"

    id:        Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    played_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    duration_listened_sec: Mapped[int | None] = mapped_column(Integer)

    user_id:  Mapped[str] = mapped_column(String, ForeignKey("users.id"))
    track_id: Mapped[str] = mapped_column(String, ForeignKey("tracks.id"))

    user:  "User"  = relationship("User",  back_populates="history")
    track: "Track" = relationship("Track", back_populates="history")
