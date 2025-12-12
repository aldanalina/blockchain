class ERC20Token:
    """Упрощённый Python аналог MyToken (ERC-20 с комиссией)."""

    def __init__(self, name: str, symbol: str, decimals: int, initial_supply: int, owner: str, fee_wallet: str | None = None, fee_percent: int = 100):
        # fee_percent: 100 = 1%, 10_000 = 100%
        if fee_percent > 1000:  # макс 10%
            raise ValueError("InvalidFeePercent")
        self.name = name
        self.symbol = symbol
        self.decimals = decimals
        self.total_supply = initial_supply
        self.owner = owner
        self.fee_wallet = fee_wallet or owner
        self.fee_percent = fee_percent
        self.balances = {owner: initial_supply}
        self.allowances = {}

    def _only_owner(self, sender: str):
        if sender != self.owner:
            raise PermissionError("NotOwner")

    def _calc_fee(self, value: int) -> tuple[int, int]:
        fee = (value * self.fee_percent) // 10_000
        return fee, value - fee

    def balance_of(self, addr: str) -> int:
        return self.balances.get(addr, 0)

    def _transfer_raw(self, sender: str, to: str, value: int):
        if value <= 0:
            raise ValueError("InvalidAmount")
        if self.balance_of(sender) < value:
            raise ValueError("InsufficientBalance")
        if not to:
            raise ValueError("InvalidAddress")
        fee, net = self._calc_fee(value)
        self.balances[sender] -= value
        self.balances[to] = self.balance_of(to) + net
        self.balances[self.fee_wallet] = self.balance_of(self.fee_wallet) + fee
        return {"event": "Transfer", "from": sender, "to": to, "value": net, "fee": fee}

    def transfer(self, sender: str, to: str, value: int):
        return self._transfer_raw(sender, to, value)

    def approve(self, owner: str, spender: str, value: int):
        if not spender:
            raise ValueError("InvalidAddress")
        self.allowances.setdefault(owner, {})[spender] = value
        return {"event": "Approval", "owner": owner, "spender": spender, "value": value}

    def allowance(self, owner: str, spender: str) -> int:
        return self.allowances.get(owner, {}).get(spender, 0)

    def transfer_from(self, spender: str, from_addr: str, to: str, value: int):
        allowed = self.allowance(from_addr, spender)
        if allowed < value:
            raise ValueError("InsufficientAllowance")
        # выполнится трансфер
        res = self._transfer_raw(from_addr, to, value)
        self.allowances[from_addr][spender] = allowed - value
        res["spender"] = spender
        return res

    def mint(self, sender: str, to: str, amount: int):
        self._only_owner(sender)
        if amount <= 0:
            raise ValueError("InvalidAmount")
        if not to:
            raise ValueError("InvalidAddress")
        self.total_supply += amount
        self.balances[to] = self.balance_of(to) + amount
        return {"event": "Mint", "to": to, "amount": amount}

    def burn(self, sender: str, amount: int):
        self._only_owner(sender)
        if amount <= 0:
            raise ValueError("InvalidAmount")
        if self.balance_of(sender) < amount:
            raise ValueError("InsufficientBalance")
        self.total_supply -= amount
        self.balances[sender] -= amount
        return {"event": "Burn", "from": sender, "amount": amount}

    def set_fee_wallet(self, sender: str, new_wallet: str):
        self._only_owner(sender)
        if not new_wallet:
            raise ValueError("InvalidAddress")
        self.fee_wallet = new_wallet
        return {"event": "FeeWalletChanged", "to": new_wallet}

    def set_fee_percent(self, sender: str, new_fee_percent: int):
        self._only_owner(sender)
        if new_fee_percent > 1000:
            raise ValueError("InvalidFeePercent")
        self.fee_percent = new_fee_percent
        return {"event": "FeeChanged", "value": new_fee_percent}

    def transfer_ownership(self, sender: str, new_owner: str):
        self._only_owner(sender)
        if not new_owner:
            raise ValueError("InvalidAddress")
        self.owner = new_owner
        return {"event": "OwnershipTransferred", "to": new_owner}



