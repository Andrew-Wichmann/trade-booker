import enum

class InstrumentType(str, enum.Enum):
    STOCK = "stock"
    BOND = "bond"
    OPTION = "option"
    FUTURE = "future"
    COMMODITY_FUTURE = "commodity_future"
    CRYPTO_FUTURE = "crypto_future"


