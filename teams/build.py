"""Build the Teams app package:  python3 teams/build.py [https://host/path/]"""
import json, struct, sys, zipfile, zlib
from pathlib import Path
from urllib.parse import urlparse

base = (sys.argv[1] if len(sys.argv) > 1 else 'https://gerr1dan.github.io/IPS-memeboard/').rstrip('/') + '/'
here = Path(__file__).parent

def png(size, pixel):
    rows = b''.join(b'\0' + b''.join(bytes(pixel(x, y)) for x in range(size)) for y in range(size))
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows, 9)) + chunk(b'IEND', b''))

# Icons: a 2x2 grid of pads.
def color(x, y):
    pad = any(a <= x < a + 36 for a in (56, 100)) and any(b <= y < b + 36 for b in (56, 100))
    return (255, 255, 255, 255) if pad else (255, 75, 31, 255)
def outline(x, y):
    pad = any(a <= x < a + 12 for a in (2, 18)) and any(b <= y < b + 12 for b in (2, 18))
    return (255, 255, 255, 255 if pad else 0)

manifest = {
    '$schema': 'https://developer.microsoft.com/json-schemas/teams/v1.19/MicrosoftTeams.schema.json',
    'manifestVersion': '1.19',
    'version': '1.0.0',
    'id': 'APP_ID',
    'developer': {'name': 'Memeboard', 'websiteUrl': base,
                  'privacyUrl': base + 'privacy.html', 'termsOfUseUrl': base + 'privacy.html'},
    'name': {'short': 'Memeboard', 'full': 'Memeboard soundboard'},
    'description': {'short': 'A meme soundboard in Teams.',
                    'full': 'Tap a pad to play a sound. Reorder, resize or hide pads to make your own layout.'},
    'icons': {'color': 'color.png', 'outline': 'outline.png'},
    'accentColor': '#FF4B1F',
    'staticTabs': [{'entityId': 'memeboard', 'name': 'Board', 'contentUrl': base,
                    'websiteUrl': base, 'scopes': ['personal']}],
    'configurableTabs': [{'configurationUrl': base + 'teams-config.html',
                          'canUpdateConfiguration': False, 'scopes': ['team', 'groupChat']}],
    'validDomains': [urlparse(base).netloc],
}
text = json.dumps(manifest, indent=2).replace('APP_ID', (here / 'app-id.txt').read_text().strip())
with zipfile.ZipFile(here / 'memeboard-teams.zip', 'w') as z:
    z.writestr('manifest.json', text)
    z.writestr('color.png', png(192, color))
    z.writestr('outline.png', png(32, outline))
print('built', here / 'memeboard-teams.zip', 'for', base)
