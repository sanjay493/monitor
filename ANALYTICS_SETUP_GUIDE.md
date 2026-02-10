# Activity Monitor Analytics Dashboard - Setup Guide

## 🎯 What's New

You now have:
1. **SQLite Database** - Stores all activity logs permanently
2. **Analytics API** - REST endpoints for querying activity data
3. **Interactive Dashboard** - Beautiful web interface with charts
4. **Time-based Analysis** - Daily, weekly, and monthly statistics

## 📦 What You Get

### Database Features
- Permanent storage of all activities
- Fast queries and analytics
- Automatic data organization
- No data loss between restarts

### Analytics Dashboard
- 📊 **Activity Timeline** - Hourly breakdown of all activities
- 💻 **Top Applications** - Most used apps with usage time
- 🌐 **Top Websites** - Most visited sites
- 📁 **File Operations** - Types and frequency of file changes
- 📄 **File Types** - Most modified file types
- 🔄 **Auto-refresh** - Updates every 30 seconds

### Time Periods
- **Today** - Last 24 hours
- **This Week** - Last 7 days
- **This Month** - Last 30 days

---

## 🚀 Installation on Raspberry Pi

### Step 1: Install Dependencies

```bash
cd ~/activity_monitor/server

# Install Python packages
pip install -r requirements_server.txt --break-system-packages
```

### Step 2: Setup Files

Place these files in your server directory:
```
~/activity_monitor/server/
├── server_with_analytics.py    # Main server with analytics
├── database.py                  # Database models
├── templates/
│   └── dashboard.html           # Dashboard interface
└── requirements_server.txt      # Dependencies
```

### Step 3: Create Templates Folder

```bash
cd ~/activity_monitor/server
mkdir -p templates
# Copy dashboard.html to templates/
```

### Step 4: Run the Enhanced Server

```bash
# Stop your old server first (Ctrl+C)

# Run new server with analytics
python server_with_analytics.py
```

You should see:
```
================================================================================
  ACTIVITY MONITORING SERVER WITH ANALYTICS
================================================================================
Server running on: http://0.0.0.0:5555
Dashboard: http://localhost:5555
```

---

## 📺 Accessing the Dashboard

### Option 1: On Raspberry Pi Directly
Open a browser on your Pi and go to:
```
http://localhost:5555
```

