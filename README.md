# The Flavor of Inks: Instagram studio

This repository runs @theflavorofinks on autopilot: one branded carousel every day at 8:00am New York time.

- BRAND.md: colours, fonts, voice and the "never" list
- PLAN.md: weekly rhythm, seasonal calendar, topic bank, caption formula
- TEAM.md: the four specialists (Content Strategist, Copywriter, Graphic Designer, Social Media Manager)
- designer.py: renders a carousel from a spec (`python3 designer.py spec.json out_dir`)
- content/: config, the book catalogue for promo posts (books.json + covers/), the post log, weekly insights
- posts/<date>/: everything for that day's post (brief, copy, slides, caption, alt text)

Slides in posts/ are public, because Instagram (through Buffer) fetches them from their raw GitHub links.
