## Tic-Tac-Toe Game Server

A RESTful backend service for a multiplayer Tic-Tac-Toe game built with Python, Flask, and PostgreSQL. Implements user authentication, game state management, and support for player-vs-player and player-vs-computer modes.


### Project Overview

This project is a backend implementation of a Tic-Tac-Toe game with a REST API. It demonstrates key backend development concepts:

- Web application development with Flask
- Database integration using PostgreSQL and SQLAlchemy
- User authentication via login/password (Basic Auth)
- Game state management and logic
- Multiplayer session management


### Key Concepts

- REST API design and implementation
- Basic authentication with login and password
- Relational database management with PostgreSQL
- ORM abstraction using SQLAlchemy
- State machine implementation for game logic
- Middleware for request validation


### Technology Stack

| Component        | Technology        |
| ------------------| -------------------|
| Language         | Python 3.x        |
| Web Framework    | Flask             |
| Database         | PostgreSQL        |
| ORM              | SQLAlchemy        |
| Containerization | Docker (optional) |


### Features

#### 1. Database Integration
- PostgreSQL connection via SQLAlchemy
- Persistent storage replacing in-memory storage
- Models with database annotations for persistence

#### 2. User Authentication System
- User model with UUID, login, and password fields
- SignUpRequest model for registration data
- Authentication service with registration and login methods
- Basic Auth with Base64 encoding for credentials
- Authorization controller with protected and public routes
- UserAuthenticator middleware:
  - Validates login credentials
  - Returns 401 Unauthorized on validation failure
  - Allows public access only to registration and login endpoints

#### 3. Multiplayer Game Logic
- Game states: Waiting, In Progress, Draw, Win
- Player symbol assignment (X and O)
- Win detection algorithm using state management
- Game session management endpoints:
  - Create new game (vs player or computer)
  - List available games
  - Join existing game
  - Retrieve current game state
  - Update game moves
  - Get user information by UUID

