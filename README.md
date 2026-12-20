# BlueBubble — iMessage-style chat app

BlueBubble is a Python application built with the Flet framework. It recreates an iMessage-inspired chat interface and includes interactive chat controls and mini-games.

## Features

- Switch between sample contacts
- Send sample messages and switch between sender/reply modes
- Message delivery/read indicators
- Add contacts and clear conversations
- Emoji shortcuts
- Tic-Tac-Toe and Rock Paper Scissors mini-games

## Built with

- Python
- Flet

## Run locally

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Run in a browser: `flet run --web main.py`

## Publish as a static website

This project is configured for Flet's static publishing workflow. Run:

```bash
flet publish main.py --distpath dist
flet serve dist
```

Flet packages the app to run in the visitor's browser using Pyodide. The included `vercel.json` tells Vercel to install Flet, publish the app, and serve the `dist` directory.

## Important project scope

This is an interactive front-end/demo. Sample contacts and messages are held in memory; they are not shared between users and are not saved to a database. It does not yet include user accounts, a backend, or real-time messaging.

## Author

Created as a Python/Flet application development project.
