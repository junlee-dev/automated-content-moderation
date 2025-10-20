from flask import Flask, render_template, jsonify, request
import json
import os
from datetime import datetime
import re

app = Flask(__name__)

def parse_log_file():
    """Parse the moderation log file and return structured data"""
    log_path = "logs/moderation_log.txt"
    results = []
    
    if not os.path.exists(log_path):
        return results
    
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Split by entries (each entry is a dictionary string)
        entries = content.strip().split('\n')
        
        for entry in entries:
            if entry.strip():
                try:
                    # Parse dictionary string
                    entry_data = eval(entry)
                    results.append(entry_data)
                except:
                    # Skip malformed entries
                    continue
                    
    except Exception as e:
        print(f"Error parsing log file: {e}")
    
    return results

def get_statistics(results):
    """Calculate statistics from moderation results"""
    total_articles = len(results)
    flagged_articles = sum(1 for r in results if r.get('moderation', {}).get('flagged', False))
    safe_articles = total_articles - flagged_articles
    
    severity_counts = {'risk: high': 0, 'risk: medium': 0, 'risk: low': 0, 'risk: none': 0}
    source_counts = {}
    
    for result in results:
        moderation = result.get('moderation', {})
        severity = moderation.get('severity', 'risk: none')
        source = result.get('source', 'Unknown')
        
        severity_counts[severity] += 1
        source_counts[source] = source_counts.get(source, 0) + 1
    
    return {
        'total_articles': total_articles,
        'flagged_articles': flagged_articles,
        'safe_articles': safe_articles,
        'severity_counts': severity_counts,
        'source_counts': source_counts,
        'flag_rate': (flagged_articles / total_articles * 100) if total_articles > 0 else 0
    }

@app.route('/')
def dashboard():
    """Main dashboard page"""
    results = parse_log_file()
    stats = get_statistics(results)
    
    # Get recent results (last 20)
    recent_results = results[-20:] if len(results) > 20 else results
    
    return render_template('dashboard.html', 
                         results=recent_results, 
                         stats=stats,
                         total_results=len(results))

@app.route('/api/results')
def api_results():
    """API endpoint for getting all results"""
    results = parse_log_file()
    return jsonify(results)

@app.route('/api/statistics')
def api_statistics():
    """API endpoint for getting statistics"""
    results = parse_log_file()
    stats = get_statistics(results)
    return jsonify(stats)

@app.route('/api/flagged')
def api_flagged():
    """API endpoint for getting only flagged content"""
    results = parse_log_file()
    flagged = [r for r in results if r.get('moderation', {}).get('flagged', False)]
    return jsonify(flagged)

if __name__ == '__main__':
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    print("Starting News Moderation Dashboard...")
    print("Dashboard will be available at: http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)
