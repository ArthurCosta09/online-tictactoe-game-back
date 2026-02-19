import uvicorn
from fastapi import FastAPI
from server.socket import sio_app

app = FastAPI()
app.mount('/', app=sio_app)


if __name__ == '__main__':
    #* uvicorn.run('main:app', reload=True)
    uvicorn.run('main:app', host="0.0.0.0", port=8000)
