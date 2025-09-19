import asyncio
from utils import Client

# mesajı alan client

async def main():
    client_b = Client("Client B", send_messages=False)  # Sadece dinler
    await client_b.connect()

asyncio.run(main())