# 🔍 Activity Monitor with Analytics Dashboard

A comprehensive system to monitor and analyze your computer activity including browsing, application usage, file operations, and terminal commands.

## ✨ Features

### 📊 Real-Time Monitoring
- **Browser Activity** - Track websites visited (including incognito mode)
- **Application Usage** - Monitor which apps you use and for how long
- **File Operations** - Log file creation, modification, deletion, and moves
- **Terminal Commands** - Capture PowerShell commands with working directories

### 📈 Analytics Dashboard
- **Interactive Charts** - Beautiful, responsive visualizations
- **Time-Based Analysis** - Daily, weekly, and monthly views
- **Activity Timeline** - Hour-by-hour breakdown
- **Top Applications** - See your most-used apps
- **Top Websites** - Track your browsing habits
- **File Analytics** - Understand your file workflow
- **Auto-Refresh** - Dashboard updates every 30 seconds

### 💾 Permanent Storage
- **SQLite Database** - All data stored permanently
- **Fast Queries** - Instant analytics on large datasets
- **Data Retention** - Keep historical data as long as you want
- **Easy Backup** - Simple database file backup

## 🏗️ Architecture

```
┌─────────────────┐
│  Windows PC     │
│                 │
│  • Browser      │───┐
│  • Apps         │   │
│  • Files        │   │ Send Activity
│  • Terminal     │   │ Data
│                 │   │
└─────────────────┘   │
                      │
                      ▼
              ┌───────────────────┐
              │  Raspberry Pi     │
              │                   │
              │  Flask Server     │
              │  SQLite Database  │
              │  Web Dashboard    │
              └───────────────────┘
                      ▲
                      │
                      │ View Analytics
                      │
              ┌───────────────────┐
              │   Web Browser     │
              │   (Any Device)    │
              └───────────────────┘
```

## 📦 What's Included

### Raspberry Pi Server Files
- `server_with_analytics.py` - Main server with database and API
- `database.py` - Database models and setup
- `templates/dashboard.html` - Interactive web dashboard
- `requirements_server.txt` - Python dependencies
- `setup_analytics.sh` - Quick setup script

### Windows Client Files
- `windows_activity_monitor.py` - Activity monitoring agent
- `PowerShell_Profile.ps1` - PowerShell command logger
- `install_powershell_profile.bat` - Profile installer
- `requirements.txt` - Python dependencies

### Chrome Extension
- `background.js` - Browser activity tracker
- `manifest.json` - Extension configuration

## 🚀 Quick Start

### On Raspberry Pi

1. **Copy files to your Pi:**
```bash
cd ~/activity_monitor/server
# Upload: server_with_analytics.py, database.py, requirements_server.txt
# Create templates/ folder and upload dashboard.html
```

2. **Run setup script:**
```bash
chmod +x setup_analytics.sh
./setup_analytics.sh
```

3. **Start the server:**
```bash
python server_with_analytics.py
```

4. **Access dashboard:**
```
http://YOUR_PI_IP:5555
```

### On Windows PC

1. **Install Python dependencies:**
```powershell
pip install -r requirements.txt
```

2. **Install PowerShell profile:**
```powershell
.\install_powershell_profile.bat
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

3. **Run the monitor:**
```powershell
python windows_activity_monitor.py
```

4. **Install Chrome extension:**
- Go to `chrome://extensions/`
- Enable Developer mode
- Load unpacked extension

## 📊 Dashboard Preview

### Main Dashboard Elements

**Summary Cards (Top)**
```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│  Browser    │    Apps     │   Files     │  Commands   │
│  Visits     │    Used     │  Modified   │    Run      │
│    1,234    │     567     │     890     │     345     │
└─────────────┴─────────────┴─────────────┴─────────────┘
```

**Activity Timeline**
- Line chart showing hourly activity
- 4 different colored lines for each category
- Smooth curves with hover tooltips

**Top Applications**
- Horizontal bar chart
- Shows usage time in hours
- Color-coded bars

**Top Websites**
- Vertical bar chart
- Domain names with visit counts
- Interactive legends

**File Operations**
- Doughnut chart showing: Created, Modified, Deleted, Moved
- Color-coded segments

**File Types**
- Bar chart of most-worked-with file types
- Helps understand your workflow

### Interactive Features

- ✅ **Hover** for detailed values
- ✅ **Click** legend items to show/hide
- ✅ **Toggle** time periods (Day/Week/Month)
- ✅ **Auto-refresh** every 30 seconds
- ✅ **Manual refresh** button
- ✅ **Responsive** design for mobile/tablet

## 📈 Analytics API

The server provides REST API endpoints for custom integrations:

### Endpoints

```bash
# Summary Statistics
GET /api/analytics/summary

# Application Analytics
GET /api/analytics/apps?period=day

# Website Analytics
GET /api/analytics/websites?period=week

# Activity Timeline
GET /api/analytics/timeline?period=month

# File Activity
GET /api/analytics/files?period=day
```

### Example Response

```bash
curl http://192.168.1.2:5555/api/analytics/summary
```

```json
{
  "total_browser_visits": 1234,
  "total_apps_used": 567,
  "total_file_operations": 890,
  "total_commands": 345,
  "unique_apps": 23,
  "unique_websites": 45
}
```

