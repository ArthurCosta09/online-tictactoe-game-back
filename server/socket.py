import socketio
from server.controller import ConnectionController, MatchmakingController, PlayerselectController, GameMatchController

#* Create Socket.IO server
sio_server = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*'
)

sio_app = socketio.ASGIApp(
    socketio_server=sio_server,
    socketio_path='root'
)

#* Inicializar os controllers
connection_controller = ConnectionController(sio_server=sio_server) #* Responsável pela conexão do usuário ao servidor
matchmaking_controller = MatchmakingController(sio_server=sio_server) #* Responsável pela criação da partida
playerselect_controller = PlayerselectController(sio_server=sio_server)#* Responsável pela seleção do personagem
gamematch_controller = GameMatchController(sio_server=sio_server)#* Responsável pelas ações dentro da partida de cada sala

#* --- CONTROLE DE EVENTOS ---


#* Conectar ao servidor
@sio_server.on('connect')
async def connect(sid, environ, auth) -> None:
    return await connection_controller.handle_connect(sid, environ, auth)


#* Desconectar ao servidor
@sio_server.on('disconnect')
async def disconnect(sid, reason) -> None:
    return await connection_controller.handle_disconnect(sid, reason)


#* Buscar partida
@sio_server.on('find_match')
async def find_match(sid, data) -> None:
    return await matchmaking_controller.handle_find_match(sid, data)


#* Cancelar busca de partida
@sio_server.on('cancel_find_match')
async def cancel_find_match(sid, data) -> None:
    return await matchmaking_controller.handle_cancel_find_match(sid, data)


#* Alterar o personagem selecionado
@sio_server.on('player_change_char')
async def player_change_char(sid, data) -> None:
     return await playerselect_controller.handle_change_char(sid=sid, data=data)


#* Selecionar personagem (confirmar seleção)
@sio_server.on('player_select_char')
async def player_select_char(sid, data) -> None:
    return await playerselect_controller.handle_select_char(sid=sid, data=data)


#* Cancelar seleção de personagem caso o jogador saia durante a seleção do personagem (fazendo o oponente voltar ao menu inicial e buscar outra partida)
@sio_server.on('cancel_char_selection')
async def cancel_char_selection(sid) -> None:
    return await playerselect_controller.handle_player_exit_char_selection(sid=sid)


#* Movimento do jogador ao selecionar uma célula durante a inserção do X ou O
@sio_server.on('player_move')
async def player_move(sid, data) -> None:
    return await gamematch_controller.handle_player_move(sid=sid, data=data)


#* Alternar vez dos jogadores
@sio_server.on('player_turn')
async def player_turn(sid, data):
    return await gamematch_controller.handle_player_turn(sid=sid, data=data)