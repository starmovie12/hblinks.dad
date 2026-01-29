from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup
import os
import re

app = Flask(__name__)

def get_priority_link(url):
    try:
        # Browser बनकर Request भेजेंगे
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code != 200:
            return {"status": "fail", "message": f"Cannot open page. Status: {response.status_code}"}

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # --- PRIORITY 1: HubCloud ---
        # Aisa link dhoondo jisme 'hubcloud.foo' ho
        hubcloud = soup.find('a', href=lambda href: href and "hubcloud.foo" in href)
        
        if hubcloud:
            return {
                "status": "success", 
                "link": hubcloud['href'], 
                "source": "HubCloud (Priority 1)"
            }
            
        # --- PRIORITY 2: HubDrive ---
        # Agar HubCloud nahi mila, to ye chalega
        hubdrive = soup.find('a', href=lambda href: href and "hubdrive.space" in href)
        
        if hubdrive:
            return {
                "status": "success", 
                "link": hubdrive['href'], 
                "source": "HubDrive (Priority 2)"
            }
            
        # --- PRIORITY 3: Not Found ---
        return {"status": "fail", "message": "Not Found"}

    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.route('/', methods=['GET'])
def home():
    return "Priority Solver API is Running! 🚀"

@app.route('/solve', methods=['GET'])
def solve():
    target_url = request.args.get('url')
    if not target_url:
        return jsonify({"status": "error", "message": "URL missing"}), 400
        
    result = get_priority_link(target_url)
    return jsonify(result)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
