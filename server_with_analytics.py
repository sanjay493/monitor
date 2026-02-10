"""
Enhanced Activity Monitoring Server with Database and Analytics
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime, timedelta
from sqlalchemy import func, extract
import json

from database import (
    init_db, get_session, 
    BrowserActivity, AppActivity, FileActivity, 
    TerminalActivity, SystemInfo
)

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()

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


# ==================== DATA COLLECTION ENDPOINTS ====================

@app.route('/api/activity', methods=['POST'])
def receive_browser_activity():
    """Receive browser activity from Chrome extension"""
    data = request.json
    
    # Log to terminal
    log_activity('BROWSER', {
        'URL': data.get('url', 'N/A'),
        'Title': data.get('title', 'N/A'),
        'Incognito': '🔒 Yes' if data.get('is_incognito') else 'No',
        'Computer': data.get('computer_name', 'N/A')
    })
    
    # Store in database
    session = get_session()
    try:
        activity = BrowserActivity(
            computer_name=data.get('computer_name', 'unknown'),
            url=data.get('url', ''),
            title=data.get('title', ''),
            is_incognito=data.get('is_incognito', False),
            timestamp=datetime.fromisoformat(data.get('visit_time', datetime.now().isoformat()))
        )
        session.add(activity)
        session.commit()
    except Exception as e:
        print(f"Error storing browser activity: {e}")
        session.rollback()
    finally:
        session.close()
    
    return jsonify({'status': 'success'}), 200


@app.route('/api/app-activity', methods=['POST'])
def receive_app_activity():
    """Receive application usage from Windows client"""
    data = request.json
    
    # Log to terminal
    log_activity('APPLICATION', {
        'App Name': data.get('app_name', 'N/A'),
        'Process': data.get('process_name', 'N/A'),
        'Window Title': data.get('window_title', 'N/A'),
        'Duration': f"{data.get('duration_seconds', 0)} seconds",
        'Computer': data.get('computer_name', 'N/A')
    })
    
    # Store in database
    session = get_session()
    try:
        activity = AppActivity(
            computer_name=data.get('computer_name', 'unknown'),
            app_name=data.get('app_name', ''),
            process_name=data.get('process_name', ''),
            window_title=data.get('window_title', ''),
            duration_seconds=data.get('duration_seconds', 0)
        )
        session.add(activity)
        session.commit()
    except Exception as e:
        print(f"Error storing app activity: {e}")
        session.rollback()
    finally:
        session.close()
    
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
    
    # Log to terminal
    log_activity(f'FILE {event_icon}', {
        'Path': data.get('file_path', 'N/A'),
        'Type': data.get('file_type', 'N/A'),
        'Computer': data.get('computer_name', 'N/A')
    })
    
    # Store in database
    session = get_session()
    try:
        activity = FileActivity(
            computer_name=data.get('computer_name', 'unknown'),
            event_type=data.get('event_type', ''),
            file_path=data.get('file_path', ''),
            file_type=data.get('file_type', '')
        )
        session.add(activity)
        session.commit()
    except Exception as e:
        print(f"Error storing file activity: {e}")
        session.rollback()
    finally:
        session.close()
    
    return jsonify({'status': 'success'}), 200


@app.route('/api/terminal-activity', methods=['POST'])
def receive_terminal_activity():
    """Receive terminal/command activity from Windows client"""
    data = request.json
    
    # Log to terminal
    log_activity('TERMINAL', {
        'Command': data.get('command', 'N/A'),
        'Shell': data.get('shell_type', 'N/A'),
        'Working Dir': data.get('working_directory', 'N/A'),
        'Computer': data.get('computer_name', 'N/A')
    })
    
    # Store in database
    session = get_session()
    try:
        activity = TerminalActivity(
            computer_name=data.get('computer_name', 'unknown'),
            shell_type=data.get('shell_type', ''),
            command=data.get('command', ''),
            working_directory=data.get('working_directory', '')
        )
        session.add(activity)
        session.commit()
    except Exception as e:
        print(f"Error storing terminal activity: {e}")
        session.rollback()
    finally:
        session.close()
    
    return jsonify({'status': 'success'}), 200


@app.route('/api/system-info', methods=['POST'])
def receive_system_info():
    """Receive general system information"""
    data = request.json
    
    # Log to terminal
    log_activity('SYSTEM INFO', {
        'Computer': data.get('computer_name', 'N/A'),
        'OS': data.get('os_version', 'N/A'),
        'User': data.get('username', 'N/A'),
        'IP Address': data.get('ip_address', 'N/A')
    })
    
    # Store in database
    session = get_session()
    try:
        activity = SystemInfo(
            computer_name=data.get('computer_name', 'unknown'),
            os_version=data.get('os_version', ''),
            username=data.get('username', ''),
            ip_address=data.get('ip_address', '')
        )
        session.add(activity)
        session.commit()
    except Exception as e:
        print(f"Error storing system info: {e}")
        session.rollback()
    finally:
        session.close()
    
    return jsonify({'status': 'success'}), 200


# ==================== ANALYTICS ENDPOINTS ====================

@app.route('/api/analytics/summary', methods=['GET'])
def get_summary():
    """Get overall activity summary"""
    session = get_session()
    
    try:
        summary = {
            'total_browser_visits': session.query(BrowserActivity).count(),
            'total_apps_used': session.query(AppActivity).count(),
            'total_file_operations': session.query(FileActivity).count(),
            'total_commands': session.query(TerminalActivity).count(),
            'unique_apps': session.query(AppActivity.app_name).distinct().count(),
            'unique_websites': session.query(BrowserActivity.url).distinct().count(),
        }
        return jsonify(summary), 200
    finally:
        session.close()


@app.route('/api/analytics/apps', methods=['GET'])
def get_app_analytics():
    """Get application usage analytics"""
    period = request.args.get('period', 'day')  # day, week, month
    session = get_session()
    
    try:
        # Calculate date range
        now = datetime.now()
        if period == 'day':
            start_date = now - timedelta(days=1)
        elif period == 'week':
            start_date = now - timedelta(weeks=1)
        else:  # month
            start_date = now - timedelta(days=30)
        
        # Get top apps by usage time
        top_apps = session.query(
            AppActivity.app_name,
            func.sum(AppActivity.duration_seconds).label('total_seconds'),
            func.count(AppActivity.id).label('session_count')
        ).filter(
            AppActivity.timestamp >= start_date
        ).group_by(
            AppActivity.app_name
        ).order_by(
            func.sum(AppActivity.duration_seconds).desc()
        ).limit(10).all()
        
        result = [
            {
                'app_name': app.app_name,
                'total_hours': round(app.total_seconds / 3600, 2),
                'total_minutes': round(app.total_seconds / 60, 1),
                'sessions': app.session_count
            }
            for app in top_apps
        ]
        
        return jsonify(result), 200
    finally:
        session.close()


@app.route('/api/analytics/websites', methods=['GET'])
def get_website_analytics():
    """Get website visit analytics"""
    period = request.args.get('period', 'day')
    session = get_session()
    
    try:
        now = datetime.now()
        if period == 'day':
            start_date = now - timedelta(days=1)
        elif period == 'week':
            start_date = now - timedelta(weeks=1)
        else:
            start_date = now - timedelta(days=30)
        
        # Get top websites
        from urllib.parse import urlparse
        
        visits = session.query(BrowserActivity).filter(
            BrowserActivity.timestamp >= start_date
        ).all()
        
        # Group by domain
        domain_counts = {}
        for visit in visits:
            try:
                domain = urlparse(visit.url).netloc or visit.url
                domain_counts[domain] = domain_counts.get(domain, 0) + 1
            except:
                pass
        
        # Sort and format
        result = [
            {'domain': domain, 'visits': count}
            for domain, count in sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        ]
        
        return jsonify(result), 200
    finally:
        session.close()


@app.route('/api/analytics/timeline', methods=['GET'])
def get_timeline():
    """Get activity timeline by hour"""
    period = request.args.get('period', 'day')
    session = get_session()
    
    try:
        now = datetime.now()
        if period == 'day':
            start_date = now - timedelta(days=1)
        elif period == 'week':
            start_date = now - timedelta(weeks=1)
        else:
            start_date = now - timedelta(days=30)
        
        # Get activity counts by hour
        browser_by_hour = session.query(
            extract('hour', BrowserActivity.timestamp).label('hour'),
            func.count(BrowserActivity.id).label('count')
        ).filter(
            BrowserActivity.timestamp >= start_date
        ).group_by('hour').all()
        
        app_by_hour = session.query(
            extract('hour', AppActivity.timestamp).label('hour'),
            func.count(AppActivity.id).label('count')
        ).filter(
            AppActivity.timestamp >= start_date
        ).group_by('hour').all()
        
        file_by_hour = session.query(
            extract('hour', FileActivity.timestamp).label('hour'),
            func.count(FileActivity.id).label('count')
        ).filter(
            FileActivity.timestamp >= start_date
        ).group_by('hour').all()
        
        terminal_by_hour = session.query(
            extract('hour', TerminalActivity.timestamp).label('hour'),
            func.count(TerminalActivity.id).label('count')
        ).filter(
            TerminalActivity.timestamp >= start_date
        ).group_by('hour').all()
        
        # Create 24-hour timeline
        timeline = []
        for hour in range(24):
            timeline.append({
                'hour': hour,
                'browser': next((h.count for h in browser_by_hour if h.hour == hour), 0),
                'apps': next((h.count for h in app_by_hour if h.hour == hour), 0),
                'files': next((h.count for h in file_by_hour if h.hour == hour), 0),
                'terminal': next((h.count for h in terminal_by_hour if h.hour == hour), 0)
            })
        
        return jsonify(timeline), 200
    finally:
        session.close()


@app.route('/api/analytics/files', methods=['GET'])
def get_file_analytics():
    """Get file activity analytics"""
    period = request.args.get('period', 'day')
    session = get_session()
    
    try:
        now = datetime.now()
        if period == 'day':
            start_date = now - timedelta(days=1)
        elif period == 'week':
            start_date = now - timedelta(weeks=1)
        else:
            start_date = now - timedelta(days=30)
        
        # Get file activity by type
        by_event = session.query(
            FileActivity.event_type,
            func.count(FileActivity.id).label('count')
        ).filter(
            FileActivity.timestamp >= start_date
        ).group_by(FileActivity.event_type).all()
        
        by_file_type = session.query(
            FileActivity.file_type,
            func.count(FileActivity.id).label('count')
        ).filter(
            FileActivity.timestamp >= start_date
        ).group_by(FileActivity.file_type).order_by(
            func.count(FileActivity.id).desc()
        ).limit(10).all()
        
        result = {
            'by_event': [{'event': e.event_type, 'count': e.count} for e in by_event],
            'by_type': [{'type': t.file_type, 'count': t.count} for t in by_file_type]
        }
        
        return jsonify(result), 200
    finally:
        session.close()


# ==================== DASHBOARD ROUTE ====================

@app.route('/')
def dashboard():
    """Serve the dashboard HTML"""
    return render_template('dashboard.html')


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
    print("  ACTIVITY MONITORING SERVER WITH ANALYTICS")
    print("="*80)
    print(f"{Colors.END}")
    print(f"{Colors.CYAN}Server running on: {Colors.YELLOW}http://0.0.0.0:5555{Colors.END}")
    print(f"{Colors.CYAN}Dashboard: {Colors.YELLOW}http://localhost:5555{Colors.END}")
    print(f"{Colors.CYAN}Endpoints:{Colors.END}")
    print(f"  • /api/activity         - Browser activity")
    print(f"  • /api/app-activity     - Application usage")
    print(f"  • /api/file-activity    - File operations")
    print(f"  • /api/terminal-activity - Terminal commands")
    print(f"  • /api/system-info      - System information")
    print(f"{Colors.CYAN}Analytics:{Colors.END}")
    print(f"  • /api/analytics/summary   - Overall summary")
    print(f"  • /api/analytics/apps      - App usage stats")
    print(f"  • /api/analytics/websites  - Website visits")
    print(f"  • /api/analytics/timeline  - Activity timeline")
    print(f"  • /api/analytics/files     - File operations")
    print(f"{Colors.BOLD}{Colors.GREEN}{'='*80}{Colors.END}\n")
    
    app.run(host='0.0.0.0', port=5555, debug=False)
