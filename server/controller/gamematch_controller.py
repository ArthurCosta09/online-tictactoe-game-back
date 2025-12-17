from server import GameState

class GamematchController:
    """Handles player match during the gameplay"""
    def __init__(self, sio_server):
        self.sio = sio_server
        self.game_state = GameState()

    