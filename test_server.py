# test_server.py
from flask import Flask, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/api/activity', methods=['POST'])
def receive_activity():
    data = request.json
    print(f"\n📊 Activity Received:")
    print(f"   URL: {data.get('url')}")
    print(f"   Title: {data.get('title')}")
    print(f"   Time: {data.get('visit_time')}")
    print(f"   Incognito: {data.get('is_incognito')}")
    return {'status': 'success'}, 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5555)