import socketio
from more_itertools import peekable

# Criar o socket.io server (servidor)
sio_server = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*'
)

sio_app = socketio.ASGIApp(
    socketio_server=sio_server,
    socketio_path='root'
)

# Salas virtuais do jogo
game_rooms = {} # {room_id: {'players': [sid1, sid2], 'player_names': [sid1_name, sid2_name], 'status': 'waiting' | 'full', board: [None]*9, 'player_char': {'player_1': int, 'player_2': int}}}
sid_to_room = {} # {sid: room_id}

"""
    EVENTS BÁSICOS DO SOCKETIO
"""

# Connect: responsável pela conexão dos clientes
@sio_server.on('connect') 
async def connect(sid, environ, auth):
    print(f'{sid} connected')


# Disconnect: responsável por desconectar os clientes
@sio_server.on('disconnect')
async def disconnect(sid, reason):
    if sid not in sid_to_room:
        print(f'O player {sid} não está em nenhuma sala. Ignorar comando de cancelar.')
        return

    if sid in sid_to_room:
        room_id = sid_to_room[sid]

        if room_id in game_rooms:
            room_data = game_rooms[room_id]

            if sid in room_data['players']:
                room_data['players'].remove(sid)

            if not room_data['players']:
                del game_rooms[room_id]

            elif len(room_data['players']) == 1:
                opponent_sid = room_data['players'][0]
                room_data['status'] = 'waiting'

                await sio_server.emit(
                    'opponent_left',
                    to=opponent_sid
                )
        print(game_rooms)
        await sio_server.emit(
            'cancel_search',
            to=sid
        )

        await sio_server.leave_room(sid=sid, room=room_id)

        del sid_to_room[sid]


@sio_server.on('find_match')
async def find_match(sid, data):
    if sid in sid_to_room:
        print(f"O Player {sid} já está em uma sala {sid_to_room[sid]}. Ignorar duplicata.")
        return

    # Verificar se há salas disponíveis
    available_room_id = next(
        (room_id for room_id, room_data in game_rooms.items() if room_data.get('status') == 'waiting' and room_id != sid),
        None
    )

    # Verificar se há salas existentes
    if available_room_id:
        # Adicionar o jogador a sala
        room_data = game_rooms[available_room_id]
        room_data['players'].append(sid)
        room_data['player_names'].append(data.get('name'))
        room_data['status'] = 'full'
        sid_to_room[sid] = available_room_id

        # Adicionar o SID a 'sala' real do SOCKET.IO
        await sio_server.enter_room(sid=sid, room=available_room_id)

        # Notificar os jogadores que o jogo começou
        player1_sid = room_data['players'][0]
        player2_sid = room_data['players'][1]

        # Obter nome dos jogadores
        player1_name = room_data['player_names'][0]
        player2_name = room_data['player_names'][1]

        print(f'Partida encontrada: {player1_sid} vs {player2_sid} em {available_room_id}')

        await sio_server.emit(
            'match_found', 
            {
                'room_id': available_room_id,
                'your_name': player1_name,
                'opponent_sid': player2_sid,
                'opponent_name': player2_name,
                'start_game': True,
                'first_move': True
            },
            to=player1_sid
        )

        await sio_server.emit(
            'match_found', 
            {
                'room_id': available_room_id,
                'your_name': player2_name,
                'opponent_sid': player1_sid,
                'opponent_name': player1_name,
                'start_game': True,
                'first_move': False
            },
            to=player2_sid
        )
    else: # Criar uma nova sala caso não haja salas disponíveis
        # Criar novo room_id
        new_game_room_id = sid

        # Criar nova sala
        game_rooms[new_game_room_id] = {
            'players': [sid],
            'player_names': [data.get('name')],
            'status': 'waiting',
            'board': [None]*9
        }

        # Inserir mapeamento da sala
        sid_to_room[sid] = new_game_room_id

        # Juntar o SID a sala do jogo
        await sio_server.enter_room(sid=sid, room=new_game_room_id)

        print(f'Jogador {sid} criou uma nova sala {new_game_room_id} e esperando para a próxima partida')

        await sio_server.emit(
            'waiting_opponent',
            {
                'room_id': new_game_room_id,
                'start_game': False
            },
            to=sid
        )
        print(game_rooms)

@sio_server.on('cancel_find_match')
async def cancel_find_match(sid, data):
    if sid not in sid_to_room:
        print(f'O player {sid} não está em nenhuma sala. Ignorar comando de cancelar.')
        return

    if sid in sid_to_room:
        room_id = sid_to_room[sid]

        if room_id in game_rooms:
            room_data = game_rooms[room_id]

            if sid in room_data['players']:
                room_data['players'].remove(sid)
                room_data['player_names'].remove(data.get('name'))

            if not room_data['players']:
                del game_rooms[room_id]

            elif len(room_data['players']) == 1:
                opponent_sid = room_data['players'][0]
                room_data['status'] = 'waiting'

                if opponent_sid in sid_to_room:
                    del sid_to_room[opponent_sid]

                await sio_server.emit(
                    'opponent_left',
                    to=opponent_sid
                ) 

        if sid in sid_to_room:
            del sid_to_room[sid]

        await sio_server.emit(
            'cancel_search',
            to=sid
        )

        await sio_server.leave_room(sid=sid, room=room_id)