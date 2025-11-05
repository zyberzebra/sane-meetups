
#!/usr/bin/env python3
"""
GitHub Meetings Parser
Parses open GitHub issues to extract meeting information and generates:
- meetings.yaml (structured data)
- index.html (website)
- meetings.ics (calendar feed)
"""

import os
import re
import yaml
from datetime import datetime
from github import Github
import markdown
from icalendar import Calendar, Event

# Configuration
REPO_NAME = os.environ.get('GITHUB_REPOSITORY', 'user/repo')
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN')
DATA_DIR = 'data'
PUBLIC_DIR = 'public'

def parse_issue_date(title, body):
    """
    Extract date and time from issue title or body.
    Supports formats: YYYY-MM-DD or YYYY-MM-DD HH:MM
    Returns: (date_str, time_str) or (None, None)
    """
    text = title + "\n" + (body or "")
    
    # Pattern for date with optional time
    pattern_with_time = r'(\d{4}-\d{2}-\d{2})(?:\s+(\d{2}:\d{2}))?'
    match = re.search(pattern_with_time, text)
    
    if match:
        date_str = match.group(1)
        time_str = match.group(2) or "00:00"
        return date_str, time_str
    
    return None, None

def fetch_open_issues(repo):
    """Fetch all open issues from the repository."""
    meetings = []
    issues = repo.get_issues(state='open')
    
    for issue in issues:
        date_str, time_str = parse_issue_date(issue.title, issue.body or "")
        
        if date_str:
            meetings.append({
                'title': issue.title,
                'date': date_str,
                'time': time_str,
                'url': issue.html_url,
                'body': issue.body or "",
                'number': issue.number
            })
    
    # Sort by date (newest first)
    meetings.sort(key=lambda x: (x['date'], x['time']), reverse=True)
    return meetings

def update_meetings_yaml(meetings):
    """Save meetings to YAML file."""
    os.makedirs(DATA_DIR, exist_ok=True)
    filepath = os.path.join(DATA_DIR, 'meetings.yaml')
    
    with open(filepath, 'w') as f:
        yaml.dump(meetings, f, default_flow_style=False, allow_unicode=True)
    
    print(f"✓ Updated {filepath} with {len(meetings)} meetings")

def generate_html(meetings):
    """Generate HTML page with monospace styling."""
    os.makedirs(PUBLIC_DIR, exist_ok=True)
    
    today = datetime.now().date()
    upcoming = []
    past = []
    
    for meeting in meetings:
        meeting_date = datetime.strptime(meeting['date'], '%Y-%m-%d').date()
        if meeting_date >= today:
            upcoming.append(meeting)
        else:
            past.append(meeting)
    
    # Separate most recent past and next upcoming
    most_recent = past[0] if past else None
    next_meeting = upcoming[-1] if upcoming else None
    
    # Convert markdown bodies to HTML
    def md_to_html(text):
        return markdown.markdown(text, extensions=['extra', 'nl2br'])
    
    # Generate meeting card HTML
    def meeting_card(meeting):
        if not meeting:
            return '<p class="empty">No meetings found</p>'
        
        body_html = md_to_html(meeting['body'])
        return f'<div class="meeting-card"><a href="{meeting["url"]}" class="meeting-title" target="_blank" rel="noopener">{meeting["title"]}</a><p class="date">{meeting["date"]} at {meeting["time"]}</p><div class="body">{body_html}</div></div>'
    
    # Generate archive items
    archive_html = ""
    for m in meetings:
        archive_html += f'<article class="archive-item"><h4><a href="{m["url"]}" target="_blank" rel="noopener">{m["title"]}</a></h4><p class="date">{m["date"]} at {m["time"]}</p></article>'
    
    repo_url = f"https://github.com/{REPO_NAME}"
    last_updated = datetime.now().strftime('%Y-%m-%d %H:%M UTC')
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Team Meetings</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>📅 Team Meetings</h1>
        <p class="subtitle">Meeting schedule from GitHub Issues</p>
    </header>
    
    <main>
        <div class="grid">
            <section class="recent-meeting">
                <h2>Most Recent</h2>
                {meeting_card(most_recent)}
            </section>
            
            <section class="upcoming-meeting">
                <h2>Upcoming</h2>
                {meeting_card(next_meeting)}
                <p class="calendar-link">
                    <a href="meetings.ics" class="button">📅 Subscribe to Calendar</a>
                </p>
            </section>
        </div>
        
        <details class="archive">
            <summary>📦 All Meetings Archive ({len(meetings)} total)</summary>
            <div class="archive-list">
                {archive_html}
            </div>
        </details>
    </main>
    
    <footer>
        <p>Last updated: {last_updated}</p>
        <p><a href="{repo_url}">View on GitHub</a></p>
    </footer>
