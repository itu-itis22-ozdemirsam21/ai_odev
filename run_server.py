from app.state import AppState
from app.dashboard import run_dashboard_server

if __name__ == "__main__":
    state = AppState()
    run_dashboard_server(state, port=3600)
