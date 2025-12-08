class GameState:
    """Singleton class to manage game rooms and player sessions"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GameState, cls).__new__(cls)
            cls._instance.game_rooms = {}
            cls._instance.sid_to_room = {}
        return cls._instance
    
    def get_room(self, room_id):
        """Get room data by room_id"""
        return self.game_rooms.get(room_id)
    
    def get_player_room(self, sid):
        """Get room_id for a player"""
        return self.sid_to_room.get(sid)
    
    def create_room(self, room_id, player_sid, player_name):
        """Create a new game room"""
        self.game_rooms[room_id] = {
            'players': [player_sid],
            'player_names': [player_name],
            'status': 'waiting',
            'board': [None] * 9
        }
        self.sid_to_room[player_sid] = room_id
        return self.game_rooms[room_id]
    
    def add_player_to_room(self, room_id, player_sid, player_name):
        """Add a player to an existing room"""
        if room_id in self.game_rooms:
            room = self.game_rooms[room_id]
            room['players'].append(player_sid)
            room['player_names'].append(player_name)
            room['status'] = 'full'
            self.sid_to_room[player_sid] = room_id
            return room
        return None
    
    def remove_player_from_room(self, sid):
        """Remove a player from their room"""
        if sid not in self.sid_to_room:
            return None
        
        room_id = self.sid_to_room[sid]
        room = self.game_rooms.get(room_id)
        
        if not room:
            return None
        
        # Remove player from room
        if sid in room['players']:
            player_idx = room['players'].index(sid)
            room['players'].remove(sid)
            if player_idx < len(room['player_names']):
                room['player_names'].pop(player_idx)
        
        # Clean up empty rooms
        if not room['players']:
            del self.game_rooms[room_id]
            del self.sid_to_room[sid]
            return {'room_deleted': True, 'opponent_sid': None}
        
        # Update room status if only one player left
        elif len(room['players']) == 1:
            room['status'] = 'waiting'
            opponent_sid = room['players'][0]
            del self.sid_to_room[sid]
            return {'room_deleted': False, 'opponent_sid': opponent_sid}
        
        del self.sid_to_room[sid]
        return {'room_deleted': False, 'opponent_sid': None}
    
    def find_available_room(self, exclude_sid=None):
        """Find a room that is waiting for players"""
        for room_id, room_data in self.game_rooms.items():
            if room_data.get('status') == 'waiting' and room_id != exclude_sid:
                return room_id
        return None
    
    def is_player_in_room(self, sid):
        """Check if a player is already in a room"""
        return sid in self.sid_to_room