import asyncio
from utils import Client

# mesaj yazan client

async def main():
    client_a = Client("Client A", send_messages=True)
    await client_a.connect()

asyncio.run(main())