import json
import os
import threading
from flask import Flask, jsonify, request, render_template
from sheet_utils import sheet_manager

import os
import signal
import threading
from flask import Flask, jsonify, request, render_template
from sheet_utils import sheet_manager
from dotenv import set_key, dotenv_values

app = Flask(__name__)
ENV_FILE = '.env'

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/env', methods=['GET', 'POST'])
def handle_env():
    if request.method == 'POST':
        data = request.json
        # Update .env file
        # We assume .env exists. If not, create it.
        if not os.path.exists(ENV_FILE):
            open(ENV_FILE, 'a').close()
            
        for key, value in data.items():
            # Handle boolean/nulls
            if value is True: v_str = "true"
            elif value is False: v_str = "false"
            else: v_str = str(value)
            
            set_key(ENV_FILE, key, v_str)
        return jsonify({"success": True})
    else:
        # Read .env (disk version) effectively
        if os.path.exists(ENV_FILE):
            return jsonify(dotenv_values(ENV_FILE))
        return jsonify({})

@app.route('/api/restart', methods=['POST'])
def restart_app():
    def kill_server():
        import time
        time.sleep(1)
        os._exit(1) # Force exit, Docker will restart
    
    threading.Thread(target=kill_server).start()
    return jsonify({"success": True})

@app.route('/api/refresh-data')
def refresh_data():
    # Helper to get current RAM config or Disk config?
    # For refreshing data, we need the active sheet URL.
    # Read from .env directly since we moved config there
    env_vals = dotenv_values(ENV_FILE)
    url = env_vals.get('SHEET_URL', '')
    rows = sheet_manager.fetch_data(url)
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
    # Read fresh from file or env? 
    # To be "dynamic" without restart for Status check, we might want to read file every time 
    # OR rely on the fact that we won't restart for status change?
    # User asked for "dynamic".
    # If we write to .env, standard os.getenv won't update.
    # We should read dotenv_values(ENV_FILE)
    if os.path.exists(ENV_FILE):
        val = dotenv_values(ENV_FILE).get('IS_ACTIVE', 'true')
        return val.lower() == 'true'
    return True
