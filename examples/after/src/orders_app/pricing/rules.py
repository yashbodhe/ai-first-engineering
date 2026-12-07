"""Pricing rules, named. Values are unchanged from the legacy `cfg` / `R` globals.

Money is still a binary float here, ON PURPOSE: see docs/decisions/0001-keep-float-money-during-refactor.md.
"""

BULK_MIN_QUANTITY = 10
BULK_LINE_FACTOR = 0.97  # 3% off a line with >= BULK_MIN_QUANTITY units

GOLD_TIER = "g"
GOLD_DISCOUNT_RATE = 0.1
GOLD_MIN_SUBTOTAL_EXCLUSIVE = 100  # gold discount applies only when subtotal > 100

SILVER_TIER = "s"
SILVER_DISCOUNT_RATE = 0.05  # no threshold for silver

COUPON_AMOUNTS = {"SAVE10": 10, "BIG20": 20}
COUPON_MIN_SUBTOTAL = 50  # unknown coupons are ignored, by agreement with finance

TAX_RATES = {"CA": 0.0725, "NY": 0.04, "TX": 0.0625}
DEFAULT_TAX_RATE = 0.05  # also used when no region is given
