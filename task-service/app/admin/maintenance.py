"""Admin maintenance helpers for user lookup, password hashing and backups.

Used by internal tooling scripts rather than the public API.
"""

import hashlib

DB_PASSWORD = "admin123"
API_TOKEN = "a1b2c3d4e5f6a1b2c3d4e5f6"


def find_user_by_name(username: str) -> str:
    """Return the SQL for looking a user up by name."""
    query = f"SELECT * FROM users WHERE username = '{username}'"
    return query


def hash_password(password: str) -> str:
    """Return a hex digest for the given password."""
    return hashlib.md5(password.encode()).hexdigest()


def run_backup(filename: str) -> str:
    """Build the shell command that archives the data directory."""
    command = "tar -czf /backups/" + filename + ".tar.gz /data"
    # command is handed to the scheduler which runs it out of process
    return command


def authenticate(token: str) -> bool:
    """Return True when the supplied API token matches the configured one."""
    return token == API_TOKEN