</body>
</html>"""
    
    filepath = os.path.join(PUBLIC_DIR, 'index.html')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✓ Generated {filepath}")

def generate_ics(meetings):
    """Generate iCalendar file."""
    cal = Calendar()
    cal.add('prodid', '-//GitHub Meetings//EN')
    cal.add('version', '2.0')
    cal.add('calscale', 'GREGORIAN')
    cal.add('method', 'PUBLISH')
    cal.add('x-wr-calname', 'Team Meetings')
    
    for meeting in meetings:
        event = Event()
        
        # Parse datetime
        dt_str = f"{meeting['date']} {meeting['time']}"
        dt_start = datetime.strptime(dt_str, '%Y-%m-%d %H:%M')
        
        event.add('summary', meeting['title'])
        event.add('dtstart', dt_start)
        event.add('dtend', dt_start)
        event.add('dtstamp', datetime.now())
        event.add('uid', f"meeting-{meeting['number']}@github-meetings")
        event.add('description', meeting['body'])
        event.add('url', meeting['url'])
        
        cal.add_component(event)
    
    filepath = os.path.join(PUBLIC_DIR, 'meetings.ics')
    with open(filepath, 'wb') as f:
        f.write(cal.to_ical())
    
    print(f"✓ Generated {filepath}")

def generate_css():
    """Generate monospace CSS styling."""
    css = """/* Monospace Meetings Stylesheet */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --mono-font: 'Courier New', 'Courier', monospace;
    --char-width: 0.6em;
    --line-height: 1.5;
    --bg: #f5f5f5;
    --fg: #1a1a1a;
    --border: #333;
    --accent: #0066cc;
}

body {
    font-family: var(--mono-font);
    line-height: var(--line-height);
    background: var(--bg);
    color: var(--fg);
    padding: 2rem;
    max-width: 120ch;
    margin: 0 auto;
}

header {
    text-align: center;
    border-bottom: 2px solid var(--border);
    padding-bottom: 1rem;
    margin-bottom: 2rem;
}

h1 { font-size: 2rem; }
h2 { font-size: 1.5rem; margin-bottom: 1rem; }
h3 { font-size: 1.2rem; }

.subtitle {
    color: #666;
    margin-top: 0.5rem;
}

.grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2rem;
    margin-bottom: 2rem;
}

@media (max-width: 768px) {
    .grid { grid-template-columns: 1fr; }
}

.meeting-card {
    border: 1px solid var(--border);
    padding: 1rem;
    background: white;
}

.meeting-title {
    color: var(--accent);
    text-decoration: underline;
    font-weight: bold;
    display: block;
}

.date {
    color: #666;
    margin: 0.5rem 0;
}

.body {
    margin-top: 1rem;
    border-top: 1px dashed #ccc;
    padding-top: 1rem;
}

.body h3 {
    margin-top: 1rem;
    margin-bottom: 0.5rem;
}

.body ul, .body ol {
    margin-left: 2rem;
    margin-top: 0.5rem;
}

.body p {
    margin-bottom: 0.5rem;
}

.empty {
    color: #999;
    font-style: italic;
}

.button {
    display: inline-block;
    padding: 0.5rem 1rem;
    background: var(--accent);
    color: white;
    text-decoration: none;
    border: 2px solid var(--border);
    margin-top: 1rem;
}

.button:hover {
    background: #0052a3;
}

.calendar-link {
    margin-top: 1rem;
}

.archive {
    border: 2px solid var(--border);
    padding: 1rem;
    margin-top: 2rem;
    background: white;
}

.archive summary {
    cursor: pointer;
    font-weight: bold;
    font-size: 1.2rem;
    padding: 0.5rem;
}

.archive summary:hover {
    background: #ffffcc;
}

.archive-list {
    margin-top: 1rem;
}

.archive-item {
    border-top: 1px dashed #ccc;
    padding: 1rem 0;
}

.archive-item:first-child {
    border-top: none;
}

.archive-item h4 {
    margin-bottom: 0.25rem;
}

.archive-item a {
    color: var(--accent);
    text-decoration: underline;
}

footer {
    text-align: center;
    margin-top: 3rem;
    padding-top: 1rem;
    border-top: 2px solid var(--border);
    color: #666;
}

a {
    color: var(--accent);
}

a:hover {
    background: #ffffcc;
}

pre {
    background: #f0f0f0;
    border: 1px solid var(--border);
    padding: 1rem;
    overflow-x: auto;
    margin: 0.5rem 0;
}

code {
    font-family: var(--mono-font);
    background: #f0f0f0;
    padding: 0.2rem 0.4rem;
}

pre code {
    background: none;
    padding: 0;
}
"""
    
    filepath = os.path.join(PUBLIC_DIR, 'style.css')
    with open(filepath, 'w') as f:
        f.write(css)
    
    print(f"✓ Generated {filepath}")

def main():
    """Main execution function."""
    print("🚀 GitHub Meetings Parser")
    print("=" * 50)
    
    # Initialize GitHub client
    g = Github(GITHUB_TOKEN)
    repo = g.get_repo(REPO_NAME)
    
    print(f"📂 Repository: {REPO_NAME}")
    
    # Fetch and parse issues
    print("🔍 Fetching open issues...")
    meetings = fetch_open_issues(repo)
    
    if not meetings:
        print("⚠️  No meetings found in open issues")
        meetings = []
    
    # Generate outputs
    update_meetings_yaml(meetings)
    generate_html(meetings)
    generate_ics(meetings)
    generate_css()
    
    print("=" * 50)
    print("✅ All files generated successfully!")

if __name__ == '__main__':
    main()