## 💾 Database Schema

### Tables

- `browser_activity` - Website visits
- `app_activity` - Application usage
- `file_activity` - File operations
- `terminal_activity` - Terminal commands
- `system_info` - Computer information

### Sample Queries

```sql
-- Top 10 most used apps this week
SELECT app_name, SUM(duration_seconds)/3600 as hours
FROM app_activity
WHERE timestamp >= datetime('now', '-7 days')
GROUP BY app_name
ORDER BY hours DESC
LIMIT 10;

-- Browsing activity by hour
SELECT strftime('%H', timestamp) as hour, COUNT(*) as visits
FROM browser_activity
WHERE date(timestamp) = date('now')
GROUP BY hour
ORDER BY hour;

-- File operations today
SELECT event_type, COUNT(*) as count
FROM file_activity
WHERE date(timestamp) = date('now')
GROUP BY event_type;
```

## 🔐 Security Considerations

### Current Setup
- ⚠️ No authentication by default
- ⚠️ Dashboard accessible to anyone on network
- ⚠️ All activity data stored in plain text

### Recommendations
1. **Don't expose to internet** - Keep on local network only
2. **Use VPN** for remote access
3. **Add authentication** - See setup guide for instructions
4. **Encrypt database** - For sensitive environments
5. **Regular backups** - Protect against data loss
6. **Firewall rules** - Restrict access to port 5555

## 📊 Use Cases

### Personal Productivity
- Track time spent on different tasks
- Identify time-wasting habits
- Optimize your workflow
- Set productivity goals

### Time Tracking
- Bill clients accurately
- Track project time
- Analyze work patterns
- Generate time reports

### Security Monitoring
- Detect unauthorized access
- Monitor suspicious commands
- Track file modifications
- Audit system usage

### Habit Analysis
- Understand browsing patterns
- See application usage trends
- Identify peak productivity hours
- Track work-life balance

## 🛠️ Troubleshooting

### Dashboard Not Loading
1. Check server is running
2. Verify port 5555 is accessible
3. Check firewall settings
4. Try from Pi directly first

### No Data Showing
1. Ensure Windows agent is running
2. Check Chrome extension is active
3. Verify network connectivity
4. Wait a few minutes for data accumulation

### Database Errors
1. Check file permissions
2. Verify SQLAlchemy installation
3. Try recreating database
4. Check disk space

## 📝 File Structure

```
activity_monitor/
├── server/                          # Raspberry Pi
│   ├── server_with_analytics.py     # Main server
│   ├── database.py                  # Database models
│   ├── requirements_server.txt      # Dependencies
│   ├── setup_analytics.sh           # Setup script
│   ├── templates/
│   │   └── dashboard.html           # Dashboard UI
│   └── activity_monitor.db          # SQLite database (auto-created)
│
└── client/                          # Windows PC
    ├── windows_activity_monitor.py  # Activity agent
    ├── PowerShell_Profile.ps1       # PS command logger
    ├── install_powershell_profile.bat
    ├── requirements.txt
    └── chrome_extension/
        ├── background.js
        └── manifest.json
```

## 🎯 Performance

### Resource Usage
- **Server RAM**: ~50-100 MB
- **Server CPU**: <5% idle, <20% during queries
- **Client RAM**: ~30-50 MB
- **Client CPU**: <5%
- **Database Size**: ~1-5 MB per week (varies by usage)

### Scalability
- Handles 10,000+ records easily
- Fast queries even with months of data
- Can track multiple computers
- Supports concurrent dashboard viewers

## 🔄 Updates and Maintenance

### Backup Database
```bash
# Simple copy
cp activity_monitor.db activity_monitor_backup.db

# Or use SQLite backup
sqlite3 activity_monitor.db ".backup backup.db"
```

### Clean Old Data
```bash
sqlite3 activity_monitor.db
DELETE FROM browser_activity WHERE timestamp < datetime('now', '-90 days');
DELETE FROM app_activity WHERE timestamp < datetime('now', '-90 days');
DELETE FROM file_activity WHERE timestamp < datetime('now', '-90 days');
DELETE FROM terminal_activity WHERE timestamp < datetime('now', '-90 days');
VACUUM;
.exit
```

### Export Data
```bash
# Export to CSV
sqlite3 -header -csv activity_monitor.db "SELECT * FROM app_activity;" > apps.csv
```

## 📚 Documentation

- `ANALYTICS_SETUP_GUIDE.md` - Detailed setup instructions
- `SETUP_GUIDE.md` - Original system setup
- `WORKING_DIRECTORY_FIX.md` - Terminal command logging details
- `TERMINAL_LOGGING_GUIDE.md` - Command capture reference

## 🎉 Credits

Built with:
- **Flask** - Web framework
- **SQLAlchemy** - Database ORM
- **Chart.js** - Interactive charts
- **Bootstrap** - UI framework
- **Python** - Backend
- **JavaScript** - Frontend

## 📄 License

This is a personal monitoring system. Use responsibly and ethically.

**Important**: Only use on systems you own or have explicit permission to monitor.

---

**Version**: 2.0 with Analytics Dashboard
**Last Updated**: February 2026
