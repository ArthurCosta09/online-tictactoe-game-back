class GameState:
    """Classe Singleton que gerencia as salas e sessões dos jogadores"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GameState, cls).__new__(cls)
            cls._instance.game_rooms = {}
            cls._instance.sid_to_room = {}
        return cls._instance
    
    
    def get_room(self, room_id):
        """Obter a sala pelo room_id"""
        return self.game_rooms.get(room_id)
    
    
    def get_opponent_sid(self, sid, room_id):
        """Obter o sid do oponente"""
        room = self.get_room(room_id=room_id)

        if not room:
            return None
        
        players = room['players']

        if len(players) < 2:
            return None

        for player_sid in players:
            if player_sid != sid:
                return player_sid
            
            
    def get_player_room(self, sid):
        """Obter o id da sala do jogador"""
        return self.sid_to_room.get(sid)
    
    
    def set_player_char_room(self, sid, room_id, char_id):
        """Alterar o id do personagem do jogador"""
        room = self.get_room(room_id=room_id)

        if room:
            room['player_chars'][sid] = char_id

    
    def create_room(self, room_id, player_sid, player_name):
        """Criar nova sala"""
        self.game_rooms[room_id] = {
            'players': [player_sid],
            'player_names': [player_name],
            'status': 'waiting',
            'board': [None] * 9,
            'player_chars': {
                player_sid: None
            },
            'player_ready': {},
            'in_game': False
        }
        self.sid_to_room[player_sid] = room_id
        return self.game_rooms[room_id]
    
    
    def add_player_to_room(self, room_id, player_sid, player_name):
        """Adicionar jogador a uma sala existente"""
        if room_id in self.game_rooms:
            room = self.game_rooms[room_id]

            if player_sid in room['players']:
                self.sid_to_room[player_sid] = room_id
                return room
            
            if len(room['players']) >= 2:
                return None
            
            if len(room['players']) == 2:
                room['status'] = 'full'
            
            room['players'].append(player_sid)
            room['player_names'].append(player_name)
            room['player_chars'][player_sid] = None
            self.sid_to_room[player_sid] = room_id
            return room
        return None
    
    
    def remove_player_from_room(self, sid):
        """Remover jogador da sala"""
        if sid not in self.sid_to_room:
            return None
        
        room_id = self.sid_to_room[sid]
        room = self.game_rooms.get(room_id)
        
        if not room:
            return None
        
        # Remover jogadores da sala
        if sid in room['players']:
            player_idx = room['players'].index(sid)
            room['players'].remove(sid)
            if player_idx < len(room['player_names']):
                room['player_names'].pop(player_idx)
        
        # Limpar salas vazias
        if not room['players']:
            del self.game_rooms[room_id]
            del self.sid_to_room[sid]
            return {'room_deleted': True, 'opponent_sid': None}
        
        # Atualizar status da sala caso haja somente um jogador na sala
        elif len(room['players']) == 1:
            room['status'] = 'waiting'
            opponent_sid = room['players'][0]
            del self.sid_to_room[sid]
            return {'room_deleted': False, 'opponent_sid': opponent_sid}
        
        del self.sid_to_room[sid]
        return {'room_deleted': False, 'opponent_sid': None}
    
    
    def remove_room(self, sid):
        room_id = self.sid_to_room[sid]
        del self.game_rooms[room_id]

    
    def find_available_room(self, exclude_sid=None):
        """Encontrar uma sala disponível"""
        for room_id, room_data in self.game_rooms.items():
            if room_data.get('status') == 'waiting' and exclude_sid not in room_data.get("players"):
                return room_id
        return None
    
    
    def is_player_in_room(self, sid):
        """Verifica se o jogador já esta em alguma sala"""
        return sid in self.sid_to_room