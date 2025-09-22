import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message
from asgiref.sync import sync_to_async

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):   # connect method( when a client request is made)
        self.room_group_name = 'chatroom'
        await self.channel_layer.group_add(   # messaging manager (bradcastinga and passing)
            self.room_group_name,
            self.channel_name
        )
        await self.accept()   # Accpets connection 

    async def disconnect(self, close_code):   # Disconnection method
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):   # Method to receive chats
        text_data_json = json.loads(text_data)   # deserialize to a python dictionary
        message = text_data_json['message']
        username = text_data_json.get('username', 'Anonymous')

        # Saving the message to DB and obtaining the timestamp
        timestamp = await self.save_message(username, message)

        # Broadcasting to the group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': username,
                'timestamp': timestamp
            }
        )

    async def chat_message(self, event):
        message = event['message']
        username = event['username']
        timestamp = event['timestamp']

        await self.send(text_data=json.dumps({
            'message': message,
            'username': username,
            'timestamp': timestamp
        }))

    @sync_to_async
    def save_message(self, username, message):
        msg = Message.objects.create(username=username, content=message)
        return msg.timestamp.strftime("%Y-%m-%d %H:%M:%S")


    

    


   