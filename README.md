GitHub Meetings App
A self-contained GitHub repository that automatically generates and serves a static site displaying upcoming and past meetings derived from GitHub issues.

🎯 Features
Issue-Based Meetings: Create meetings by opening GitHub issues with dates in the title/body

Automatic Updates: GitHub Actions automatically parse issues and update the site

Calendar Integration: Subscribe to meetings via ICS calendar feed

Monospace Design: Clean, minimalist interface inspired by The Monospace Web

Responsive Layout: Works on desktop and mobile devices

📋 Setup
1. Enable GitHub Pages
Go to repository Settings → Pages

Under "Build and deployment", select GitHub Actions as source

2. Create Meeting Issues
Create GitHub issues with dates in the title or body:

Title examples:

Team Standup - 2025-11-05

Sprint Planning 2025-11-10 14:00

Body format:

text
### Agenda
- Review progress
- Discuss blockers
- Plan next steps

Date: 2025-11-05
Time: 15:00
3. Automatic Deployment
The workflow triggers on:

Issue opened/edited/reopened

Manual trigger via Actions tab

📁 Repository Structure
text
├── .github/
│   ├── workflows/
│   │   └── update-meetings.yml    # Main workflow
│   └── ISSUE_TEMPLATE/
│       └── meeting.md             # Meeting issue template
├── data/
│   └── meetings.yaml              # Structured meeting data
├── public/
│   ├── index.html                 # Generated site
│   ├── meetings.ics               # Calendar feed
│   └── style.css                  # Monospace styling
├── scripts/
│   └── update_meetings.py         # Parser script
└── README.md
🗓️ Calendar Subscription
Subscribe to meeting updates in your calendar app:

Copy the ICS feed URL: https://YOUR-USERNAME.github.io/YOUR-REPO/meetings.ics

Add to Google Calendar, Outlook, or Apple Calendar as a subscription

🎨 Customization
Custom Domain
Add a CNAME file to the public/ directory:

text
meetings.yourcompany.com
Configure DNS with CNAME record pointing to USERNAME.github.io

Styling
Edit public/style.css to customize the monospace design:

Colors: Modify CSS custom properties in :root

Layout: Adjust grid columns and spacing

Fonts: Change --mono-font variable

📖 Date Format Support
The parser recognizes these formats:

YYYY-MM-DD (e.g., 2025-11-05)

YYYY-MM-DD HH:MM (e.g., 2025-11-05 14:00)

Place dates in:

Issue title

Issue body (anywhere in the text)

🔧 Manual Updates
Trigger the workflow manually:

Go to Actions tab

Select "Update Meetings" workflow

Click Run workflow

🚀 Quick Start
Fork or clone this repository

Enable GitHub Pages: Settings → Pages → Source: GitHub Actions

Create your first meeting issue with a date in YYYY-MM-DD format

Trigger the workflow: Actions tab → Update Meetings → Run workflow

Visit your site: https://YOUR-USERNAME.github.io/YOUR-REPO

📝 Example Meeting Issues
Issue #1: Weekly Team Sync

text
Title: Weekly Team Sync - 2025-11-05 10:00

Body:
### Agenda
- Review completed tasks
- Discuss blockers
- Plan for the week

### Attendees
- @teamlead
- @developer1

### Meeting Link
Zoom: https://zoom.us/j/123456789
Issue #2: Sprint Planning

text
Title: Sprint Planning - Sprint 42

Body:
Date: 2025-11-10
Time: 14:00

### Sprint Goals
- Complete user authentication
- Fix payment bugs
- Update documentation

### Capacity
- 10 story points per developer
- 2-week sprint
🛠️ Dependencies
The Python parser requires:

PyGithub

icalendar

markdown

python-dateutil

PyYAML

These are automatically installed by the GitHub Actions workflow.

📄 License
MIT License - Feel free to use and modify for your needs.

🙏 Credits
Design inspired by The Monospace Web by Oskar Wickström

Built with GitHub Actions, PyGithub, and icalendar

💡 Troubleshooting
Workflow fails on first run?

Enable GitHub Pages first (Settings → Pages)

Verify GitHub Actions is selected as source

No meetings showing?

Check date format is YYYY-MM-DD

Ensure issue is open (not closed)

View data/meetings.yaml to see parsed data

Site not updating?

Wait 1-2 minutes for deployment

Check Actions tab for workflow status

Hard refresh browser (Ctrl+Shift+R)

📞 Support
For issues and feature requests, open an issue on the repository.