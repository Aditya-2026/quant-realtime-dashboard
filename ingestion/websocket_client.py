import asyncio
import websockets
import json
from datetime import datetime
from storage.tick_buffer import TickBuffer
from storage.db_manager import DBManager

BINANCE_WS_URL = (
    "wss://stream.binance.com:9443/stream"
    "?streams=btcusdt@trade/ethusdt@trade/bnbusdt@trade/solusdt@trade"
)


tick_buffer = TickBuffer(max_size=100000)
db = DBManager()

BATCH_SIZE = 50  # write every 50 ticks


async def stream_trades():
    ticks_count = 0
    async with websockets.connect(BINANCE_WS_URL) as websocket:
        print("Connected to Binance WebSocket")

        while True:
            message = await websocket.recv()
            data = json.loads(message)["data"]

            tick = {
                "timestamp": datetime.fromtimestamp(data["E"] / 1000),
                "symbol": data["s"],
                "price": float(data["p"]),
                "qty": float(data["q"])
            }

            tick_buffer.add_tick(tick)
            ticks_count += 1

            if ticks_count % BATCH_SIZE == 0:
                db.insert_ticks(tick_buffer.get_all()[-BATCH_SIZE:])
                print(f"Saved {BATCH_SIZE} ticks to DB. Total processed: {ticks_count}")

            if ticks_count % 1000 == 0:
                print(f"Ticks in buffer: {tick_buffer.size()}")


if __name__ == "__main__":
    asyncio.run(stream_trades())
