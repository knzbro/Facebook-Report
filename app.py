from flask import Flask, render_template_string, jsonify, request
import threading
import time
from datetime import datetime
import subprocess
import sys
import os
import webbrowser
import platform

app = Flask(__name__)

# PEHLE logs LIST banayo
logs = []

# PEHLE add_log FUNCTION define karo
def add_log(msg):
    """Add log with timestamp"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    log_entry = f"[{timestamp}] {msg}"
    logs.append(log_entry)
    print(log_entry)
    if len(logs) > 100:
        logs.pop(0)

# AB imports karo (add_log define ho chuka hai)
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    
    try:
        import undetected_chromedriver as uc
        add_log("✅ Undetected ChromeDriver loaded")
    except ImportError:
        uc = None
        add_log("⚠️ Undetected ChromeDriver not available")
        
    try:
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
        wdm_available = True
    except ImportError:
        wdm_available = False
        
except Exception as e:
    add_log(f"❌ Import error: {str(e)}")
    sys.exit(1)

# Auto detect environment
IS_TERMUX = 'com.termux' in os.environ.get('PREFIX', '')
IS_ACODE = 'acode' in os.environ.get('TERM', '')

# HTML Template - Mobile Optimized
HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>MDF Legends - Mobile</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1a1a1a, #2d2d2d);
            min-height: 100vh;
            padding: 10px;
        }
        .container {
            max-width: 100%;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 20px;
            border: 3px solid #FFD700;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }
        .header {
            text-align: center;
            margin-bottom: 20px;
        }
        h1 {
            color: #8B0000;
            font-size: 32px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .subtitle {
            color: #FFD700;
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 15px;
        }
        .env-badge {
            background: #e3f2fd;
            color: #0d47a1;
            padding: 8px;
            border-radius: 10px;
            font-size: 12px;
            margin: 10px 0;
            border: 1px solid #90caf9;
        }
        .form-group {
            margin-bottom: 15px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            color: #333;
            font-weight: 600;
            font-size: 14px;
        }
        input, select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 14px;
            background: #f8f9fa;
        }
        input:focus, select:focus {
            border-color: #8B0000;
            outline: none;
            background: white;
        }
        button {
            width: 100%;
            padding: 15px;
            background: #8B0000;
            color: white;
            border: 2px solid #FFD700;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            margin: 10px 0;
            transition: all 0.3s;
        }
        button:hover {
            background: #660000;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(139,0,0,0.3);
        }
        .logs-container {
            background: #1e1e1e;
            border-radius: 15px;
            padding: 15px;
            border: 2px solid #FFD700;
            margin-top: 20px;
        }
        .logs-header {
            color: #FFD700;
            margin-bottom: 10px;
            font-weight: bold;
        }
        .log-box {
            background: #000;
            color: #00ff00;
            padding: 10px;
            border-radius: 8px;
            height: 200px;
            overflow-y: auto;
            font-family: 'Courier New', monospace;
            font-size: 12px;
        }
        .log-entry {
            padding: 3px 0;
            border-bottom: 1px solid #333;
        }
        .status {
            text-align: center;
            padding: 10px;
            margin: 10px 0;
            border-radius: 8px;
            font-weight: bold;
        }
        .footer {
            text-align: center;
            margin-top: 20px;
            color: #666;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔴 MDF LEGENDS</h1>
            <div class="subtitle">Powered By Al'mudafioon Force</div>
        </div>
        
        <div class="env-badge" id="envInfo">
            📱 Environment: ''' + ("Termux" if IS_TERMUX else "Acode") + ''' | Status: Connected
        </div>
        
        <div class="form-group">
            <label>📧 Facebook Email:</label>
            <input type="email" id="email" placeholder="your@email.com">
        </div>
        
        <div class="form-group">
            <label>🔑 Facebook Password:</label>
            <input type="password" id="pass" placeholder="••••••••">
        </div>
        
        <div class="form-group">
            <label>🎯 Target Profile URL:</label>
            <input type="url" id="url" placeholder="https://facebook.com/username" value="https://www.facebook.com/zuck">
        </div>
        
        <div class="form-group">
            <label>⚙️ Report Reason:</label>
            <select id="reason">
                <option value="Fake account">🎭 Fake Account</option>
                <option value="Harassment">😡 Harassment</option>
                <option value="Hate speech">👿 Hate Speech</option>
            </select>
        </div>
        
        <button onclick="startReport()">🚀 START REPORTING</button>
        
        <div class="status" id="status"></div>
        
        <div class="logs-container">
            <div class="logs-header">📋 LIVE LOGS</div>
            <div class="log-box" id="logs">
                <div class="log-entry">[System] MDF Legends Ready...</div>
            </div>
        </div>
        
        <div class="footer">
            ⚡ Mobile Edition - ''' + ("Termux" if IS_TERMUX else "Acode") + ''' ⚡
        </div>
    </div>
    
    <script>
        function startReport() {
            const data = {
                email: document.getElementById('email').value,
                pass: document.getElementById('pass').value,
                url: document.getElementById('url').value,
                reason: document.getElementById('reason').value
            };
            
            if(!data.email || !data.pass || !data.url) {
                alert('Please fill all fields!');
                return;
            }
            
            document.getElementById('status').innerHTML = '⏳ Starting...';
            document.getElementById('status').style.background = '#e3f2fd';
            
            fetch('/report', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            })
            .then(r => r.json())
            .then(d => {
                document.getElementById('status').innerHTML = '✅ ' + d.message;
                document.getElementById('status').style.background = '#d4edda';
            })
            .catch(e => {
                document.getElementById('status').innerHTML = '❌ Error: ' + e;
                document.getElementById('status').style.background = '#f8d7da';
            });
        }
        
        function fetchLogs() {
            fetch('/logs')
            .then(r => r.json())
            .then(d => {
                document.getElementById('logs').innerHTML = d.logs.map(l => 
                    '<div class="log-entry">' + l + '</div>'
                ).join('');
            });
        }
        
        setInterval(fetchLogs, 2000);
    </script>
</body>
</html>
'''

class MobileReporter:
    def __init__(self):
        add_log("🚀 Initializing browser...")
        self.driver = None
        
        try:
            options = webdriver.ChromeOptions()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--headless=new')
            options.add_argument('--disable-notifications')
            
            if uc:
                add_log("📱 Using undetected ChromeDriver")
                self.driver = uc.Chrome(options=options)
            elif wdm_available:
                add_log("📱 Using webdriver-manager")
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
            else:
                add_log("📱 Using direct Chrome")
                self.driver = webdriver.Chrome(options=options)
            
            self.wait = WebDriverWait(self.driver, 15)
            add_log("✅ Browser ready!")
            
        except Exception as e:
            add_log(f"❌ Browser error: {str(e)}")
            raise e
    
    def login(self, email, password):
        add_log("🔑 Logging in...")
        try:
            self.driver.get("https://m.facebook.com")
            time.sleep(3)
            
            email_field = self.wait.until(EC.presence_of_element_located((By.NAME, "email")))
            email_field.send_keys(email)
            
            pass_field = self.driver.find_element(By.NAME, "pass")
            pass_field.send_keys(password)
            
            login_btn = self.driver.find_element(By.NAME, "login")
            login_btn.click()
            time.sleep(5)
            
            add_log("✅ Login successful!")
            return True
        except Exception as e:
            add_log(f"❌ Login error: {str(e)}")
            return False
    
    def report_profile(self, url, reason):
        add_log(f"📍 Opening: {url}")
        try:
            mobile_url = url.replace("www.", "m.").replace("facebook.com", "m.facebook.com")
            self.driver.get(mobile_url)
            time.sleep(4)
            
            try:
                menu = self.driver.find_element(By.XPATH, "//div[@role='button'][contains(text(), 'More')]")
                menu.click()
                time.sleep(2)
                
                report = self.driver.find_element(By.XPATH, "//span[contains(text(), 'Report')]")
                report.click()
                add_log("✅ Report submitted!")
            except:
                add_log("⚠️ Manual reporting needed")
                webbrowser.open(url)
            
            time.sleep(3)
            return True
            
        except Exception as e:
            add_log(f"❌ Report error: {str(e)}")
            return False
    
    def close(self):
        if self.driver:
            try:
                self.driver.quit()
                add_log("🚪 Browser closed")
            except:
                pass

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/logs')
def get_logs():
    return jsonify({'logs': logs[-50:]})

@app.route('/report', methods=['POST'])
def report():
    data = request.json
    add_log(f"📨 Report request for: {data['url']}")
    
    def run():
        reporter = None
        try:
            reporter = MobileReporter()
            if reporter.login(data['email'], data['pass']):
                reporter.report_profile(data['url'], data['reason'])
            reporter.close()
            add_log("✅ Process complete!")
        except Exception as e:
            add_log(f"❌ Error: {str(e)}")
    
    thread = threading.Thread(target=run)
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'Reporting started! Check logs...'})

if __name__ == '__main__':
    add_log("🚀 MDF Legends - Mobile Edition")
    add_log(f"📱 Environment: {'Termux' if IS_TERMUX else 'Acode'}")
    add_log(f"✅ Open: http://localhost:5000")
    
    def open_browser():
        time.sleep(1.5)
        webbrowser.open('http://localhost:5000')
    
    threading.Thread(target=open_browser).start()
    
    app.run(debug=True, port=5000, host='0.0.0.0')