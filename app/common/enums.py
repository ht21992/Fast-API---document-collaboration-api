from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"


class DocumentPermission(str, Enum):
    OWNER = "owner"
    EDITOR = "editor"
    VIEWER = "viewer"


class DocumentVisibility(str, Enum):
    PRIVATE = "private"
    SHARED = "shared"


class ActivityType(str, Enum):
    DOCUMENT_CREATED = "document_created"
    DOCUMENT_UPDATED = "document_updated"
    DOCUMENT_SHARED = "document_shared"
    DOCUMENT_SOFT_DELETED = "document_soft_deleted"
    DOCUMENT_RESTORED = "document_restored"
    COMMENT_ADDED = "comment_added"
