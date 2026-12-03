# Team stats updates

- Google Sheet Data tab is the authoritative match/player input. Preserve its single-table schema and boolean Clean sheet field. Never add cards or spreadsheet visualizations.
- Every match, scorer, data or website update MUST also refresh the official league standings. Website pushes automatically run `.github/workflows/pages.yml`. After a Google Sheet-only update, dispatch that same workflow on Development and wait for successful deployment. Never leave the standings snapshot unchanged while reporting the whole update complete.
- Verify official league scores and dates when available. Scorer attribution comes from the user. Do not invent player attendance or goal scorers.
- Keep one website page with only the season selector. The league table follows that selector and highlights Old Man United. Preserve official table order and rankings.
- Run `python3 scripts/update-standings.py` before local preview. If league parsing fails, investigate and report it rather than inventing a table or publishing stale standings as fresh.
- Validate the resulting page shows the updated match, Golden Boot totals and current official standing. Check any disagreement between team aggregates and the official league totals before reporting success.
- Deploy on Development; keep Google Sheet permissions read-only for general link visitors.
