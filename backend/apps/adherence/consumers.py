import json
from channels.generic.websocket import AsyncWebsocketConsumer

class VerificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope['user']
        if self.user.is_authenticated and self.user.role == 'caregiver':
            await self.channel_layer.group_add(f"caregiver_{self.user.id}", self.channel_name)
            await self.accept()
        else:
            await self.close()

    async def receive(self, text_data):
        data = json.loads(text_data)
        # handle approve/reject
        # send update to patient