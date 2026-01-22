"""
Print all insights from data/insights/*.json in a table format.

Usage:
    python3 view_insights.py
"""

import json
from pathlib import Path


def format_json(data, indent=2) -> str:
    """Format JSON data as pretty string."""
    if not data:
        return "N/A"
    if isinstance(data, str):
        return data
    return json.dumps(data, indent=indent)


def main():
    insights_dir = Path(__file__).parent / "data" / "insights"
    
    if not insights_dir.exists():
        print("No insights directory found!")
        return
    
    json_files = list(insights_dir.glob("*.json"))
    
    if not json_files:
        print("No insight files found!")
        return
    
    print(f"\nTotal: {len(json_files)} videos analyzed\n")
    
    for filepath in sorted(json_files):
        try:
            with open(filepath, "r") as f:
                data = json.load(f)
            
            video_id = data.get("video_id", "?")
            title = data.get("video_title", "?")
            insights = data.get("insights", {})
            
            print("=" * 100)
            print(f"VIDEO ID: {video_id}")
            print(f"TITLE: {title}")
            print("=" * 100)
            
            # Marketing Insights
            print("\n📊 MARKETING INSIGHTS:")
            print("-" * 50)
            print(format_json(insights.get("marketing_insights", "N/A")))
            
            # GTM Insights
            print("\n🚀 GTM INSIGHTS:")
            print("-" * 50)
            print(format_json(insights.get("gtm_insights", "N/A")))
            
            # Pattern Insights
            print("\n� PATTERN INSIGHTS:")
            print("-" * 50)
            print(format_json(insights.get("pattern_insights", "N/A")))
            
            print("\n")
            
        except Exception as e:
            print(f"Error reading {filepath.name}: {e}")
    
    print("=" * 100)
    print("END OF REPORT")
    print("=" * 100)


if __name__ == "__main__":
    main()
