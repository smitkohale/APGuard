"""The "Start here" walkthrough: Grace, the mascot, shows what APGuard does.

Grace comes from https://github.com/smitkohale/grace (Apache-2.0). The animation is
plain HTML, CSS and JavaScript rendered in a Streamlit component, so it needs no
extra packages. The six bills in it are illustrative; the numbers under it come
from the real ledger.
"""
from __future__ import annotations

import base64
import json
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"
GRACE_IMAGE = ASSETS / "grace.webp"
TEMPLATE = ASSETS / "story.html"

# Plain-English name and one-line explanation for every detector, for readers who
# have never worked in accounts payable.
PLAIN: dict[str, tuple[str, str]] = {
    "R1": ("Same bill sent twice", "The supplier billed the same goods again, sometimes with the bill number rewritten."),
    "R2": ("Billed for more than was ordered or delivered", "The bill's quantity is higher than what was ordered or "
           "what actually arrived."),
    "R3": ("Price higher than agreed", "The unit price is above the price in the signed contract."),
    "R4": ("Bill with no order behind it", "Nobody raised a purchase order, so nobody approved this spend."),
    "R5": ("Same bill paid twice", "The bill was already paid, and a second payment went out."),
    "R6": ("Wrong tax charged", "The tax on the bill doesn't match the tax rate in the contract."),
    "R7": ("One big purchase split into small bills", "Several bills just under the approval limit that together are "
           "over it, a way to skip a manager's sign-off."),
    "R8": ("Paid more than the bill", "The payment is bigger than the amount on the bill."),
    "R9": ("Paid, but nothing was delivered", "Money went out for an order with no record of the goods arriving."),
    "R10": ("Copycat supplier", "A supplier shares a bank account or tax number with another supplier, a common way "
            "to divert payments."),
    "R11": ("Brand-new supplier, big payment", "A large payment to a supplier added to the system only days before."),
    "A1": ("Unnatural-looking amounts", "A supplier's bill amounts don't follow the pattern real amounts follow "
           "(Benford's Law), for example lots of bills just under a limit."),
    "A2": ("Unusually high price", "The price is far above what the company normally pays for the same item."),
}

# The six example bills Grace checks in the animation. Each fails at most one check.
CHECKS = ["Not a bill we already paid", "Goods were ordered and delivered", "Price matches the contract",
          "Supplier is genuine"]
SCENES = [
    {"vendor": "Northwind Office Supply", "number": "INV-20417", "line": "200 x printer toner @ $21.40",
     "total": 4280, "fail": None, "risk": 0,
     "intro": "A new bill came in. I'll check it against the order, the delivery and the contract.",
     "verdict": "Everything matches. This one is safe to pay."},
    {"vendor": "Northwind Office Supply", "number": "INV 20417-A", "line": "200 x printer toner @ $21.40",
     "total": 4280, "fail": 0, "risk": 4280, "stamp": "Sent twice",
     "why": "Same supplier, goods and amount as INV-20417, paid 12 days ago",
     "intro": "Another bill from Northwind. This one looks familiar...",
     "verdict": "I've seen this bill before, with the number written differently. Paying it would pay twice."},
    {"vendor": "Harbor Industrial", "number": "HI-88310", "line": "500 x steel brackets @ $18.40",
     "total": 9200, "fail": 2, "risk": 750, "stamp": "Above contract price",
     "why": "The contract says $16.90 a unit",
     "intro": "Steel brackets from Harbor Industrial. Checking the price...",
     "verdict": "They charged $18.40 a unit, but the contract says $16.90. That's $750 too much."},
    {"vendor": "Cedar Logistics", "number": "CL-5521", "line": "Freight, 3 pallets, March",
     "total": 2150, "fail": None, "risk": 0,
     "intro": "A freight bill from Cedar Logistics.",
     "verdict": "Ordered, delivered, contract price. Safe to pay."},
    {"vendor": "Summit Electrical", "number": "SE-30992", "line": "120 x cable reels @ $95.00",
     "total": 11400, "fail": 1, "risk": 2850, "stamp": "Not delivered",
     "why": "Only 90 reels arrived at the warehouse",
     "intro": "120 cable reels from Summit Electrical. Let me look at the delivery note.",
     "verdict": "We're billed for 120 reels, but only 90 arrived. 30 reels were never delivered."},
    {"vendor": "Brightline Trading Ltd", "number": "0001", "line": "Consulting services",
     "total": 24900, "fail": 3, "risk": 24900, "stamp": "Suspicious supplier",
     "why": "Added 4 days ago, same bank account as another supplier",
     "intro": "A first bill from a supplier I don't know yet.",
     "verdict": "This supplier was added 4 days ago and shares a bank account with another one. "
                "That's how fake suppliers get paid."},
]


@lru_cache(maxsize=1)
def grace_data_uri() -> str:
    return "data:image/webp;base64," + base64.b64encode(GRACE_IMAGE.read_bytes()).decode()


def story_html(stats: dict) -> str:
    """stats: bills, problems, at_risk (already formatted strings) for the closing line."""
    data = json.dumps({"scenes": SCENES, "checks": CHECKS, "stats": stats})
    return TEMPLATE.read_text().replace("__GRACE__", grace_data_uri()).replace("__DATA__", data)