### Option 2: From Another Computer (Recommended)
From any computer on your network:
```
http://192.168.1.2:5555
```
(Replace `192.168.1.2` with your Pi's IP address)

### Option 3: From Your Windows PC
Open browser and navigate to:
```
http://YOUR_PI_IP:5555
```

To find your Pi's IP:
```bash
# On Raspberry Pi
hostname -I
```

---

## 🎨 Dashboard Features

### Summary Cards (Top Row)
- **Browser Visits** - Total web pages visited
- **Apps Used** - Total app sessions
- **Files Modified** - Total file operations
- **Commands Run** - Total terminal commands

### Activity Timeline Chart
- Shows activity by hour
- Four different lines:
  - 🔵 Browser activity
  - 🟣 Application usage
  - 🔷 File operations
  - 🟢 Terminal commands

### Top Applications Chart
- Bar chart showing most-used apps
- Sorted by total hours used
- Shows top 10 applications

### Top Websites Chart
- Horizontal bar chart
- Most visited domains
- Shows top 10 sites

### File Operations Chart
- Pie/doughnut chart showing:
  - Created
  - Modified
  - Deleted
  - Moved

### File Types Chart
- Bar chart of file types
- Shows which types you work with most
- Helps understand your workflow

---

## 📊 Using the Dashboard

### Changing Time Periods
Click the buttons at the top:
- **Today** - Activity from last 24 hours
- **This Week** - Activity from last 7 days
- **This Month** - Activity from last 30 days

All charts update automatically when you change the period.

### Auto-Refresh
- Dashboard auto-refreshes every 30 seconds
- Click the circular refresh button (bottom-right) for manual refresh

### Reading the Charts
- **Hover** over chart elements to see exact values
- **Click** legend items to show/hide data series
- Charts are interactive and zoomable

---

## 🔧 API Endpoints

If you want to build your own dashboard or integrate with other tools:

### Summary Statistics
```bash
curl http://192.168.1.2:5555/api/analytics/summary
```

Returns:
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

### Application Analytics
```bash
curl "http://192.168.1.2:5555/api/analytics/apps?period=day"
```

Parameters: `period=day|week|month`

### Website Analytics
```bash
curl "http://192.168.1.2:5555/api/analytics/websites?period=week"
```

### Activity Timeline
```bash
curl "http://192.168.1.2:5555/api/analytics/timeline?period=month"
```

### File Activity
```bash
curl "http://192.168.1.2:5555/api/analytics/files?period=day"
```

---

## 💾 Database Information

### Location
The SQLite database is created automatically:
```
~/activity_monitor/server/activity_monitor.db
```

### Size Management
The database will grow over time. To check size:
```bash
ls -lh ~/activity_monitor/server/activity_monitor.db
```

### Backup Database
```bash
# Create backup
cp activity_monitor.db activity_monitor_backup_$(date +%Y%m%d).db

# Or use SQLite backup
sqlite3 activity_monitor.db ".backup activity_monitor_backup.db"
```

### Clear Old Data (Optional)
If database gets too large, you can clear old data:

```bash
# Open SQLite
sqlite3 activity_monitor.db

# Delete data older than 90 days
DELETE FROM browser_activity WHERE timestamp < datetime('now', '-90 days');
DELETE FROM app_activity WHERE timestamp < datetime('now', '-90 days');
DELETE FROM file_activity WHERE timestamp < datetime('now', '-90 days');
DELETE FROM terminal_activity WHERE timestamp < datetime('now', '-90 days');

# Reclaim space
VACUUM;

# Exit
.exit
```

---

## 🎯 Example Use Cases

### 1. Track Productivity
- See which apps you spend most time in
- Identify time-wasting websites
- Analyze your working hours

### 2. Security Monitoring
- Monitor unauthorized file access
- Track suspicious terminal commands
- Detect unusual application usage

### 3. Habit Analysis
- See your browsing patterns
- Understand your work schedule
- Track file management habits

### 4. Time Tracking
- Calculate time spent on projects
- Bill clients based on app usage
- Optimize your workflow

---

## 🔍 Troubleshooting

### Dashboard doesn't load
1. Check server is running: `ps aux | grep python`
2. Verify port 5555 is accessible: `netstat -tulpn | grep 5555`
3. Check firewall settings
4. Try accessing from Pi directly first

### Charts show no data
1. Make sure data is being collected (check terminal logs)
2. Windows agent must be running
3. Chrome extension must be active
4. Wait a few minutes for data to accumulate

### Database errors
1. Check file permissions:
   ```bash
   ls -la ~/activity_monitor/server/activity_monitor.db
   ```
2. Ensure SQLAlchemy is installed:
   ```bash
   pip list | grep -i sqlalchemy
   ```

### Server crashes
1. Check Python version (needs 3.7+):
   ```bash
   python --version
   ```
2. Review error logs
3. Reinstall dependencies:
   ```bash
   pip install -r requirements_server.txt --break-system-packages --force-reinstall
   ```

---

## 📈 Advanced Features (Coming Soon)

Potential enhancements:
- Export reports to PDF
- Email daily/weekly summaries
- Set activity alerts/notifications
- Custom time ranges
- Data filtering and search
- Multiple user support
- Mobile app
- Integration with productivity tools

---

## 🔐 Security Notes

⚠️ **Important Security Considerations:**

1. **Network Access**
   - Dashboard is accessible to anyone on your network
   - No authentication by default
   - Consider using firewall rules to restrict access

2. **Sensitive Data**
   - Database contains all your activity
   - URLs, file paths, commands are stored
   - Keep database file secure

3. **Recommendations**
   - Don't expose port 5555 to the internet
   - Use VPN if accessing remotely
   - Regularly backup and encrypt database
   - Consider adding authentication (see below)

### Adding Basic Authentication (Optional)

To add password protection:

1. Install flask-httpauth:
```bash
pip install flask-httpauth --break-system-packages
```

2. Add to server_with_analytics.py:
```python
from flask_httpauth import HTTPBasicAuth
auth = HTTPBasicAuth()

users = {
    "admin": "your_password_here"
}

@auth.verify_password
def verify_password(username, password):
    if username in users and users[username] == password:
        return username

# Add @auth.login_required to dashboard route
@app.route('/')
@auth.login_required
def dashboard():
    return render_template('dashboard.html')
```

---

## 📝 Migration from Old Server

If you're upgrading from the basic server:

1. **Backup first!**
   ```bash
   cp server.py server_backup.py
   ```

2. **Stop old server**
   - Press Ctrl+C in the terminal

3. **Install new server**
   - Follow installation steps above

4. **Test**
   - Verify data collection still works
   - Check dashboard loads
   - Monitor for errors

5. **Old data**
   - Previous logs were only in terminal
   - New data will be in database
   - No migration needed

---

## 🎉 Enjoy Your Analytics!

You now have a powerful activity monitoring and analytics system!

**Quick Start Checklist:**
- ✅ Install dependencies
- ✅ Copy files to correct locations
- ✅ Create templates folder
- ✅ Run server_with_analytics.py
- ✅ Open dashboard in browser
- ✅ Start analyzing your activity!

For questions or issues, check the troubleshooting section or review the error logs.
