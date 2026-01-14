from server import GameState
from socketio import AsyncServer

class GameMatchController:
    """Handles player match during the gameplay"""
    def __init__(self, sio_server: AsyncServer):
        self.sio = sio_server
        self.game_state = GameState()

        self.win_conditions = [
            [0, 1, 2],
            [3, 4, 5],
            [6, 7, 8],
            [0, 3, 6],
            [1, 4, 7],
            [2, 5, 8],
            [0, 4, 8],
            [2, 4, 6]
        ]

    
    async def handle_player_move(self, sid, data):
        room_id = self.game_state.get_player_room(sid=sid)
        room = self.game_state.get_room(room_id=room_id)
        opponent_sid = self.game_state.get_opponent_sid(sid=sid, room_id=room_id)

        game_board = room['board']

        #* --- DADOS OBTIDOS ---
        #* Id escolhido pelo jogador
        player_id = data.get('idx', None)

        #* Nome do jogador
        player_name = data.get('playerName', None)

        #* Quantidade de células restantes
        left_cells = data.get('leftCells', 9)

        #* Verificar se o id do tabuleiro ja não esta preenchido
        if (player_id is not None and player_name is not None) and not game_board[player_id]:
            game_board[player_id] = f'{player_name}'

            print(data)

            await self.sio.emit(
                'opponent_move',
                data,
                to=opponent_sid
            )

            #* Filtrar as condições de ganhar o jogo de acordo com o id do player
            filter_win_conditions = filter(
                lambda cond: player_id in cond,
                self.win_conditions
            )

            #* Verificar o resultado do turno do jogador
            for cond in filter_win_conditions:
                a = game_board[cond[0]]
                b = game_board[cond[1]]
                c = game_board[cond[2]]

                #* Verificar se as células estão vazias
                if a == '' and b == '' and c == '':
                    continue

                #* Condição de vitoria se as três células forem iguais
                if (a == b) and (b == c):
                    await self.sio.emit(
                        'match_result',
                        {
                            'win_match': True,
                            'is_tie': False
                        },
                        to=sid
                    )

                    await self.sio.emit(
                        'match_result',
                        {
                            'win_match': False,
                            'is_tie': False
                        },
                        to=opponent_sid
                    )

                    break

                #* Condição de empate
                if left_cells < 1 and ((a != b) and (b != c)):
                    await self.sio.emit(
                        'match_result',
                        {
                            'win_match': False,
                            'is_tie': True
                        },
                        room=room_id
                    )

                    break



    async def handle_player_turn(self, sid, data):
        room_id = self.game_state.get_player_room(sid=sid)
        opponent_sid = self.game_state.get_opponent_sid(sid=sid, room_id=room_id)

        print("Turn active")

        #* Enviar as informações da troca de oponentes
        await self.sio.emit(
            'set_turn',
            data,
            to=opponent_sid
        )
        

    