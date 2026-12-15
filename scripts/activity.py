"""Public GitHub data. No third-party stats host or personal access token required."""
import json
import re
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells, self.counts = {}, {}
        self.target = None
        self.words = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and 'data-date' in a:
            self.cells[a['id']] = {'date': a['data-date'], 'level': int(a['data-level'])}
        if tag == 'tool-tip' and a.get('for', '').startswith('contribution-day-'):
            self.target, self.words = a['for'], []

    def handle_data(self, text):
        if self.target:
            self.words.append(text)

    def handle_endtag(self, tag):
        if tag == 'tool-tip' and self.target:
            text = ''.join(self.words).strip()
            match = re.match(r'([\d,]+) contributions?', text)
            if match:
                self.counts[self.target] = int(match[1].replace(',', ''))
            elif text.startswith('No contributions'):
                self.counts[self.target] = 0
            self.target = None


def streaks(days, today):
    """Consecutive contribution dates; a quiet current day may continue yesterday's run."""
    by_date = {date.fromisoformat(d['date']): d['count'] for d in days}
    run = longest = 0
    previous = None
    for day in sorted(by_date):
        if day > today:
            continue
        if by_date[day] > 0:
            run = run + 1 if previous and day == previous + timedelta(days=1) else 1
            longest = max(longest, run)
        else:
            run = 0
        previous = day
    end = today if by_date.get(today, 0) else today - timedelta(days=1)
    current = 0
    while by_date.get(end, 0) > 0:
        current += 1
        end -= timedelta(days=1)
    return current, longest


def get(url):
    # Uses the machine's standard networking configuration.
    req = urllib.request.Request(url, headers={'User-Agent': 'MaidaKosser-profile', 'Accept': 'application/vnd.github+json'} if 'api.github.com' in url else {'User-Agent': 'MaidaKosser-profile'})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


def fetch():
    profile = json.loads((ROOT / 'profile.json').read_text(encoding='utf-8'))
    login = profile['github_user']
    user = json.loads(get(f'https://api.github.com/users/{login}'))
    repos = []
    for page in range(1, 20):
        batch = json.loads(get(f'https://api.github.com/users/{login}/repos?per_page=100&page={page}'))
        repos.extend(batch)
        if len(batch) < 100:
            break
    cal = Calendar()
    cal.feed(get(f'https://github.com/users/{login}/contributions').decode('utf-8'))
    if len(cal.cells) < 350 or set(cal.cells) - set(cal.counts):
        raise RuntimeError('GitHub calendar markup changed or counts are missing; preserving the last successful snapshot.')
    today = datetime.now(timezone.utc).date()
    days = sorted([dict(v, count=cal.counts[k]) for k, v in cal.cells.items() if date.fromisoformat(v['date']) <= today], key=lambda d: d['date'])
    current, longest = streaks(days, today)
    owned = [r for r in repos if not r['fork']]
    languages = {}
    for repo in owned:
        if repo['language']:
            languages[repo['language']] = languages.get(repo['language'], 0) + 1
    result = {'updated_at': datetime.now(timezone.utc).isoformat(), 'days': days,
              'contributions': sum(d['count'] for d in days), 'active_days': sum(d['count'] > 0 for d in days),
              'current_streak': current, 'longest_streak': longest, 'public_repositories': user['public_repos'],
              'stars': sum(r['stargazers_count'] for r in owned), 'followers': user['followers'],
              'languages': languages, 'language_basis': 'primary language per non-fork public repository'}
    # GitHub's public commit index gives a bounded, reproducible contribution ranking.
    try:
        search = json.loads(get(f'https://api.github.com/search/commits?q=author%3A{login}&sort=committer-date&order=desc&per_page=100'))
        counts = {}
        for item in search.get('items', []):
            repo = item['repository']['full_name']
            counts[repo] = counts.get(repo, 0) + 1
        if counts:
            name, count = max(counts.items(), key=lambda pair: (pair[1], pair[0]))
            n = len(search['items'])
            result['top_contributed_repo'] = {
                'name': name, 'url': 'https://github.com/' + name, 'count': count,
                'basis': f'Most authored commits in the latest {n} public commit-search results; not an all-time activity ranking.',
                'sample_size': n, 'total_search_matches': search['total_count'],
                'updated_at': result['updated_at'], 'metric': 'authored commits'}
    except Exception as exc:
        print(f'Commit ranking unavailable: {type(exc).__name__}; no ranking will be invented.')
    dest = ROOT / 'data' / 'activity.json'
    dest.parent.mkdir(exist_ok=True)
    temp = dest.with_suffix('.tmp')
    temp.write_text(json.dumps(result, indent=2), encoding='utf-8')
    temp.replace(dest)
    print(f"Fetched {result['contributions']} contributions across {len(days)} calendar dates.")


if __name__ == '__main__':
    fetch()
