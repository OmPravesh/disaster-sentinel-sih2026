# itch.py <game slug> <out dir> <name substring>  -- free "Standard" download from quaternius.itch.io
import sys, re, json, urllib.request, urllib.parse, http.cookiejar, os
game, out, want = sys.argv[1:4]
base = f"https://quaternius.itch.io/{game}"
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [('User-Agent', 'Mozilla/5.0')]
def get(u, data=None):
    if data is not None: data = urllib.parse.urlencode(data).encode()
    return op.open(u, data).read().decode('utf-8', 'replace')
page = get(base)
csrf = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
dl = json.loads(get(base + '/download_url', {'csrf_token': csrf}))['url']
dpage = get(dl)
csrf = re.search(r'name="csrf_token" value="([^"]+)"', dpage).group(1)
ups = re.findall(r'data-upload_id="(\d+)".*?title="([^"]+)"', dpage, re.S)
print(ups)
for uid, name in ups:
    if want in name:
        info = json.loads(get(f"{base}/file/{uid}?source=game_download&after_download_lightbox=true", {"csrf_token": csrf}))
        os.makedirs(out, exist_ok=True)
        dst = os.path.join(out, name)
        print('->', dst)
        with op.open(info['url']) as r, open(dst, 'wb') as f:
            while (b := r.read(1 << 20)): f.write(b)
