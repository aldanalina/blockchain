class Counter:
    """Python аналог смарт‑контракта Counter."""

    MAX_COUNT = 1000

    def __init__(self, owner: str, initial: int = 0):
        if initial > self.MAX_COUNT:
            raise ValueError("MaxLimitReached")
        self.owner = owner
        self.count = initial
        self.paused = False

    def _only_owner(self, sender: str):
        if sender != self.owner:
            raise PermissionError("NotOwner")

    def _when_not_paused(self):
        if self.paused:
            raise RuntimeError("ContractPaused")

    def current(self) -> int:
        return self.count

    def inc(self, sender: str):
        self._only_owner(sender)
        self._when_not_paused()
        if self.count >= self.MAX_COUNT:
            raise ValueError("MaxLimitReached")
        self.count += 1
        return {"event": "Increment", "by": sender, "newValue": self.count}

    def dec(self, sender: str):
        self._only_owner(sender)
        self._when_not_paused()
        if self.count == 0:
            raise ValueError("Underflow")
        self.count -= 1
        return {"event": "Decrement", "by": sender, "newValue": self.count}

    def set(self, sender: str, value: int):
        self._only_owner(sender)
        self._when_not_paused()
        if value > self.MAX_COUNT:
            raise ValueError("MaxLimitReached")
        self.count = value
        return {"event": "ValueSet", "by": sender, "newValue": self.count}

    def pause(self, sender: str):
        self._only_owner(sender)
        self.paused = True
        return {"event": "Paused", "by": sender}

    def unpause(self, sender: str):
        self._only_owner(sender)
        self.paused = False
        return {"event": "Unpaused", "by": sender}

    def transfer_ownership(self, sender: str, new_owner: str):
        self._only_owner(sender)
        if not new_owner:
            raise ValueError("InvalidValue")
        self.owner = new_owner
        return {"event": "OwnershipTransferred", "by": sender, "to": new_owner}

