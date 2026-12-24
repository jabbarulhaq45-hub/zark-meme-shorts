"""Put a rendered Short into CapCut desktop (Windows) as a NEW project, with every shot, whoosh, hit and the music separate.
  python capcut_project.py edit.json "Project Name"        Run make_short.py first. CapCut must be closed.
Existing projects are never changed. The project list file is backed up first."""
import copy, json, os, shutil, subprocess, sys, time, uuid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def find_capcut():
    """CapCut's project folder, or None when CapCut is not installed / was never opened."""
    b = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'CapCut', 'User Data', 'Projects', 'com.lveditor.draft')
    return b if os.environ.get('LOCALAPPDATA') and os.path.exists(os.path.join(b, 'root_meta_info.json')) else None

def main():
    cp, name = os.path.abspath(sys.argv[1]), sys.argv[2]; root = find_capcut()
    if not root: raise SystemExit('CapCut not found. Install it and open it once, or use the finished mp4.')
    if not name.strip() or any(c in name for c in '\\/:*?"<>|'): raise SystemExit('Use a simple project name.')
    if 'CapCut.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq CapCut.exe'], capture_output=True, text=True).stdout:
        raise SystemExit('Close CapCut first (Menu > Quit), then run this again.')
    dst = os.path.join(root, name)
    if os.path.exists(dst): raise SystemExit('A project with this name already exists. Choose another name.')
    c = json.load(open(cp, encoding='utf-8')); out = os.path.join(os.path.dirname(cp), c['out'])
    J = json.load(open(os.path.join(os.path.splitext(out)[0] + '_parts', 'project.json'), encoding='utf-8'))
    d = json.load(open(os.path.join(ROOT, 'template', 'capcut_template.json'), encoding='utf-8'))
    M = d['materials']; us = lambda s: round(s * 1_000_000); nid = lambda: str(uuid.uuid4()).upper()
    old = {m['id']: (k, m) for k, v in M.items() if isinstance(v, list) for m in v}
    vt, at = d['tracks']; vs, as_ = vt['segments'][0], at['segments'][0]
    for v in M.values():
        if isinstance(v, list): v.clear()
    def material(mid, **kw):
        k, m = old[mid]; m = copy.deepcopy(m); m.update(id=nid(), **kw); M[k].append(m); return m['id']
    def segment(s, mid, src, start, dur, vol):
        s = copy.deepcopy(s); s.update(id=nid(), material_id=mid, speed=1.0, volume=vol, last_nonzero_volume=vol,
            source_timerange={'start': us(src), 'duration': us(start + dur) - us(start)}, target_timerange={'start': us(start), 'duration': us(start + dur) - us(start)})
        s['extra_material_refs'] = [material(r, **({'speed': 1.0} if old[r][0] == 'speeds' else {})) for r in s['extra_material_refs']]; return s
    g = J['gain']; f = J['video'].replace('\\', '/')
    dur = lambda p: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
    vid = material(vs['material_id'], path=f, material_name=os.path.basename(f), width=1080, height=1440, duration=us(dur(f)), has_audio=True)
    vt['id'] = nid(); vt['segments'] = [segment(vs, vid, a, a, n, g) for a, n in J['pieces']]; d['tracks'] = [vt]
    for kind, L in J['tracks'].items():
        if not L: continue
        p = L[0]['path'].replace('\\', '/'); mid = material(as_['material_id'], path=p, name=os.path.basename(p), duration=us(dur(p)))
        t = copy.deepcopy(at); t['id'] = nid(); t['segments'] = [segment(as_, mid, x['start'], x['at'], x['dur'], x['vol'] * g) for x in L]
        for s in t['segments']: s['track_render_index'] = len(d['tracks'])
        d['tracks'].append(t)
    d['id'] = nid(); d['duration'] = us(J['end']); did = nid(); now = int(time.time() * 1e6); R = root.replace('\\', '/'); D = R + '/' + name
    lst = os.path.join(root, 'root_meta_info.json'); r = json.load(open(lst, encoding='utf-8'))
    shutil.copy2(lst, lst + '.bak_before_' + name.replace(' ', '_'))
    os.makedirs(dst)
    json.dump(d, open(os.path.join(dst, 'draft_content.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    common = dict(draft_id=did, draft_name=name, draft_fold_path=D, draft_root_path=R, draft_is_invisible=False, draft_type='', draft_new_version='',
                  tm_draft_create=now, tm_draft_modified=now, tm_draft_removed=0, tm_duration=d['duration'])
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-ss', '0.3', '-i', f, '-frames:v', '1', os.path.join(dst, 'draft_cover.jpg')])
    json.dump(dict(common, draft_cover='draft_cover.jpg', draft_materials=[{'type': i, 'value': []} for i in (0, 1, 2, 3, 6, 7, 8)], draft_materials_copied_info=[], draft_segment_extra_info=[]),
              open(os.path.join(dst, 'draft_meta_info.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    r['all_draft_store'].insert(0, dict(common, draft_cover=D + '\\draft_cover.jpg', draft_json_file=D + '\\draft_content.json', draft_timeline_materials_size=os.path.getsize(f), streaming_edit_draft_ready=True))
    r['draft_ids'] = r.get('draft_ids', 0) + 1
    json.dump(r, open(lst, 'w', encoding='utf-8'), ensure_ascii=False)
    print('CAPCUT PROJECT READY: %s | %d shots | %.2f s. Open CapCut and click it.' % (name, len(J['pieces']), J['end']))

if __name__ == '__main__': main()
