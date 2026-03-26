# Online TicTacToe Game Back-End

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/ArthurCosta09/tictactoe-pi-backend/blob/main/LICENSE)

![Hostinger](https://img.shields.io/badge/hostinger-%23673DE6.svg?style=for-the-badge&logo=hostinger&logoColor=white)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-009639?style=for-the-badge&logo=nginx&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Socket.io](https://img.shields.io/badge/Socket.io-black?style=for-the-badge&logo=socket.io&badgeColor=010101)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)

This project is the back-end service and game server for the custom online multiplayer Tic-Tac-Toe game. It handles real-time player communication, matchmaking, and game state logic using a containerized architecture.

This repository is strictly the back-end infrastructure. The React front-end application can be found [here](https://github.com/ArthurCosta09/tictactoe-pi-frontend).

## Table of Content

- [About](#about)
- [Purpose](#purpose)
- [Tech Stack](#tech-stack)
- [Architecture & Deployment](#architecture--deployment)
- [Installation & Setup](#installation--setup)
- [Contributing](#contributing)
- [License](#license)

## About

The Tic-Tac-Toe Game is a project developed by students at the Universidade Federal de Uberlândia (UFU) in Patos de Minas. The project is part of the Integrative Project discipline in the Electronic and Telecommunications Engineering graduation.

The Integrative Project is a discipline that serves to articulate teaching, research, and outreach with the goal of enabling a transformative relationship between the university and society in the form of projects linked to the areas of Electronic Engineering and Telecommunications.

This server-side application was developed as part of the Integrative Project for the Electronic and Telecommunications Engineering undergraduate program at Universidade Federal de Uberlândia (UFU).

The primary responsibility of this back-end is to provide a reliable, real-time connection between players. It ensures that game states are synchronized instantly across different clients without data loss, managing concurrent matches and validating game rules.

## Purpose

The main purpose was to integrate the knowledge acquired throughout the course, allowing the student to solidify their knowledge within a practical, innovative, and entrepreneurial context. Furthermore, the project was extremely important for consolidating our hard skills in the chosen technologies.

Moreover, the game was developed by promoting the undergraduate course to the external community. Instead of playing with X or O, the player is free to choose the character they will play, which in this case would be one of the college's extension activities. e.g. Atlética vs Inovatos.

## Tech Stack

- **Core Language:** Python 3
- **Framework:** FastAPI
- **Real-Time Communication:** Socket.IO
- **Containerization:** Docker
- **Deployment & Reverse Proxy:** Nginx, Hostinger VPS

## Architecture & Deployment

The back-end API and Socket server are engineered for performance and portability. The application is built with **FastAPI** wrapping the **Socket.IO** server, and the entire environment is containerized using **Docker**.

The container is hosted on a **Hostinger Virtual Private Server (VPS)**. To handle incoming traffic securely and efficiently, we implemented **Nginx** as a reverse proxy. It manages the connection upgrades required for Sockets and routes requests to our Docker container, ensuring low latency and stable multiplayer matches.

_Note: The VPS configuration, routing, and deployment processes were executed collaboratively with the assistance of team member [Daniel Oliveira](https://github.com/daniel-oliv)._

## Installation & Setup

### Prerequisites

- **Docker** and **Docker Compose** installed on your machine.
- _(Optional)_ **Python 3.12.4+** if you wish to run the project without containers.

### Running with Docker (Recommended)

1. Clone the repository:

```bash
git clone git@github.com:ArthurCosta09/tictactoe-pi-backend.git
```

2. Navigate to the project directory:

```bash
cd tictactoe-pi-backend
```

3. Build the Docker image and start the container:

```bash
docker build -t tictactoe-backend .
docker run -d -p 8000:8000 tictactoe-backend
```

_Note: Ensure the mapped port in the docker run command matches the port exposed in your Dockerfile and expected by your front-end._

### Running Locally (Without Docker)

If you prefer to run the application directly on your machine using a virtual environment:

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the FastAPI server via Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Contributing

I would like to thank the team for all the work they put into developing this project. Without them, this would not have been possible.

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/Alfred-Mota">
        <img src="https://github.com/Alfred-Mota.png" width="100px;" alt="Alfred-Mota" style="border-radius: 50%; border: 2px solid #fff; box-shadow: 0 4px 8px rgba(0,0,0,0.2);"/><br>
        <sub><b>Alfred Mota</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/anacarolyyneribeiro-oss">
        <img src="https://github.com/anacarolyyneribeiro-oss.png" width="100px;" alt="Ana Carolyne Ribeiro"/ style="border-radius: 50%; border: 2px solid #fff; box-shadow: 0 4px 8px rgba(0,0,0,0.2);"><br>
        <sub><b>Ana Carolyne Ribeiro</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/crdgabriel">
        <img src="https://github.com/crdgabriel.png" width="100px;" alt="Gabriel Campos" style="border-radius: 50%; border: 2px solid #fff; box-shadow: 0 4px 8px rgba(0,0,0,0.2);"/><br>
        <sub><b>Gabriel Campos</b></sub>
      </a>
    </td>
  </tr>
  <tr>
    <td align="center">
      <a href="https://github.com/daniel-oliv">
        <img src="https://github.com/daniel-oliv.png" width="100px;" alt="Daniel Oliveira"/ style="border-radius: 50%; border: 2px solid #fff; box-shadow: 0 4px 8px rgba(0,0,0,0.2);"><br>
        <sub><b>Daniel Oliveira</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/engenheirojuliocezar">
        <img src="https://github.com/engenheirojuliocezar.png" width="100px;" alt="Prof. Dr. Júlio Cesar Coelho" style="border-radius: 50%; border: 2px solid #fff; box-shadow: 0 4px 8px rgba(0,0,0,0.2);"/><br>
        <sub><b>Prof. Dr. Júlio Cesar Coelho</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/guilhermespinola">
        <img src="https://github.com/guilhermespinola.png" width="100px;" alt="Guilherme Spinola" style="border-radius: 50%; border: 2px solid #fff; box-shadow: 0 4px 8px rgba(0,0,0,0.2);"/><br>
        <sub><b>Guilherme Spinola</b></sub>
      </a>
    </td>
  </tr>
</table>

## License

**[MIT](https://github.com/ArthurCosta09/tictactoe-pi-backend/blob/main/LICENSE)** :copyright: Arthur Nazário da Costa
