#!/usr/bin/env bash
set -u
ROOT="$HOME/workspace/motion_bank"
LOG="$ROOT/resume_downloads.log"
exec >>"$LOG" 2>&1
echo "=== RESUME $(date -Is) ==="
free -h
grep -E 'MemAvailable|Balloon' /proc/meminfo

# 1) Arcalune: resume partial + missing, one file at a time
cd "$ROOT/asset_2d_tier1/arcalune" || exit 1
while read -r url; do
  f=$(basename "$url")
  if [ -f "$f" ] && unzip -t -qq "$f" >/dev/null 2>&1; then
    echo "ARCALUNE OK existing $f"
    continue
  fi
  echo "ARCALUNE RESUME $f $(date -Is)"
  curl -sL --fail --retry 3 -C - -o "$f" "$url"
  rc=$?
  if [ $rc -ne 0 ]; then echo "ARCALUNE FAIL curl rc=$rc $f"; continue; fi
  if unzip -t -qq "$f" >/dev/null 2>&1; then echo "ARCALUNE OK $f"; else echo "ARCALUNE BADZIP $f"; fi
done < urls.txt
echo "ARCALUNE DONE $(ls -1 *.zip 2>/dev/null | wc -l) zip files"
free -h

# 2) Inkinesis: sequential, verify SHA-256 streaming, skip complete
python3 - <<'PY'
import json, pathlib, subprocess, hashlib
root=pathlib.Path.home()/'workspace/motion_bank/asset_2d_restricted'
cat=json.loads((root/'inkinesis/example-avatars/catalog.json').read_text())
base=cat['release']['baseUrl'].rstrip('/')
ok=bad=0
for e in cat['entries']:
    for a in e['artifacts']:
        dest=root/'inkinesis-rigs'/e['id']/a['file']
        dest.parent.mkdir(parents=True,exist_ok=True)
        part=dest.with_suffix(dest.suffix+'.part')
        # complete file already?
        if dest.exists() and dest.stat().st_size==a['bytes']:
            h=hashlib.sha256()
            with dest.open('rb') as fh:
                for chunk in iter(lambda: fh.read(1024*1024), b''): h.update(chunk)
            if h.hexdigest()==a['sha256']:
                print('INKINESIS OK existing',e['id'],a['file'],flush=True); ok+=1; continue
        print('INKINESIS RESUME',e['id'],a['file'],flush=True)
        # curl resume into .part (if dest exists but bad, start from dest size via part copy is skipped; fresh part)
        rc=subprocess.run(['curl','-sL','--fail','--retry','3','-C','-','-o',str(part),f"{base}/{a['asset']}"]).returncode
        if rc!=0:
            print('INKINESIS FAIL curl',rc,e['id'],a['file'],flush=True); bad+=1; continue
        h=hashlib.sha256()
        with part.open('rb') as fh:
            for chunk in iter(lambda: fh.read(1024*1024), b''): h.update(chunk)
        if part.stat().st_size==a['bytes'] and h.hexdigest()==a['sha256']:
            part.replace(dest); print('INKINESIS OK',e['id'],a['file'],flush=True); ok+=1
        else:
            print('INKINESIS BAD',e['id'],a['file'],part.stat().st_size,h.hexdigest(),flush=True); bad+=1
print(f'INKINESIS DONE ok={ok} bad={bad}',flush=True)
PY
free -h

# 3) Pink Sakura sparse clone (only example assets)
cd "$ROOT/asset_2d_tier1" || exit 1
if [ ! -d pink_sakura/live2d-agent-kit/examples/pink-sakura ]; then
  echo "PINK SAKURA CLONE $(date -Is)"
  mkdir -p pink_sakura
  git clone --depth 1 --filter=blob:none --sparse https://github.com/Ariakage/live2d-agent-kit.git pink_sakura/live2d-agent-kit && \
  git -C pink_sakura/live2d-agent-kit sparse-checkout set examples/pink-sakura
  echo "PINK SAKURA rc=$?"
else
  echo "PINK SAKURA OK existing"
fi
du -sh "$ROOT/asset_2d_tier1" "$ROOT/asset_2d_restricted"
free -h
echo "=== RESUME FINISHED $(date -Is) ==="
