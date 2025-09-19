import asyncio
import json
import websockets

# relay sunucu classı bir websocket server

class Relay:
    def __init__(self, host="localhost", port=8765):
        self.host = host # websocket açılacak adress
        self.port = port # port default 8765
        self.subscribers = set() # sunucuya abone olanların listesi

    async def run_server(self): # websocket server serve işlemleri
        async def handler(ws, path):
            try:
                async for message in ws:
                    await self.handle_message(ws, message)
            except Exception as e:
                print(f"{e}")
            finally: # thread bittiğinde aboneyi çıkart
                self.subscribers.discard(ws)

        server = await websockets.serve(handler, self.host, self.port) # sunucuyu başlat
        await server.wait_closed() # websocket kapanması için gerekli method

    # websocket handler
    async def handle_message(self, ws, message):
        msg = json.loads(message)
        msg_type = msg[0]

        # NOSTR basitleştirilmiş istekler REQ,EVENT,CLOSE
        if msg_type == "REQ":
            self.subscribers.add(ws)
            print("Abone eklendi.")

        elif msg_type == "EVENT":
            event = msg[1]
            print(f"Event alındı : {event}")
            await self.send_ok(ws, event["id"])
            await self.broadcast(event)

        elif msg_type == "CLOSE":
            self.subscribers.discard(ws)
            print("Abonelik kapatıldı.")

    # Abonelik başlatana OK isteği gönder -> NOSTR OK kısmına bakın
    async def send_ok(self, ws, event_id):
        await ws.send(json.dumps(["OK", event_id, True, ""]))

    # Mesajı yayınla abone olanlara -> tüm abone olanlara
    async def broadcast(self, event):
        for ws in self.subscribers.copy():
            try:
                await ws.send(json.dumps(["EVENT", event]))
            except Exception as e:
                print(f"{e}")
                self.subscribers.discard(ws)

# Relayi başlat
async def main():
    relay = Relay()
    await relay.run_server()

asyncio.run(main())