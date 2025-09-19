# utils.py
import hashlib
import json
import asyncio
import websockets

# Basit NOSTR event yapısı
class Event:
    def __init__(self, content, sig="demo-signature"):
        self.content = content
        self.sig = sig
        self.id = hashlib.sha256(content.encode()).hexdigest()
    
    def to_dict(self):
        return {"id": self.id, "content": self.content, "sig": self.sig}

# Client classı 
class Client:
    def __init__(self, name, ws_address="ws://localhost:8765", send_messages=True):
        self.name = name # client ismi
        self.ws_address = ws_address # relay websocket
        self.send_messages = send_messages # mesaj gönderme aktif mi 
 
    async def connect(self): # websocket connect işlemleri
        async with websockets.connect(self.ws_address) as ws:
            self.websocket = ws
            await self.subscribe("sub1") # relaye abone ol

            tasks = [self.receive()]
            if self.send_messages:
                tasks.append(self.input_loop())

            await asyncio.gather(*tasks)

    async def subscribe(self, sub_id): # abone olma websocket işlemleri
        await self.websocket.send(json.dumps(["REQ", sub_id]))

    async def send_event(self, content): # event gönderme websocket işlemleri
        event = Event(content)
        await self.websocket.send(json.dumps(["EVENT", event.to_dict()]))

    async def input_loop(self): # websocket alma ve yollama threadleri
        while True:
            content = input(f"{self.name}: ")
            if content.lower() == "close":
                await self.websocket.send(json.dumps(["CLOSE", "sub1"]))
                await self.websocket.close()
                print(f"{self.name} bağlantıyı kapattı")
                break
            else:
                await self.send_event(content)

    async def receive(self): # mesaj alma websocket işlemleri
        async for message in self.websocket:
            msg = json.loads(message)
            msg_type = msg[0]

            if msg_type == "OK":
                print(f"{self.name} -> Mesaj relay tarafından kabul edildi: {msg[1]}")
            elif msg_type == "EVENT":
                event_data = msg[1]
                if isinstance(event_data, str):
                    event_data = json.loads(event_data)
                print(f"{self.name} -> Yeni mesaj alındı: {event_data['content']}")

