"""
Enhanced Activity Monitoring Server with Database and Analytics
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from urllib.parse import urlparse

from database import (
    init_db, get_session,
    BrowserActivity, AppActivity, FileActivity,
    TerminalActivity, SystemInfo
)

app = Flask(__name__)
CORS(app)

init_db()   # creates tables + runs column migrations

IST = timezone(timedelta(hours=5, minutes=30))


def get_ist_now():
    return datetime.now(IST)


def utc_to_ist(utc_dt):
    if utc_dt is None:
        return None
    if utc_dt.tzinfo is None:
        utc_dt = utc_dt.replace(tzinfo=timezone.utc)
    return utc_dt.astimezone(IST)


def format_ist_time(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(IST).strftime('%Y-%m-%d %H:%M:%S')


def parse_utc(iso_str):
    """Parse ISO-8601 string → naive UTC datetime for DB storage."""
    if not iso_str:
        return None
    try:
        dt = datetime.fromisoformat(iso_str.replace('Z', '+00:00'))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    except Exception:
        return None


def date_range(period):
    now = datetime.now(timezone.utc)
    delta = {'day': timedelta(days=1), 'week': timedelta(weeks=1)}.get(period, timedelta(days=30))
    return (now - delta).replace(tzinfo=None)


# ── Terminal colours ──────────────────────────────────────────────────────────
class Colors:
    HEADER = '\033[95m'
    CYAN   = '\033[96m'
    GREEN  = '\033[92m'
    END    = '\033[0m'
    BOLD   = '\033[1m'


def log_activity(activity_type, data):
    timestamp = get_ist_now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f"\n{Colors.BOLD}{'='*80}{Colors.END}")
    print(f"{Colors.HEADER}[{timestamp}] {activity_type.upper()}{Colors.END}")
    print(f"{Colors.BOLD}{'='*80}{Colors.END}")
    for key, value in data.items():
        if key in ('visit_time', 'timestamp'):
            continue
        print(f"{Colors.CYAN}{key:20s}{Colors.END}: {Colors.GREEN}{value}{Colors.END}")
    print(f"{Colors.BOLD}{'-'*80}{Colors.END}")


# ==================== DATA COLLECTION ENDPOINTS ====================

@app.route('/api/activity', methods=['POST'])
def receive_browser_activity():
    """Receive browser activity from Chrome extension."""
    data = request.json

    session_id       = data.get('session_id')          # unique per page visit
    start_time_utc   = parse_utc(data.get('start_time'))
    last_seen_utc    = parse_utc(data.get('last_seen_time'))
    duration_seconds = int(data.get('duration_seconds') or 0)

    # Fallbacks for old extension format
    visit_time_utc = parse_utc(data.get('visit_time')) or datetime.utcnow()
    if start_time_utc is None:
        start_time_utc = visit_time_utc
    if last_seen_utc is None:
        last_seen_utc = start_time_utc
    if duration_seconds == 0 and start_time_utc and last_seen_utc:
        duration_seconds = max(0, int((last_seen_utc - start_time_utc).total_seconds()))

    log_activity('BROWSER', {
        'URL':             data.get('url', 'N/A'),
        'Title':           data.get('title', 'N/A'),
        'Session ID':      session_id or 'legacy',
        'Start (UTC)':     start_time_utc.isoformat() if start_time_utc else 'N/A',
        'Last Seen (UTC)': last_seen_utc.isoformat()  if last_seen_utc  else 'N/A',
        'Duration':        f"{duration_seconds}s",
        'Incognito':       '🔒 Yes' if data.get('is_incognito') else 'No',
        'Computer':        data.get('computer_name', 'N/A')
    })

    db = get_session()
    try:
        existing = None

        # ── Upsert strategy ───────────────────────────────────────────────────
        # Priority 1: match by session_id (new extension with unique IDs)
        if session_id:
            existing = db.query(BrowserActivity).filter(
                BrowserActivity.session_id == session_id
            ).first()

        if existing:
            # Update the running session — only ever one record per session_id
            existing.last_seen_time   = last_seen_utc
            existing.duration_seconds = duration_seconds
            existing.title            = data.get('title', existing.title)
        else:
            # New record
            activity = BrowserActivity(
                computer_name    = data.get('computer_name', 'unknown'),
                url              = data.get('url', ''),
                title            = data.get('title', ''),
                is_incognito     = data.get('is_incognito', False),
                session_id       = session_id,
                start_time       = start_time_utc,
                last_seen_time   = last_seen_utc,
                duration_seconds = duration_seconds,
                timestamp        = visit_time_utc
            )
            db.add(activity)

        db.commit()
    except Exception as e:
        print(f"Error storing browser activity: {e}")
        db.rollback()
    finally:
        db.close()

    return jsonify({'status': 'success'}), 200


@app.route('/api/app-activity', methods=['POST'])
def receive_app_activity():
    data = request.json
    log_activity('APPLICATION', {
        'App Name':     data.get('app_name', 'N/A'),
        'Process':      data.get('process_name', 'N/A'),
        'Window Title': data.get('window_title', 'N/A'),
        'Duration':     f"{data.get('duration_seconds', 0)}s",
        'Computer':     data.get('computer_name', 'N/A')
    })
    db = get_session()
    try:
        db.add(AppActivity(
            computer_name    = data.get('computer_name', 'unknown'),
            app_name         = data.get('app_name', ''),
            process_name     = data.get('process_name', ''),
            window_title     = data.get('window_title', ''),
            duration_seconds = data.get('duration_seconds', 0)
        ))
        db.commit()
    except Exception as e:
        print(f"Error storing app activity: {e}")
        db.rollback()
    finally:
        db.close()
    return jsonify({'status': 'success'}), 200


@app.route('/api/file-activity', methods=['POST'])
def receive_file_activity():
    data       = request.json
    event_type = data.get('event_type', 'unknown')
    event_icon = {'created': '📄 CREATED', 'modified': '✏️  MODIFIED',
                  'deleted': '🗑️  DELETED', 'moved': '📦 MOVED'}.get(event_type, event_type.upper())
    log_activity(f'FILE {event_icon}', {
        'Path':     data.get('file_path', 'N/A'),
        'Type':     data.get('file_type', 'N/A'),
        'Computer': data.get('computer_name', 'N/A')
    })
    db = get_session()
    try:
        db.add(FileActivity(
            computer_name = data.get('computer_name', 'unknown'),
            event_type    = data.get('event_type', ''),
            file_path     = data.get('file_path', ''),
            file_type     = data.get('file_type', '')
        ))
        db.commit()
    except Exception as e:
        print(f"Error storing file activity: {e}")
        db.rollback()
    finally:
        db.close()
    return jsonify({'status': 'success'}), 200


@app.route('/api/terminal-activity', methods=['POST'])
def receive_terminal_activity():
    data = request.json
    log_activity('TERMINAL', {
        'Command':     data.get('command', 'N/A'),
        'Shell':       data.get('shell_type', 'N/A'),
        'Working Dir': data.get('working_directory', 'N/A'),
        'Computer':    data.get('computer_name', 'N/A')
    })
    db = get_session()
    try:
        db.add(TerminalActivity(
            computer_name     = data.get('computer_name', 'unknown'),
            shell_type        = data.get('shell_type', ''),
            command           = data.get('command', ''),
            working_directory = data.get('working_directory', '')
        ))
        db.commit()
    except Exception as e:
        print(f"Error storing terminal activity: {e}")
        db.rollback()
    finally:
        db.close()
    return jsonify({'status': 'success'}), 200


@app.route('/api/system-info', methods=['POST'])
def receive_system_info():
    data = request.json
    log_activity('SYSTEM INFO', {
        'Computer':   data.get('computer_name', 'N/A'),
        'OS':         data.get('os_version', 'N/A'),
        'User':       data.get('username', 'N/A'),
        'IP Address': data.get('ip_address', 'N/A')
    })
    db = get_session()
    try:
        db.add(SystemInfo(
            computer_name = data.get('computer_name', 'unknown'),
            os_version    = data.get('os_version', ''),
            username      = data.get('username', ''),
            ip_address    = data.get('ip_address', '')
        ))
        db.commit()
    except Exception as e:
        print(f"Error storing system info: {e}")
        db.rollback()
    finally:
        db.close()
    return jsonify({'status': 'success'}), 200


# ==================== ANALYTICS ENDPOINTS ====================

@app.route('/api/analytics/summary', methods=['GET'])
def get_summary():
    db = get_session()
    try:
        return jsonify({
            'total_browser_visits':  db.query(BrowserActivity).count(),
            'total_apps_used':       db.query(AppActivity).count(),
            'total_file_operations': db.query(FileActivity).count(),
            'total_commands':        db.query(TerminalActivity).count(),
            'unique_apps':           db.query(AppActivity.app_name).distinct().count(),
            'unique_websites':       db.query(BrowserActivity.url).distinct().count(),
        }), 200
    finally:
        db.close()


@app.route('/api/analytics/apps', methods=['GET'])
def get_app_analytics():
    period = request.args.get('period', 'day')
    db     = get_session()
    try:
        top_apps = db.query(
            AppActivity.app_name,
            func.sum(AppActivity.duration_seconds).label('total_seconds'),
            func.count(AppActivity.id).label('session_count')
        ).filter(AppActivity.timestamp >= date_range(period)
        ).group_by(AppActivity.app_name
        ).order_by(func.sum(AppActivity.duration_seconds).desc()
        ).limit(10).all()

        return jsonify([{
            'app_name':      a.app_name,
            'total_hours':   round(a.total_seconds / 3600, 2),
            'total_minutes': round(a.total_seconds / 60, 1),
            'sessions':      a.session_count
        } for a in top_apps]), 200
    finally:
        db.close()


@app.route('/api/analytics/websites', methods=['GET'])
def get_website_analytics():
    """Top domains with visit count AND total time spent."""
    period = request.args.get('period', 'day')
    db     = get_session()
    try:
        visits = db.query(BrowserActivity).filter(
            BrowserActivity.timestamp >= date_range(period)
        ).all()

        domain_data = {}
        for v in visits:
            try:
                domain = urlparse(v.url).netloc or v.url
                if domain not in domain_data:
                    domain_data[domain] = {'visits': 0, 'total_seconds': 0}
                domain_data[domain]['visits']        += 1
                domain_data[domain]['total_seconds'] += (v.duration_seconds or 0)
            except Exception:
                pass

        result = [
            {
                'domain':        d,
                'visits':        info['visits'],
                'total_seconds': info['total_seconds'],
                'total_minutes': round(info['total_seconds'] / 60, 1)
            }
            for d, info in sorted(domain_data.items(), key=lambda x: x[1]['visits'], reverse=True)[:10]
        ]
        return jsonify(result), 200
    finally:
        db.close()


@app.route('/api/analytics/domain-details', methods=['GET'])
def get_domain_details():
    """Per-URL visits for a domain including start_time, last_seen_time, duration."""
    domain = request.args.get('domain')
    period = request.args.get('period', 'day')
    if not domain:
        return jsonify({'error': 'Domain parameter required'}), 400

    db = get_session()
    try:
        visits = db.query(BrowserActivity).filter(
            BrowserActivity.timestamp >= date_range(period)
        ).order_by(BrowserActivity.timestamp.desc()).all()

        result = []
        for v in visits:
            try:
                if (urlparse(v.url).netloc or v.url) != domain:
                    continue
                result.append({
                    'url':              v.url,
                    'title':            v.title,
                    'start_time':       format_ist_time(v.start_time)     or format_ist_time(v.timestamp),
                    'last_seen_time':   format_ist_time(v.last_seen_time),
                    'duration_seconds': v.duration_seconds or 0,
                    'timestamp':        format_ist_time(v.timestamp),
                    'computer_name':    v.computer_name,
                    'is_incognito':     v.is_incognito
                })
            except Exception:
                pass
        return jsonify(result), 200
    finally:
        db.close()


@app.route('/api/analytics/timeline', methods=['GET'])
def get_timeline():
    period = request.args.get('period', 'day')
    db     = get_session()
    try:
        start = date_range(period)
        browser_acts  = db.query(BrowserActivity).filter(BrowserActivity.timestamp  >= start).all()
        app_acts      = db.query(AppActivity).filter(AppActivity.timestamp           >= start).all()
        file_acts     = db.query(FileActivity).filter(FileActivity.timestamp         >= start).all()
        terminal_acts = db.query(TerminalActivity).filter(TerminalActivity.timestamp >= start).all()

        counts = {i: {'browser': 0, 'apps': 0, 'files': 0, 'terminal': 0} for i in range(24)}
        for a in browser_acts:  counts[utc_to_ist(a.timestamp).hour]['browser']  += 1
        for a in app_acts:      counts[utc_to_ist(a.timestamp).hour]['apps']     += 1
        for a in file_acts:     counts[utc_to_ist(a.timestamp).hour]['files']    += 1
        for a in terminal_acts: counts[utc_to_ist(a.timestamp).hour]['terminal'] += 1

        return jsonify([{'hour': h, **counts[h]} for h in range(24)]), 200
    finally:
        db.close()


@app.route('/api/analytics/files', methods=['GET'])
def get_file_analytics():
    period = request.args.get('period', 'day')
    db     = get_session()
    try:
        start    = date_range(period)
        by_event = db.query(
            FileActivity.event_type,
            func.count(FileActivity.id).label('count')
        ).filter(FileActivity.timestamp >= start).group_by(FileActivity.event_type).all()

        by_type = db.query(
            FileActivity.file_type,
            func.count(FileActivity.id).label('count')
        ).filter(FileActivity.timestamp >= start
        ).group_by(FileActivity.file_type
        ).order_by(func.count(FileActivity.id).desc()).limit(10).all()

        return jsonify({
            'by_event': [{'event': e.event_type, 'count': e.count} for e in by_event],
            'by_type':  [{'type':  t.file_type,  'count': t.count} for t in by_type]
        }), 200
    finally:
        db.close()


# ==================== DASHBOARD ====================

@app.route('/')
def dashboard():
    return render_template('dashboard.html')


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': get_ist_now().isoformat()}), 200


if __name__ == '__main__':
    print(f"{Colors.BOLD}{Colors.GREEN}")
    print("="*80)
    print("  ACTIVITY MONITORING SERVER WITH ANALYTICS (IST Timezone)")
    print("="*80)
    print(f"{Colors.END}")
    print(f"{Colors.CYAN}Server : {Colors.END}http://0.0.0.0:5555")
    print(f"{Colors.CYAN}Dashboard : {Colors.END}http://localhost:5555")
    print(f"{Colors.BOLD}{Colors.GREEN}{'='*80}{Colors.END}\n")
    app.run(host='0.0.0.0', port=5555, debug=False)
