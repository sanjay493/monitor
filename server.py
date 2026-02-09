from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json

app = Flask(__name__)
CORS(app)

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def log_activity(activity_type, data):
    """Pretty print activity to terminal"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    print(f"\n{Colors.BOLD}{'='*80}{Colors.END}")
    print(f"{Colors.HEADER}[{timestamp}] {activity_type.upper()}{Colors.END}")
    print(f"{Colors.BOLD}{'='*80}{Colors.END}")
    
    for key, value in data.items():
        if key == 'visit_time' or key == 'timestamp':
            continue
        print(f"{Colors.CYAN}{key:20s}{Colors.END}: {Colors.GREEN}{value}{Colors.END}")
    
    print(f"{Colors.BOLD}{'-'*80}{Colors.END}")

@app.route('/api/activity', methods=['POST'])
def receive_browser_activity():
    """Receive browser activity from Chrome extension"""
    data = request.json
    log_activity('BROWSER', {
        'URL': data.get('url', 'N/A'),
        'Title': data.get('title', 'N/A'),
        'Incognito': '🔒 Yes' if data.get('is_incognito') else 'No',
        'Time': data.get('visit_time', 'N/A')
    })
    return jsonify({'status': 'success'}), 200

@app.route('/api/app-activity', methods=['POST'])
def receive_app_activity():
    """Receive application usage from Windows client"""
    data = request.json
    log_activity('APPLICATION', {
        'App Name': data.get('app_name', 'N/A'),
        'Process': data.get('process_name', 'N/A'),
        'Window Title': data.get('window_title', 'N/A'),
        'Duration': f"{data.get('duration_seconds', 0)} seconds",
        'Computer': data.get('computer_name', 'N/A')
    })
    return jsonify({'status': 'success'}), 200

@app.route('/api/file-activity', methods=['POST'])
def receive_file_activity():
    """Receive file system activity from Windows client"""
    data = request.json
    
    # Color code based on event type
    event_type = data.get('event_type', 'unknown')
    event_icon = {
        'created': '📄 CREATED',
        'modified': '✏️  MODIFIED',
        'deleted': '🗑️  DELETED',
        'moved': '📦 MOVED'
    }.get(event_type, event_type.upper())
    
    log_activity(f'FILE {event_icon}', {
        'Path': data.get('file_path', 'N/A'),
        'Type': data.get('file_type', 'N/A'),
        'Computer': data.get('computer_name', 'N/A')
    })
    return jsonify({'status': 'success'}), 200

@app.route('/api/terminal-activity', methods=['POST'])
def receive_terminal_activity():
    """Receive terminal/command activity from Windows client"""
    data = request.json
    log_activity('TERMINAL', {
        'Command': data.get('command', 'N/A'),
        'Shell': data.get('shell_type', 'N/A'),
        'Working Dir': data.get('working_directory', 'N/A'),
        'Computer': data.get('computer_name', 'N/A')
    })
    return jsonify({'status': 'success'}), 200

@app.route('/api/system-info', methods=['POST'])
def receive_system_info():
    """Receive general system information"""
    data = request.json
    log_activity('SYSTEM INFO', {
        'Computer': data.get('computer_name', 'N/A'),
        'OS': data.get('os_version', 'N/A'),
        'User': data.get('username', 'N/A'),
        'IP Address': data.get('ip_address', 'N/A')
    })
    return jsonify({'status': 'success'}), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200

if __name__ == '__main__':
    print(f"{Colors.BOLD}{Colors.GREEN}")
    print("="*80)
    print("  ACTIVITY MONITORING SERVER STARTED")
    print("="*80)
    print(f"{Colors.END}")
    print(f"{Colors.CYAN}Server running on: {Colors.YELLOW}http://0.0.0.0:5555{Colors.END}")
    print(f"{Colors.CYAN}Endpoints available:{Colors.END}")
    print(f"  • /api/activity         - Browser activity")
    print(f"  • /api/app-activity     - Application usage")
    print(f"  • /api/file-activity    - File operations")
    print(f"  • /api/terminal-activity - Terminal commands")
    print(f"  • /api/system-info      - System information")
    print(f"{Colors.BOLD}{Colors.GREEN}{'='*80}{Colors.END}\n")
    
    app.run(host='0.0.0.0', port=5555, debug=False)
