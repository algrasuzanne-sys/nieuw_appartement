name: Appartement Checker

on:
  schedule:
    - cron: '*/15 * * * *'
  workflow_dispatch:

jobs:
  check:
    runs-on: ubuntu-latest
    permissions:
      contents: write        # nodig om het statusbestand op te slaan
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Installeer dependencies
        run: pip install requests

      - name: Voer check uit
        run: python check.py
        env:
          TELEGRAM_TOKEN: ${{ secrets.TELEGRAM_TOKEN }}
          TELEGRAM_CHAT_ID: ${{ secrets.TELEGRAM_CHAT_ID }}

      - name: Sla staat op in repository
        run: |
          git config user.name "github-actions"
          git config user.email "github-actions@github.com"
          git add seen_available.json
          git diff --staged --quiet || git commit -m "Update beschikbaarheid"
          git push
