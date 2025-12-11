"""
Демо Python-эквивалентов смарт-контрактов из ЛР-10.
Запуск:
    python demo.py
"""

import time

from simple_storage import SimpleStorage
from counter_py import Counter
from token_py import ERC20Token


def demo_simple_storage():
    print("\n=== SimpleStorage ===")
    ss = SimpleStorage()
    now = time.time()
    print("initial:", ss.get())
    print(ss.set("owner", 42, now))
    print("stored:", ss.get())
    print(ss.reset("owner", time.time()))
    print("stored:", ss.get())


def demo_counter():
    print("\n=== Counter ===")
    c = Counter(owner="owner", initial=10)
    print("current:", c.current())
    print(c.inc("owner"))
    print(c.dec("owner"))
    print(c.set("owner", 5))
    print(c.pause("owner"))
    try:
        c.inc("owner")
    except Exception as e:
        print("paused call error:", e)
    print(c.unpause("owner"))
    print("final:", c.current())


def demo_token():
    print("\n=== MyToken (Python) ===")
    t = ERC20Token(
        name="CampusToken",
        symbol="CAMP",
        decimals=18,
        initial_supply=1_000_000,
        owner="owner",
        fee_wallet="fee",
        fee_percent=100,  # 1%
    )
    print("total_supply:", t.total_supply)
    print("owner balance:", t.balance_of("owner"))

    print("\n-- transfer 10_000 from owner to alice --")
    print(t.transfer("owner", "alice", 10_000))
    print("alice balance:", t.balance_of("alice"))
    print("fee wallet:", t.balance_of("fee"))

    print("\n-- approve alice -> bob 5_000 --")
    print(t.approve("alice", "bob", 5_000))
    print("\n-- bob transferFrom alice -> carol 3_000 --")
    print(t.transfer_from("bob", "alice", "carol", 3_000))
    print("alice:", t.balance_of("alice"), "carol:", t.balance_of("carol"))

    print("\n-- mint 50_000 to dave --")
    print(t.mint("owner", "dave", 50_000))
    print("dave:", t.balance_of("dave"), "total_supply:", t.total_supply)

    print("\n-- burn 20_000 from owner --")
    print(t.burn("owner", 20_000))
    print("owner:", t.balance_of("owner"), "total_supply:", t.total_supply)


if __name__ == "__main__":
    demo_simple_storage()
    demo_counter()
    demo_token()

