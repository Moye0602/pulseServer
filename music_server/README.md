# Music App — Server

Python/FastAPI backend for the two-device music app mockup.
SQLite database, JWT auth, mock audio streaming.

---

## Setup

### 1. Python version
Requires Python 3.11+. Check with:
```bash
python --version
```

### 2. Create a virtual environment
```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 2.5. install rust via powershell
  ```shell
winget install Rustlang.Rustup
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Seed the database
Populates SQLite with mock artists, albums, and tracks, plus a test user.
```bash
python -m scripts.seed_db
```
Test credentials: `testuser` / `testpass1`

### 5. Run the server
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

`--host 0.0.0.0` binds to all network interfaces so the client laptop
on the same WiFi can reach the server.

---

## Finding the server's LAN IP

The client laptop needs your server laptop's local IP address.

**macOS:**
```bash
ipconfig getifaddr en0
```

**Linux:**
```bash
ip addr show | grep "inet " | grep -v 127
```

**Windows:**
```bash
ipconfig
# Look for IPv4 Address under your WiFi adapter
```

The client laptop will then use: `http://192.168.x.x:8000`

---

## API docs

Once the server is running, open in any browser:

- Swagger UI:  `http://localhost:8000/docs`
- ReDoc:       `http://localhost:8000/redoc`
- Health check: `http://localhost:8000/health`

The Swagger UI lets you test every endpoint interactively —
register a user, log in to get a token, and make authenticated requests.

---

## Quick API tour

### Register + login
```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@test.com","password":"secret99"}'

# Login (returns JWT)
curl -X POST http://localhost:8000/auth/login \
  -d "username=testuser&password=testpass1"
```

### Use the token
```bash
export TOKEN="<paste access_token here>"

# Search
curl "http://localhost:8000/music/search?q=arctic" \
  -H "Authorization: Bearer $TOKEN"

# List tracks
curl http://localhost:8000/music/tracks \
  -H "Authorization: Bearer $TOKEN"

# Your profile
curl http://localhost:8000/users/me \
  -H "Authorization: Bearer $TOKEN"

# Create a playlist
curl -X POST http://localhost:8000/users/me/playlists \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"My First Playlist","is_public":false}'
```

---

## Project structure

```
music_server/
├── requirements.txt
├── backend/
│   ├── main.py            # FastAPI app, CORS, router registration
│   ├── config.py          # Settings (override via .env file)
│   ├── database.py        # SQLAlchemy engine + session dependency
│   ├── models/
│   │   ├── models.py      # ORM tables: User, Track, Album, Artist, Playlist, PlayHistory
│   │   └── schemas.py     # Pydantic request/response schemas
│   ├── routers/
│   │   ├── auth.py        # POST /auth/register, POST /auth/login
│   │   ├── music.py       # GET /music/search, /tracks, /albums, /artists
│   │   └── users.py       # GET/PATCH /users/me, playlists, history
│   └── services/
│       ├── auth_service.py   # JWT + password hashing
│       ├── music_service.py  # Search, track/album/artist queries
│       └── user_service.py   # User CRUD, playlists, play history
├── scripts/
│   └── seed_db.py         # Populate DB with mock data
└── audio/                 # Drop .mp3 files here when ready
```

---

## Configuration

Settings live in `backend/config.py` and can be overridden with a `.env` file:

```env
# .env (create in the music_server/ root)
SECRET_KEY=your-long-random-secret-key-here
DEBUG=false
MOCK_AUDIO=false        # Set to false when real audio files are present
AUDIO_DIR=./audio
```

**Change SECRET_KEY before sharing the server on any network beyond your two laptops.**

---

## Enabling real audio streaming

1. Set `MOCK_AUDIO=false` in `.env`
2. Drop `.mp3` files into the `audio/` folder
3. Update each track's `audio_path` column in the DB to the filename
   (e.g. `do_i_wanna_know.mp3`)
4. The `/music/tracks/{id}/stream` endpoint will serve the file directly

Range header support (for seeking) is the next step after this works.

---

## Road to production

When you're ready to move off the laptop:

| Now (laptop) | Production swap |
|---|---|
| SQLite | Postgres — change `DATABASE_URL` in `.env` |
| `uvicorn --reload` | Gunicorn + uvicorn workers behind nginx |
| Local `audio/` folder | S3 / Cloudflare R2 |
| LAN IP | Real domain + HTTPS (Let's Encrypt) |
| `allow_origins=["*"]` | Lock CORS to your frontend domain |

The code itself doesn't change — only config and infrastructure.
