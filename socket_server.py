import socket
from datetime import datetime
from stock_db import firebase_db as db

HOST = "127.0.0.1"   # localhost: only this computer can connect
PORT = 5050          # any free port above 1024 works

def handle_request(request):
    parts = request.split()
    if not parts:
        return "ERROR empty request"

    command = parts[0].upper()
    args = parts[1:]

    try:
        if command == "LIST":
            tickers = db.get_watchlist()
            return "Watchlist: " + ", ".join(tickers) if tickers else "Watchlist is empty"
        elif command == "QUOTE" and len(args) == 1:
            ticker = args[0].upper()
            prices = db.get_prices(ticker, limit=1)
            if not prices:
                return f"No price data for {ticker}"
            p = prices[0]
            when = datetime.fromtimestamp(p["timestamp"]).strftime("%Y-%m-%d %H:%M")
            return (f"{ticker}: ${p['current_price']} "
                    f"(open {p['open']}, high {p['high']}, low {p['low']}) as of {when}")
        elif command == "NOTES" and len(args) == 1:
            ticker = args[0].uppper()
            notes = db.get_notes(ticker)
            if not notes:
                return f"No notes for {ticker}"
            return "\n".join(f"- {n['personal_notes']}" for n in notes)
        elif command == "HELP":
            return "Commands: LIST, QUOTE <ticker>, NOTES <ticker>, HELP"
        else:
            return "ERROR unknown command. Type HELP"
    except Exception as e:
        return f"ERROR {e}"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # IPv4 + TCP
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # lets you restart quickly
server.bind((HOST, PORT))
server.listen()
print(f"Server listening on {HOST}:{PORT}")

try:
    while True:                              # keep accepting new clients forever
        conn, addr = server.accept()         # waits here until a client connects
        print(f"Client connected: {addr}")

        with conn:
            while True:
                data = conn.recv(1024)       # read up to 1024 bytes
                if not data:                 # empty means the client disconnected
                    print(f"Client disconnected: {addr}")
                    break

                request = data.decode().strip()
                print(f"Received: {request}")

                response = handle_request(request)  # placeholder; real commands come later
                conn.sendall(response.encode())
except KeyboardInterrupt:
    print("\nShutting down server.")

finally:
    server.close()