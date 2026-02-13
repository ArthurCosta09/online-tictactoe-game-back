from server import GameState
from socketio import AsyncServer

class MatchmakingController:
    """Handles matchmaking logic for finding and creating games"""
    
    def __init__(self, sio_server: AsyncServer):
        self.sio = sio_server
        self.game_state = GameState()


    def _find_compatible_room(self, exclude_sid, player_name):
        """Find a room where the opponent name is not equal to player name"""
        target_name = player_name.strip().lower()

        for room_id, room_data in self.game_state.game_rooms.items():
            if room_data.get('status') != 'waiting':
                continue

            if exclude_sid in room_data.get('players', []):
                continue

            if room_data.get('player_names'):
                host_name = room_data['player_names'][0]
                host_name_clean = host_name.strip().lower()

                if host_name_clean == target_name:
                    print(f"[Matchmaking] Ignorando sala {room_id}: Conflito de nome '{host_name}'")
                    continue
            
            return room_id 
        
        return None
    
    
    async def handle_find_match(self, sid, data):
        """Handle player request to find a match"""
        # Check if player is already in a room
        if self.game_state.is_player_in_room(sid):
            print(f"Player {sid} is already in room {self.game_state.get_player_room(sid)}. Ignoring duplicate.")

            if self.game_state.is_player_in_room(sid=sid):
                old_room_id = self.game_state.get_player_room(sid=sid)

                result = self.game_state.remove_player_from_room(sid=sid)

                await self.sio.leave_room(sid=sid, room=old_room_id)

                if result and result.get('opponent_sid'):
                    await self.sio.emit('opponent_left', to=result['opponent_sid'])

        player_name = data.get('name', 'Unknown')
        
        # Try to find an available room
        available_room_id = self._find_compatible_room(exclude_sid=sid, player_name=player_name)
        
        if available_room_id:
            # Join existing room
            await self._join_existing_room(sid, player_name, available_room_id)
        else:
            # Create new room
            await self._create_new_room(sid, player_name)

    
    async def _join_existing_room(self, sid, player_name, room_id):
        """Join an existing waiting room"""
        try:
            room = self.game_state.add_player_to_room(room_id, sid, player_name)
            
            if not room:
                print(f'Failed to add player {sid} to room {room_id}')
                return
            
            # Add player to Socket.IO room
            await self.sio.enter_room(sid=sid, room=room_id)
            
            # Get player information
            player1_sid = room['players'][0]
            player2_sid = room['players'][1]
            player1_name = room['player_names'][0]
            player2_name = room['player_names'][1]
            
            print(f'Match found: {player1_sid} vs {player2_sid} in {room_id}')
            
            # Notify both players
            await self.sio.emit(
                'match_found',
                {
                    'your_name': player1_name,
                    'sid': player1_sid,
                    'opponent_sid': player2_sid,
                    'opponent_name': player2_name,
                    'first_move': True
                },
                to=player1_sid
            )
            
            await self.sio.emit(
                'match_found',
                {
                    'your_name': player2_name,
                    'sid': player2_sid,
                    'opponent_sid': player1_sid,
                    'opponent_name': player1_name,
                    'first_move': False
                },
                to=player2_sid
            )

            room['status'] = 'full'
        except Exception as e:
            import traceback
            print(f"[ERRO _join_existing_room]: {e}")
            traceback.print_exc()
        
    
    async def _create_new_room(self, sid, player_name):
        """Create a new room and wait for opponent"""
        new_room_id = f"room_{sid}"
        self.game_state.create_room(new_room_id, sid, player_name)
        
        # Join Socket.IO room
        await self.sio.enter_room(sid=sid, room=new_room_id)
        
        print(f'Player {sid} created new room {new_room_id} and waiting for opponent')
        
        # Notify player they are waiting
        await self.sio.emit(
            'waiting_opponent',
            {
                'room_id': new_room_id,
                'start_game': False
            },
            to=sid
        )
        
        print(f'Current rooms: {self.game_state.game_rooms}')
    
    async def handle_cancel_find_match(self, sid, data):
        """Handle player canceling matchmaking"""
        if not self.game_state.is_player_in_room(sid):
            print(f'Player {sid} is not in any room. Ignoring cancel command.')
            return
        
        room_id = self.game_state.get_player_room(sid)
        result = self.game_state.remove_player_from_room(sid)
        
        if result:
            # Notify opponent if they exist
            if result['opponent_sid']:
                await self.sio.emit('opponent_left', to=result['opponent_sid'])
            
            # Notify the canceling player
            await self.sio.emit('cancel_search', to=sid)
            
            # Leave Socket.IO room
            await self.sio.leave_room(sid=sid, room=room_id)
            
            print(f'Player {sid} canceled matchmaking in room {room_id}')