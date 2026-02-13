from server import GameState
from socketio import AsyncServer

class PlayerselectController:
    """Classe que gerencia a escolha da extensão pelo jogador"""
    """
        Status requisição: 
        0 - Sucesso
        1 - Erro de sala 
        2 - Erro sid
        3 - Erro seleção de mesmo char
    """
    def __init__(self, sio_server: AsyncServer):
        self.sio = sio_server
        self.game_state = GameState()
        

    async def handle_change_char(self, sid, data):
        """Função que lida com a mudança de extensão toda vez que o usuário clica na logo quando esta escolhendo para selecionar"""
        
        try:
            # Encontrar sala do jogador
            room_id = self.game_state.get_player_room(sid=sid)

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
        
        
    async def handle_select_char(self, sid, data):
        try:
            room_id = self.game_state.sid_to_room.get(sid)
            char_id = data.get('char_id')

            # Caso não encontre a sala do jogador
            if not room_id:
                return
            
            room = self.game_state.get_room(room_id=room_id)

            # Verificar se há estas chaves para validar a mudança de personagem
            if 'player_ready' not in room:
                room['player_ready'] = {}
            if 'player_chars' not in room:
                room['player_chars'] = {}

            # Obter oponente
            opponent_sid = self.game_state.get_opponent_sid(sid=sid, room_id=room_id)

            if not room['player_ready'].get(sid):
                room['player_ready'][sid] = True
                room["player_chars"][sid] = char_id

                # Avisa o oponente que eu estou pronto
                if opponent_sid:
                    await self.sio.emit(
                        'opponent_select_char',
                        {
                            'opponent_char_id': char_id,
                            'is_selected': True
                        },
                        to=opponent_sid
                    )

                # Avisa pra mim mesmo que estou pronto (confirmar com o front-end)
                await self.sio.emit(
                    'char_selected_success',
                    {
                        'char_id': char_id,
                        'is_selected': True
                    },
                    to=sid
                )
            
            # Verificar se o jogador já selecionou o personagem
            if not room['player_ready'].get(sid):
                room['player_ready'][sid] = True
                room["player_chars"][sid] = char_id

                await self.sio.emit(
                    'opponent_select_char',
                    {
                        'opponent_char_id': char_id,
                        'is_selected': True
                    },
                    to=opponent_sid
                )

                await self.sio.emit(
                    'char_selected_success',
                    {
                        'char_id': char_id,
                        'is_selected': True
                    },
                    to=sid
                )

            player_is_ready = room['player_ready'].get(sid)
            opponent_is_ready = room['player_ready'].get(opponent_sid) if opponent_sid else False

            if player_is_ready and opponent_is_ready:
                if player_is_ready and opponent_is_ready:
                    print(f"INICIANDO PARTIDA na sala {room_id}")
                    
                    # Envia sinal de início para a SALA inteira
                    await self.sio.emit(
                        'starting_match',
                        {'start_game': True},
                        room=room_id
                    )

                    # Envia dados finais dos personagens para garantir sincronia
                    # Para MIM
                    await self.sio.emit(
                        'player_char_selection',
                        {
                            'player_char': room['player_chars'][sid],
                            'opponent_char': room['player_chars'][opponent_sid]
                        },
                        to=sid
                    )

                    # Para o OPONENTE
                    await self.sio.emit(
                        'player_char_selection',
                        {
                            'player_char': room['player_chars'][opponent_sid],
                            'opponent_char': room['player_chars'][sid]
                        },
                        to=opponent_sid
                    )

                    room['in_game'] = True
                
                return {'success': True}
        except Exception as e:
            import traceback
            print("ERRO FATAL NO HANDLE_SELECT_CHAR:")
            traceback.print_exc()
            return {'success': False}


    async def handle_player_exit_char_selection(self, sid):
        room_id = self.game_state.get_player_room(sid=sid)

        #* Remove o sid da sala (como vai restar so ele na sala, então a sala será removida e o oponente sera levado ao menu)
        result = self.game_state.remove_player_from_room(sid=sid)

        #* Remover o sid da sala do socketio caso a sala tenha sido removida no game_state
        if result and result['room_deleted']:
            await self.sio.leave_room(sid=sid, room=room_id)
            await self.sio.close_room(room=room_id)

            print("Room removed: ", room_id)
