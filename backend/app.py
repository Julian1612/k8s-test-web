import os
import psycopg2
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
# Erlaubt dem Frontend (das von einer anderen URL kommt) den Zugriff
CORS(app) 

# --- Datenbank Konfiguration ---
# Die Werte werden durch Helm in Umgebungsvariablen gesetzt (siehe values.yaml)
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_NAME = os.environ.get('DB_NAME', 'cultdb')
DB_USER = os.environ.get('DB_USER', 'cultuser')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'secretpassword')
DB_PORT = os.environ.get('DB_PORT', '5432')

def get_db_connection():
    """Stellt die Verbindung zur PostgreSQL-Datenbank her."""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        return conn
    except Exception as e:
        print(f"Datenbank-Verbindungsfehler: {e}")
        raise e

@app.before_first_request
def initialize_database():
    """Initialisiert die 'messages'-Tabelle, falls sie noch nicht existiert."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                legend_name VARCHAR(100) NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Datenbank-Initialisierungsfehler: {e}")

@app.route('/messages', methods=['POST'])
def add_message():
    """API-Endpunkt zum Speichern einer Botschaft in der DB."""
    data = request.get_json()
    legend = data.get('legend', 'Unknown God')
    message = data.get('message', '')

    if not message:
        return jsonify({"error": "Botschaft ist leer."}), 400

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO messages (legend_name, message) VALUES (%s, %s)",
            (legend, message)
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"message": f"Heilige Botschaft an {legend} übermittelt."}), 201
    except Exception as e:
        return jsonify({"error": f"Fehler beim Speichern der Botschaft: {str(e)}"}), 500

@app.route('/messages', methods=['GET'])
def get_messages():
    """API-Endpunkt zum Abrufen der neuesten Botschaften."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT legend_name, message, created_at FROM messages ORDER BY created_at DESC LIMIT 10")
        messages = cur.fetchall()
        cur.close()
        conn.close()

        result = []
        for msg in messages:
            result.append({
                "legend": msg[0],
                "message": msg[1],
                "timestamp": msg[2].strftime("%Y-%m-%d %H:%M:%S")
            })
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": "Datenbank nicht erreichbar oder initialisiert."}), 503

if __name__ == '__main__':
    # Starte die App auf Port 5000, wie im Dockerfile und Helm Chart definiert
    app.run(host='0.0.0.0', port=5000)