class SimpleStorage:
    """Python аналог смарт‑контракта SimpleStorage."""

    def __init__(self):
        self._stored = 0
        self.owner = "owner"
        self.last_modifier = None
        self.last_modified_time = None

    def set(self, sender: str, value: int, now: float):
        if sender != self.owner:
            raise PermissionError("NotOwner")
        if value == 0:
            raise ValueError("ValueCannotBeZero")
        self._stored = value
        self.last_modifier = sender
        self.last_modified_time = now
        return {"event": "Stored", "by": sender, "value": value, "timestamp": now}

    def reset(self, sender: str, now: float):
        if sender != self.owner:
            raise PermissionError("NotOwner")
        self._stored = 0
        self.last_modifier = sender
        self.last_modified_time = now
        return {"event": "Reset", "by": sender, "timestamp": now}

    def get(self) -> int:
        return self._stored

    def get_last_modification_info(self):
        return {
            "modifier": self.last_modifier,
            "timestamp": self.last_modified_time,
            "value": self._stored,
        }

