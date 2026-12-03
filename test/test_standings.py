import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('standings', Path(__file__).resolve().parents[1] / 'scripts/update-standings.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class StandingsTest(unittest.TestCase):
    def test_official_order_and_column_mapping(self):
        html = '<table class="divisionStandings"><tbody>'
        for team_id, name, values in [('1067968', 'Old Man United', [1,3,0,2,18,6,12,11]), ('1040415', '50 Touches of Gray', [2,3,2,0,15,10,5,9])]:
            rank, *counts = values
            html += f'<tr><td>{rank}</td><td><a href="/team/{team_id}/name">{name}</a></td>' + ''.join(f'<td>{v}</td>' for v in counts) + '</tr>'
        result = module.parse(html + '</tbody></table>')
        self.assertEqual(result[0]['points'], 11)
        self.assertEqual(result[0]['draws'], 2)
        self.assertEqual(result[0]['losses'], 0)
        self.assertEqual(result[0]['played'], 5)
        self.assertEqual(result[0]['goalsAgainst'], 6)

    def test_rejects_missing_table(self):
        with self.assertRaises(ValueError):
            module.parse('<html>temporarily unavailable</html>')

if __name__ == '__main__':
    unittest.main()
