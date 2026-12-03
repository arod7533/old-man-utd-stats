"""Refresh official standings before every deployment (standard library only)."""
import json
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

SOURCE = 'https://www.tampabayclubsport.com/league/105130/standings'

class StandingsParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = False
        self.cell = None
        self.cells = []
        self.teams = []
        self.team_id = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'table' and 'divisionStandings' in attrs.get('class', '').split():
            self.active = True
        if not self.active:
            return
        if tag == 'tr':
            self.cells, self.team_id = [], None
        if tag == 'td':
            self.cell = []
        if tag == 'a' and self.cell is not None and '/team/' in attrs.get('href', ''):
            self.team_id = attrs['href'].split('/team/')[1].split('/')[0]

    def handle_data(self, data):
        if self.active and self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if not self.active:
            return
        if tag == 'td' and self.cell is not None:
            self.cells.append(' '.join(''.join(self.cell).split()))
            self.cell = None
        if tag == 'tr' and self.team_id:
            if len(self.cells) != 9:
                raise ValueError('Official standings columns changed; review before publishing')
            rank, name, wins, losses, draws, gf, ga, gd, points = self.cells
            values = [int(v) for v in (rank, wins, losses, draws, gf, ga, gd, points)]
            rank, wins, losses, draws, gf, ga, gd, points = values
            self.teams.append(dict(rank=rank, name=name, teamId=self.team_id,
                played=wins+losses+draws, wins=wins, draws=draws, losses=losses,
                goalsFor=gf, goalsAgainst=ga, goalDifference=gd, points=points))
        if tag == 'table':
            self.active = False

def parse(html):
    parser = StandingsParser()
    parser.feed(html)
    if len(parser.teams) < 2 or not any(t['teamId'] == '1067968' for t in parser.teams):
        raise ValueError('Missing league table or Old Man United; refusing an empty snapshot')
    if len({t['teamId'] for t in parser.teams}) != len(parser.teams):
        raise ValueError('Duplicate teams in official standings')
    return parser.teams

if __name__ == '__main__':
    html = urlopen(Request(SOURCE, headers={'User-Agent': 'OldManUnitedStats/1.0'}), timeout=30).read().decode('utf-8')
    teams = parse(html)
    path = Path(__file__).resolve().parents[1] / 'docs/standings.json'
    data = json.loads(path.read_text()) if path.exists() else {'seasons': {}}
    data['seasons']['Fall 2026'] = {'source': SOURCE,
        'checkedAt': datetime.now(timezone.utc).isoformat(), 'teams': teams}
    path.write_text(json.dumps(data, indent=2) + '\n')
    print(f'Refreshed official standings: {len(teams)} teams')
