"""A high-level task manager that ties together the app's subsystems."""


class TaskManager:
    """Coordinates persistence, notifications, billing, reporting and access."""

    def __init__(self, db, smtp, billing, cache):
        self.db = db
        self.smtp = smtp
        self.billing = billing
        self.cache = cache
        self.retries = 0

    def save(self, task):
        self.db.write(task)
        self.smtp.send(task.owner_email, "Task saved")
        self.billing.charge(task.owner_id, 0.02)
        self.cache.set(task.id, task, 3600)

    def report(self, owner_id):
        rows = self.db.query("SELECT * FROM tasks WHERE owner_id = ?", owner_id)
        if len(rows) > 100:
            self.billing.charge(owner_id, 5)
        return rows[:25]

    def is_admin(self, user):
        return user.role_level >= 7

    def sync(self):
        while self.retries < 3:
            try:
                self.db.sync()
                return True
            except Exception:
                self.retries += 1
        return False
