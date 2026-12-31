from channels.generic.websocket import AsyncJsonWebsocketConsumer

GROUP = "notifications"


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        if not self.scope["user"].is_authenticated:
            await self.close()
            return
        await self.channel_layer.group_add(GROUP, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(GROUP, self.channel_name)

    async def notify(self, event):
        await self.send_json({"message": event["message"], "detail": event["detail"]})
