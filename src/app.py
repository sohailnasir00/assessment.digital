from flask import Flask, jsonify
import os
import socket
from datetime import datetime

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'hostname': socket.gethostname(),
        'version': os.getenv('APP_VERSION', '1.0.0')
    }), 200

@app.route('/', methods=['GET'])
def root():
    return jsonify({
        'message': 'Welcome to the containerized API',
        'endpoints': {
            '/health': 'Health check endpoint'
        }
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)

