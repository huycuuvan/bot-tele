import json
import os
import threading
from flask import Flask, jsonify, request, render_template
from sheet_utils import sheet_manager

app = Flask(__name__)

CONFIG_FILE = 'config.json'

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {"is_active": True, "sheet_url": ""}

def save_config(data):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# Load initial data on startup
start_cfg = load_config()
sheet_manager.fetch_data(start_cfg.get('sheet_url'))

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/config', methods=['GET', 'POST'])
def handle_config():
    if request.method == 'POST':
        data = request.json
        save_config(data)
        # Refresh sheet if URL changed (optional, but good)
        # Re-fetch data happens in explicit refresh call or next startup, 
        # but let's do it if URL is provided
        if data.get('sheet_url'):
            sheet_manager.fetch_data(data['sheet_url'])
            
        return jsonify({"success": True})
    else:
        return jsonify(load_config())

@app.route('/api/refresh-data')
def refresh_data():
    cfg = load_config()
    rows = sheet_manager.fetch_data(cfg.get('sheet_url'))
    return jsonify(rows)

def run_server():
    # Run formatted to not output too much log
    import logging
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    
    port = int(os.environ.get('PORT', 1309))
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

# Helper to check service status for external modules
def is_service_active():
    return load_config().get("is_active", True)
