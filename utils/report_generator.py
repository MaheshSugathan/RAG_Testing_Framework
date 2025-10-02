"""
Report Generator
Generates comprehensive HTML and JSON test reports.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
from jinja2 import Template


class ReportGenerator:
    """
    Generate test reports in multiple formats.
    
    Features:
    - HTML reports with charts and visualizations
    - JSON reports for programmatic access
    - Custom report templates
    - Historical test data tracking
    """
    
    def __init__(self, config):
        """
        Initialize Report Generator
        
        Args:
            config: TestConfig object with configuration settings
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.report_dir = Path(config.report_output_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)
    
    async def generate_report(
        self,
        test_results: List[Any]
    ) -> Path:
        """
        Generate test report in configured format.
        
        Args:
            test_results: List of TestResult objects
            
        Returns:
            Path to generated report
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Generate JSON report
        json_path = self.report_dir / f"test_report_{timestamp}.json"
        self._generate_json_report(test_results, json_path)
        
        # Generate HTML report if configured
        if self.config.report_format in ["html", "both"]:
            html_path = self.report_dir / f"test_report_{timestamp}.html"
            self._generate_html_report(test_results, html_path)
            return html_path
        
        return json_path
    
    def _generate_json_report(
        self,
        test_results: List[Any],
        output_path: Path
    ):
        """Generate JSON report"""
        report_data = {
            "generated_at": datetime.now().isoformat(),
            "summary": self._calculate_summary(test_results),
            "test_results": [r.dict() for r in test_results]
        }
        
        with open(output_path, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        self.logger.info(f"Generated JSON report: {output_path}")
    
    def _generate_html_report(
        self,
        test_results: List[Any],
        output_path: Path
    ):
        """Generate HTML report"""
        summary = self._calculate_summary(test_results)
        
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>RAG Testing Framework Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        h1 { color: #333; }
        .summary { background: #f0f0f0; padding: 20px; margin: 20px 0; }
        .metric { display: inline-block; margin: 10px 20px; }
        .metric-value { font-size: 24px; font-weight: bold; }
        .passed { color: green; }
        .failed { color: red; }
        .error { color: orange; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background-color: #4CAF50; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <h1>RAG Testing Framework Report</h1>
    <p>Generated: {{ generated_at }}</p>
    
    <div class="summary">
        <h2>Summary</h2>
        <div class="metric">
            <div>Total Tests</div>
            <div class="metric-value">{{ summary.total_tests }}</div>
        </div>
        <div class="metric">
            <div>Passed</div>
            <div class="metric-value passed">{{ summary.passed }}</div>
        </div>
        <div class="metric">
            <div>Failed</div>
            <div class="metric-value failed">{{ summary.failed }}</div>
        </div>
        <div class="metric">
            <div>Errors</div>
            <div class="metric-value error">{{ summary.errors }}</div>
        </div>
        <div class="metric">
            <div>Pass Rate</div>
            <div class="metric-value">{{ "%.1f"|format(summary.pass_rate) }}%</div>
        </div>
        <div class="metric">
            <div>Average Score</div>
            <div class="metric-value">{{ "%.2f"|format(summary.average_score) }}</div>
        </div>
    </div>
    
    <h2>Test Results</h2>
    <table>
        <tr>
            <th>Test ID</th>
            <th>Test Name</th>
            <th>Status</th>
            <th>Score</th>
            <th>Execution Time</th>
        </tr>
        {% for result in test_results %}
        <tr>
            <td>{{ result.test_id }}</td>
            <td>{{ result.test_name }}</td>
            <td class="{{ result.status.lower() }}">{{ result.status }}</td>
            <td>{{ "%.2f"|format(result.score) }}</td>
            <td>{{ "%.2f"|format(result.execution_time) }}s</td>
        </tr>
        {% endfor %}
    </table>
    
    <h2>Detailed Metrics</h2>
    <table>
        <tr>
            <th>Test ID</th>
            <th>Faithfulness</th>
            <th>Answer Relevancy</th>
            <th>Context Precision</th>
            <th>Context Recall</th>
            <th>Answer Correctness</th>
        </tr>
        {% for result in test_results %}
        <tr>
            <td>{{ result.test_id }}</td>
            <td>{{ "%.2f"|format(result.metrics.get('faithfulness', 0)) }}</td>
            <td>{{ "%.2f"|format(result.metrics.get('answer_relevancy', 0)) }}</td>
            <td>{{ "%.2f"|format(result.metrics.get('context_precision', 0)) }}</td>
            <td>{{ "%.2f"|format(result.metrics.get('context_recall', 0)) }}</td>
            <td>{{ "%.2f"|format(result.metrics.get('answer_correctness', 0)) }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
        """
        
        template = Template(html_template)
        html_content = template.render(
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            summary=summary,
            test_results=[r.dict() for r in test_results]
        )
        
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        self.logger.info(f"Generated HTML report: {output_path}")
    
    def _calculate_summary(self, test_results: List[Any]) -> Dict[str, Any]:
        """Calculate summary statistics"""
        total = len(test_results)
        passed = len([r for r in test_results if r.status == "PASSED"])
        failed = len([r for r in test_results if r.status == "FAILED"])
        errors = len([r for r in test_results if r.status == "ERROR"])
        
        avg_score = sum(r.score for r in test_results) / total if total > 0 else 0
        
        return {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": (passed / total) * 100 if total > 0 else 0,
            "average_score": avg_score
        }
