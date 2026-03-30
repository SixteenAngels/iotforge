import json
from channels.generic.websocket import AsyncWebsocketConsumer

class DeviceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.device_id = self.scope["url_route"]["kwargs"]["device_id"]
        await self.channel_layer.group_add(f"device_{self.device_id}", self.channel_name)
        await self.accept()
    async def disconnect(self, code):
        await self.channel_layer.group_discard(f"device_{self.device_id}", self.channel_name)
    async def device_update(self, event):
        await self.send(text_data=json.dumps(event["data"]))
