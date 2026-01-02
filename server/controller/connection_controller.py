from server import GameState
from socketio import AsyncServer

class ConnectionController:
    """Handles player connections and disconnections"""
    
    def __init__(self, sio_server: AsyncServer):
        self.sio = sio_server
        self.game_state = GameState()

    
    async def handle_connect(self, sid, environ, auth):
        """Handle player connection"""
        print(f'{sid} connected')
        
    
    async def handle_disconnect(self, sid, reason):
        """Handle player disconnection"""
        if not self.game_state.is_player_in_room(sid):
            print(f'Player {sid} is not in any room. Ignoring disconnect.')
            return
        
        room_id = self.game_state.get_player_room(sid)
        result = self.game_state.remove_player_from_room(sid)
        
        if result:
            # Notify opponent if they exist
            if result['opponent_sid']:
                await self.sio.emit('opponent_left', to=result['opponent_sid'])
            
            # Notify the disconnecting player
            await self.sio.emit('cancel_search', to=sid)
            
            # Leave the Socket.IO room
            await self.sio.leave_room(sid=sid, room=room_id)
            
            print(f'Player {sid} disconnected from room {room_id}')
            print(f'Current rooms: {self.game_state.game_rooms}')