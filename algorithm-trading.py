import MetaTrader5 as mt5

# подключение
if not mt5.initialize():
    print("Ошибка подключения:", mt5.last_error())
else:
    print("Успешное подключение к MT5!")

    # данные по аккаунту
    account_info = mt5.account_info()
    print(account_info)

    # отключение
    mt5.shutdown()
import MetaTrader5 as mt5
from datetime import datetime
import time


SYMBOL = "EURUSD"
LOT = 0.1
FAST_EMA = 21
SLOW_EMA = 55
DEVIATION = 5
MAGIC = 123456


if not mt5.initialize():
    print("Ошибка подключения:", mt5.last_error())
    quit()


mt5.symbol_select(SYMBOL, True)

def get_ema(symbol, period, ema_period):
    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M15, 0, ema_period + period)
    closes = [r['close'] for r in rates]
    # Простая реализация EMA
    k = 2 / (ema_period + 1)
    ema = closes[0]
    for price in closes[1:]:
        ema = price * k + ema * (1 - k)
    return ema

def close_all_positions():
    positions = mt5.positions_get(symbol=SYMBOL)
    if positions:
        for pos in positions:
            order_type = mt5.ORDER_TYPE_SELL if pos.type == 0 else mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(SYMBOL).bid if order_type == mt5.ORDER_TYPE_SELL else mt5.symbol_info_tick(SYMBOL).ask
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": SYMBOL,
                "volume": pos.volume,
                "type": order_type,
                "position": pos.ticket,
                "price": price,
                "deviation": DEVIATION,
                "magic": MAGIC,
                "comment": "Close on Friday/Monday"
            }
            mt5.order_send(request)

def open_order(order_type):
    price = mt5.symbol_info_tick(SYMBOL).ask if order_type == mt5.ORDER_TYPE_BUY else mt5.symbol_info_tick(SYMBOL).bid
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": SYMBOL,
        "volume": LOT,
        "type": order_type,
        "price": price,
        "deviation": DEVIATION,
        "magic": MAGIC,
        "comment": "EMA 25/55"
    }
    result = mt5.order_send(request)
    print("Открыт ордер:", result)

def trading_loop():
    last_time = None
    while True:

        now = datetime.now()
        weekday = now.weekday()
        if weekday in [0, 4]:  # понедельник или пятница
            close_all_positions()
            time.sleep(60)
            continue

        # EMA расчёт
        fast = get_ema(SYMBOL, 2, FAST_EMA)
        slow = get_ema(SYMBOL, 2, SLOW_EMA)

        # Проверка пересечения
        if fast > slow:
            close_all_positions()
            open_order(mt5.ORDER_TYPE_BUY)
        elif fast < slow:
            close_all_positions()
            open_order(mt5.ORDER_TYPE_SELL)

        time.sleep(60)  # Проверять каждую минуту

if __name__ == "__main__":
    trading_loop()
