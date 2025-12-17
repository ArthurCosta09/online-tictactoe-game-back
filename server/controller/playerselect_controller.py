from server import GameState

class PlayerselectController:
    """Classe que gerencia a escolha da extensão pelo jogador"""
    """
        Status requisição: 
        0 - Sucesso
        1 - Erro de sala 
        2 - Erro sid
        3 - Erro seleção de mesmo char
    """
    def __init__(self, sio_server):
        self.sio = sio_server
        self.game_state = GameState()
        

    async def handle_change_char(self, sid, data):
        """Função que lida com a mudança de extensão toda vez que o usuário clica na logo quando esta escolhendo para selecionar"""
        
        try:
            print(f"\n--- [DEBUG] INÍCIO DO CLIQUE ---")
            print(f"1. Quem clicou (SID): {sid}")

            # Encontrar sala do jogador
            room_id = self.game_state.get_player_room(sid=sid)

            print(room_id)

            if not room_id:
                return {'success': False, 'message': 'Sala não encontrada', 'status': 1}

            room = self.game_state.get_room(room_id=room_id)

            # AQUI É O PONTO CHAVE: Vamos ver quem diabos está nessa lista
            print(f"2. Lista de Jogadores na sala: {room['players']}")

            # Id da extensão selecionada
            new_char_id = data.get('char_id', -1)

            # Sid do oponente
            opponent_sid = self.game_state.get_opponent_sid(sid=sid, room_id=room_id)
            
            # Descobrir personagem do oponente selecionado
            opponent_current_char = room['player_chars'].get(opponent_sid, -1)

            # Obter personagem selecionado anteriormente pelo sid
            sid_current_char = room['player_chars'].get(sid, -1)

            # --- VALIDAÇÕES DE SEGURANÇA ---

            # DEBUG: Veja no terminal se os SIDs são diferentes
            print(f"Jogador {sid} quer char {new_char_id}. Oponente é {opponent_sid}")

            if opponent_sid == sid:
                print("ERRO CRÍTICO: Jogador e Oponente são o mesmo SID!")
                return {'success': False, 'message': 'Jogador e oponente são os mesmos', 'status': 2}
            

            # Verifica se o id foi recebido com sucesso
            if new_char_id == -1:
                return {'success': False, 'message': 'Id do personagem não identificado'}

            # Verifica se o jogador selecionou um personagem que o oponente ja selecionou
            if new_char_id == opponent_current_char:
                print(f"Bloqueado: Jogador {sid} tentou pegar o char {new_char_id} que é do oponente")
                return {'success': False, 'message': 'Oponente já selecionou!', 'status': 3}
            
            # Caso eu clique no personagem que ja tenho (evita spam)
            if new_char_id == sid_current_char:
                return {'success': True, 'status': 0}
            
            # --- FIM DAS VERIFICAÇÕES ---

            self.game_state.set_player_char_room(sid=sid, room_id=room_id, char_id=new_char_id)

            if opponent_sid and opponent_sid != sid:
                await self.sio.emit(
                    'opponent_change_char',
                    {
                        'opponent_char_id': new_char_id
                    },
                    to=opponent_sid
                )

            return {"success": True, 'status': 0}
        
        except:
            import traceback
            print("ERRO CRÍTICO NO PYTHON:")
            traceback.print_exc()
            return {'success': False, 'message': 'Erro interno no servidor', 'status': 1}
        
        
    async def handle_select_char(self, sid):
        room_id = self.game_state.sid_to_room.get(sid)

        # Caso não encontre a sala do jogador
        if not room_id:
            return
        
        room = self.game_state.get_room(room_id=room_id)

        # Obter oponente
        opponent_sid = self.game_state.get_opponent_sid(sid=sid, room_id=room_id)
        
        # Verificar se o jogador já selecionou o personagem
        if not room['player_ready'].get(sid) or room['player_ready'][sid] == False:
            room['player_ready'][sid] = True

        

        
        


