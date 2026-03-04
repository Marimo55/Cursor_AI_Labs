#!/usr/bin/env python3
"""
Quality Dashboard Generator
Aggregates all QA metrics into a single HTML dashboard
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
import sys


class DashboardGenerator:
    """Generate quality metrics dashboard"""
    
    def __init__(self, project_dir: str):
        self.project_dir = Path(project_dir)
        self.report_dir = self.project_dir / "reports"
        self.dashboard_dir = self.report_dir / "dashboard"
        self.dashboard_dir.mkdir(parents=True, exist_ok=True)
        
        self.metrics = {
            'test_coverage': 0.0,
            'test_passed': 0,
            'test_failed': 0,
            'test_total': 0,
            'code_quality_score': 0.0,
            'complexity_issues': 0,
            'security_critical': 0,
            'security_high': 0,
            'security_medium': 0,
            'performance_avg_response': 0.0,
            'performance_p95': 0.0,
            'error_rate': 0.0,
            'timestamp': datetime.now().isoformat()
        }
    
    def load_test_metrics(self):
        """Load test results and coverage"""
        print("📊 Loading test metrics...")
        
        coverage_file = self.report_dir / "coverage.json"
        if coverage_file.exists():
            with open(coverage_file) as f:
                data = json.load(f)
                self.metrics['test_coverage'] = data['totals']['percent_covered']
        
        test_report_file = self.report_dir / "test-report.json"
        if test_report_file.exists():
            with open(test_report_file) as f:
                data = json.load(f)
                summary = data.get('summary', {})
                self.metrics['test_total'] = summary.get('total', 0)
                self.metrics['test_passed'] = summary.get('passed', 0)
                self.metrics['test_failed'] = summary.get('failed', 0)
    
    def load_quality_metrics(self):
        """Load code quality metrics"""
        print("🔍 Loading code quality metrics...")
        
        pylint_file = self.report_dir / "pylint-report.txt"
        if pylint_file.exists():
            with open(pylint_file) as f:
                content = f.read()
                for line in content.split('\n'):
                    if "Your code has been rated" in line:
                        try:
                            score = float(line.split()[6].split('/')[0])
                            self.metrics['code_quality_score'] = score
                        except:
                            pass
        
        complexity_file = self.report_dir / "complexity.json"
        if complexity_file.exists():
            with open(complexity_file) as f:
                try:
                    data = json.load(f)
                    high_complexity = sum(
                        1 for item in data
                        if isinstance(item, dict) and item.get('complexity', 0) > 10
                    )
                    self.metrics['complexity_issues'] = high_complexity
                except:
                    pass
    
    def load_security_metrics(self):
        """Load security scan results"""
        print("🔒 Loading security metrics...")
        
        snyk_file = self.report_dir / "security" / "snyk-report.json"
        if snyk_file.exists():
            with open(snyk_file) as f:
                try:
                    data = json.load(f)
                    vulnerabilities = data.get('vulnerabilities', [])
                    
                    for vuln in vulnerabilities:
                        severity = vuln.get('severity', '').lower()
                        if severity == 'critical':
                            self.metrics['security_critical'] += 1
                        elif severity == 'high':
                            self.metrics['security_high'] += 1
                        elif severity == 'medium':
                            self.metrics['security_medium'] += 1
                except:
                    pass
        
        bandit_file = self.report_dir / "security" / "bandit-report.json"
        if bandit_file.exists():
            with open(bandit_file) as f:
                try:
                    data = json.load(f)
                    results = data.get('results', [])
                    high_severity = sum(
                        1 for r in results
                        if r.get('issue_severity') == 'HIGH'
                    )
                    self.metrics['security_high'] += high_severity
                except:
                    pass
    
    def load_performance_metrics(self):
        """Load performance test results"""
        print("⚡ Loading performance metrics...")
        
        k6_file = self.report_dir / "performance" / "k6-results.json"
        if k6_file.exists():
            durations = []
            errors = 0
            total = 0
            
            with open(k6_file) as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        if data.get('type') == 'Point':
                            metric = data.get('metric')
                            value = data.get('data', {}).get('value', 0)
                            
                            if metric == 'http_req_duration':
                                durations.append(value)
                            elif metric == 'http_req_failed':
                                total += 1
                                if value > 0:
                                    errors += 1
                    except:
                        continue
            
            if durations:
                self.metrics['performance_avg_response'] = sum(durations) / len(durations)
                sorted_durations = sorted(durations)
                p95_index = int(len(sorted_durations) * 0.95)
                self.metrics['performance_p95'] = sorted_durations[p95_index]
            
            if total > 0:
                self.metrics['error_rate'] = (errors / total) * 100
    
    def generate_html(self) -> str:
        """Generate HTML dashboard"""
        print("🎨 Generating dashboard HTML...")
        
        coverage_status = "✅" if self.metrics['test_coverage'] >= 80 else "⚠️"
        quality_status = "✅" if self.metrics['code_quality_score'] >= 8.0 else "⚠️"
        security_status = "✅" if self.metrics['security_critical'] == 0 else "❌"
        performance_status = "✅" if self.metrics['performance_avg_response'] < 500 else "⚠️"
        error_rate_status = "✅" if self.metrics['error_rate'] < 1.0 else "⚠️"
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QA Automation Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .header {{
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        
        h1 {{
            color: #2d3748;
            font-size: 32px;
            margin-bottom: 10px;
        }}
        
        .timestamp {{
            color: #718096;
            font-size: 14px;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        
        .metric-card {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .metric-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}
        
        .metric-title {{
            font-size: 14px;
            color: #718096;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .metric-status {{
            font-size: 24px;
        }}
        
        .metric-value {{
            font-size: 48px;
            font-weight: bold;
            color: #2d3748;
            margin-bottom: 10px;
        }}
        
        .metric-label {{
            font-size: 14px;
            color: #718096;
        }}
        
        .metric-details {{
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #e2e8f0;
        }}
        
        .detail-row {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 8px;
            font-size: 14px;
        }}
        
        .detail-label {{
            color: #718096;
        }}
        
        .detail-value {{
            color: #2d3748;
            font-weight: 600;
        }}
        
        .success {{
            color: #48bb78;
        }}
        
        .warning {{
            color: #ed8936;
        }}
        
        .error {{
            color: #f56565;
        }}
        
        .footer {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
            color: #718096;
            font-size: 14px;
        }}
        
        .report-links {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 15px;
        }}
        
        .report-link {{
            display: inline-block;
            padding: 8px 16px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            font-size: 14px;
            transition: background 0.3s;
        }}
        
        .report-link:hover {{
            background: #5a67d8;
        }}
        
        .progress-bar {{
            width: 100%;
            height: 8px;
            background: #e2e8f0;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 10px;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #48bb78 0%, #38a169 100%);
            transition: width 0.3s;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎯 QA Automation Dashboard</h1>
            <div class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
        </div>
        
        <div class="metrics-grid">
            <!-- Test Coverage -->
            <div class="metric-card">
                <div class="metric-header">
                    <div class="metric-title">Test Coverage</div>
                    <div class="metric-status">{coverage_status}</div>
                </div>
                <div class="metric-value">{self.metrics['test_coverage']:.1f}%</div>
                <div class="metric-label">Target: 80%+</div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {self.metrics['test_coverage']}%"></div>
                </div>
                <div class="metric-details">
                    <div class="detail-row">
                        <span class="detail-label">Total Tests:</span>
                        <span class="detail-value">{self.metrics['test_total']}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Passed:</span>
                        <span class="detail-value success">{self.metrics['test_passed']}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Failed:</span>
                        <span class="detail-value {'error' if self.metrics['test_failed'] > 0 else 'success'}">{self.metrics['test_failed']}</span>
                    </div>
                </div>
            </div>
            
            <!-- Code Quality -->
            <div class="metric-card">
                <div class="metric-header">
                    <div class="metric-title">Code Quality</div>
                    <div class="metric-status">{quality_status}</div>
                </div>
                <div class="metric-value">{self.metrics['code_quality_score']:.1f}/10</div>
                <div class="metric-label">Target: 8.0+</div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {self.metrics['code_quality_score'] * 10}%"></div>
                </div>
                <div class="metric-details">
                    <div class="detail-row">
                        <span class="detail-label">High Complexity:</span>
                        <span class="detail-value {'warning' if self.metrics['complexity_issues'] > 0 else 'success'}">{self.metrics['complexity_issues']}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Target Complexity:</span>
                        <span class="detail-value">&lt;10</span>
                    </div>
                </div>
            </div>
            
            <!-- Security -->
            <div class="metric-card">
                <div class="metric-header">
                    <div class="metric-title">Security</div>
                    <div class="metric-status">{security_status}</div>
                </div>
                <div class="metric-value">{self.metrics['security_critical']}</div>
                <div class="metric-label">Critical Vulnerabilities</div>
                <div class="metric-details">
                    <div class="detail-row">
                        <span class="detail-label">Critical:</span>
                        <span class="detail-value error">{self.metrics['security_critical']}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">High:</span>
                        <span class="detail-value warning">{self.metrics['security_high']}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Medium:</span>
                        <span class="detail-value">{self.metrics['security_medium']}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Target:</span>
                        <span class="detail-value">0 Critical</span>
                    </div>
                </div>
            </div>
            
            <!-- Performance -->
            <div class="metric-card">
                <div class="metric-header">
                    <div class="metric-title">Performance</div>
                    <div class="metric-status">{performance_status}</div>
                </div>
                <div class="metric-value">{self.metrics['performance_avg_response']:.0f}ms</div>
                <div class="metric-label">Average Response Time</div>
                <div class="metric-details">
                    <div class="detail-row">
                        <span class="detail-label">P95:</span>
                        <span class="detail-value">{self.metrics['performance_p95']:.0f}ms</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Target:</span>
                        <span class="detail-value">&lt;500ms</span>
                    </div>
                </div>
            </div>
            
            <!-- Error Rate -->
            <div class="metric-card">
                <div class="metric-header">
                    <div class="metric-title">Error Rate</div>
                    <div class="metric-status">{error_rate_status}</div>
                </div>
                <div class="metric-value">{self.metrics['error_rate']:.2f}%</div>
                <div class="metric-label">Target: &lt;1%</div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {min(self.metrics['error_rate'] * 100, 100)}%; background: {'linear-gradient(90deg, #f56565 0%, #e53e3e 100%)' if self.metrics['error_rate'] >= 1 else 'linear-gradient(90deg, #48bb78 0%, #38a169 100%)'}"></div>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <h3 style="margin-bottom: 15px; color: #2d3748;">Detailed Reports</h3>
            <div class="report-links">
                <a href="../pytest-report.html" class="report-link">📊 Test Report</a>
                <a href="../coverage/index.html" class="report-link">📈 Coverage Report</a>
                <a href="../pylint-report.txt" class="report-link">🔍 Code Quality</a>
                <a href="../security/zap-report.html" class="report-link">🔒 Security Scan</a>
                <a href="../performance/k6-results.json" class="report-link">⚡ Performance Results</a>
            </div>
            <p style="margin-top: 20px;">QA Automation System v1.0.0</p>
        </div>
    </div>
</body>
</html>"""
        
        return html
    
    def save_dashboard(self, html: str):
        """Save dashboard HTML"""
        dashboard_file = self.dashboard_dir / "index.html"
        with open(dashboard_file, 'w') as f:
            f.write(html)
        
        print(f"✅ Dashboard saved: {dashboard_file}")
    
    def save_metrics_json(self):
        """Save metrics as JSON"""
        metrics_file = self.dashboard_dir / "metrics.json"
        with open(metrics_file, 'w') as f:
            json.dump(self.metrics, f, indent=2)
        
        print(f"✅ Metrics saved: {metrics_file}")
    
    def generate(self):
        """Generate complete dashboard"""
        print("\n🎨 Generating Quality Dashboard...")
        print("=" * 60)
        
        self.load_test_metrics()
        self.load_quality_metrics()
        self.load_security_metrics()
        self.load_performance_metrics()
        
        html = self.generate_html()
        self.save_dashboard(html)
        self.save_metrics_json()
        
        print("=" * 60)
        print("✅ Dashboard generation complete!")
        print(f"\nView dashboard: {self.dashboard_dir / 'index.html'}")


def main():
    """Main entry point"""
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    generator = DashboardGenerator(project_dir)
    generator.generate()


if __name__ == "__main__":
    main()
