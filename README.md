# Document Collaboration API

A modular REST and WebSocket backend for collaborative document workflows, built with FastAPI, SQLAlchemy, Pydantic, and Alembic.

The service supports authentication, document ownership and sharing, nested comments, document version history, activity logging, soft delete/restore flows, and real-time document events.

## Features

- JWT authentication
- Role-based user system
- Document ownership and sharing
- Shared document listing
- Document permissions: owner, editor, viewer
- Version history for document content changes
- Nested comments with replies
- Activity logs per document
- Soft delete and restore
- Real-time WebSocket events with token auth
- Alembic migrations
- Typer CLI management commands

## Tech Stack

- FastAPI
- SQLAlchemy 2.x
- Pydantic v2
- Alembic
- Typer
- python-jose
- pwdlib with Argon2
- SQLite or PostgreSQL


### Installation
```
git clone https://github.com/ht21992/Fast-API---document-collaboration-api.git
cd <directory>
python -m venv .venv
```

Activate the environment.

Linux/macOS:
```
source .venv/bin/activate
```
Windows:
```
.venv\Scripts\activate
```
#### Install dependencies:
```
pip install -r requirements.txt
```
####  Environment Variables

Create a .env file:
```
SECRET_KEY=change-this-secret
DATABASE_URL=sqlite:///./app.db
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

####  Database Setup

Run migrations:
alembic upgrade head
If you use SQLite, keep render_as_batch=True in Alembic env.py.

Run the API

```
uvicorn app.main:app --reload
```

API root:
```
http://127.0.0.1:8000
```

Swagger UI:
```
http://127.0.0.1:8000/docs
```

### Authentication

#### Register

POST /api/v1/users/register

Example body:
```
{
  "email": "owner@example.com",
  "username": "owner",
  "full_name": "Owner User",
  "password": "supersecret123"
}
```

#### Login

POST /api/v1/users/login

Content type:
application/x-www-form-urlencoded
Fields:
username=<username-or-email>
password=<password>

Example response:

```
{
  "access_token": "JWT_TOKEN",
  "token_type": "bearer"
}
```

Use the token in authenticated requests:
Authorization: Bearer <JWT_TOKEN>

---

### Core Endpoints

#### Users
- POST /api/v1/users/register
- POST /api/v1/users/login
- GET /api/v1/users/me

#### Documents
- POST /api/v1/documents/
- GET /api/v1/documents/
- GET /api/v1/documents/{document_id}
- PATCH /api/v1/documents/{document_id}
- POST /api/v1/documents/{document_id}/share
- DELETE /api/v1/documents/{document_id}
- POST /api/v1/documents/{document_id}/restore

#### Comments
- GET /api/v1/documents/{document_id}/comments/
- POST /api/v1/documents/{document_id}/comments/

#### Activity
- GET /api/v1/documents/{document_id}/activity/

---

### Permissions

Document access is controlled through memberships.

#### Available permissions:
- owner
- editor
- viewer

#### Rules:
- owners can view, edit, share, delete, and restore
- editors can view and edit
- viewers can only view

#### Shared Documents

The documents list endpoint includes:
- documents owned by the current user
- documents shared with the current user through memberships

Deleted documents are excluded from the standard listing.

#### Soft Delete and Restore

Deleting a document marks it as deleted instead of permanently removing it.

#### Soft delete

DELETE /api/v1/documents/{document_id}

#### Restore

POST /api/v1/documents/{document_id}/restore

Only the document owner can delete or restore a document.

---

### Version History

A new document version is created when document content changes.

Versions are stored in document_versions and include:
- document id
- author id
- version number
- content snapshot

### Activity Logs

Activity logs are stored per document and include events such as:
- document created
- document updated
- document shared
- document soft deleted
- document restored
- comment added

#### Endpoint:

GET /api/v1/documents/{document_id}/activity/

---

### WebSocket Support

#### WebSocket endpoint:

/ws/documents/{document_id}

The connection must be authenticated immediately after opening by sending an auth message as the first payload.


Example connection

```
const socket = new WebSocket("ws://127.0.0.1:8000/ws/documents/1");


socket.onopen = () => {
  socket.send(JSON.stringify({
    type: "auth",
    token: "YOUR_JWT_TOKEN"
  }));
};

```

#### First required message
```
{
  "type": "auth",
  "token": "YOUR_JWT_TOKEN"
}

```
#### Successful auth response
```
{
  "type": "auth_ok",
  "document_id": 1,
  "user_id": 2,
  "username": "editor_user"
}
```


#### Example inbound message
```
{
  "event": "cursor_move",
  "position": 120
}
```
#### Example outbound messages

Document event:
```
{
  "type": "document_event",
  "document_id": 1,
  "user_id": 2,
  "payload": {
    "event": "cursor_move",
    "position": 120
  }
}
```
HTTP update broadcast:

```
{
  "type": "document_updated",
  "document_id": 1,
  "actor_id": 2,
  "title": "Updated Title",
  "content": "Updated content",
  "visibility": "private"
}
```
Presence join:
```
{
  "type": "presence_join",
  "document_id": 1,
  "user_id": 2,
  "username": "editor_user"
}
```
CLI Commands

Create a superuser:
```
python -m app.cli createsuperuser
```

Example with explicit arguments:
```
python -m app.cli createsuperuser \
  --email admin@example.com \
  --username admin \
  --password strongpassword \
  --full-name "Admin User"
```

#### Migrations

Create a migration:
```
alembic revision --autogenerate -m "message"
```

Apply migrations:
```
alembic upgrade head
```

Rollback one revision:
```
alembic downgrade -1
```

### Notes
- SQLite is suitable for development
- PostgreSQL is recommended for production
- the WebSocket manager is in-memory; for horizontal scaling, use a shared backend such as Redis pub/sub

### Important Note

inside **env.py** , **context.configure** we have
`render_as_batch=True # for sqlite3 database`

both online and offline mode.

This enables Alembic's **move and copy** workflow to handle SQLite's limitations with ALTER TABLE statements.

