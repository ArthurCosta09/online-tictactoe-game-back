import socketio
from server.controller import ConnectionController, MatchmakingController, PlayerselectController

# Create Socket.IO server
sio_server = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*'
)

sio_app = socketio.ASGIApp(
    socketio_server=sio_server,
    socketio_path='root'
)

# Inicializar os controllers
connection_controller = ConnectionController(sio_server=sio_server)
matchmaking_controller = MatchmakingController(sio_server=sio_server)
playerselect_controller = PlayerselectController(sio_server=sio_server)

# Registrar o controle de eventos
@sio_server.on('connect')
async def connect(sid, environ, auth):
    await connection_controller.handle_connect(sid, environ, auth)

@sio_server.on('disconnect')
async def disconnect(sid, reason):
    await connection_controller.handle_disconnect(sid, reason)

@sio_server.on('find_match')
async def find_match(sid, data):
    await matchmaking_controller.handle_find_match(sid, data)

@sio_server.on('cancel_find_match')
async def cancel_find_match(sid, data):
    await matchmaking_controller.handle_cancel_find_match(sid, data)

@sio_server.on('player_change_char')
async def player_change_char(sid, data):
    return await playerselect_controller.handle_change_char(sid=sid, data=data)