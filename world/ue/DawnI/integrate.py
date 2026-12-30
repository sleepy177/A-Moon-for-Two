"""Prepare the I review map from an independent verified H tree."""
import sys,shutil,hashlib,json
from pathlib import Path
p=Path(sys.argv[1]);src=Path(__file__).parent
s=(p/'dawn_h.py').read_text()
assert hashlib.sha256(s.encode()).hexdigest()==next(l.split()[0] for l in (p/'SHA256SUMS').read_text().splitlines() if l.endswith(' ./dawn_h.py'))
s=s.replace('DawnH','DawnI').replace('dawn-h','dawn-i')
box=s[s.index('    def box('):s.index('    for key,levels')]
s=s.replace(box,'').replace('    # Retain existing',box+'    # Retain existing')
s=s.replace("    west=ROOT/'ArtSource/WestV2'\n    tiles", "    west=ROOT/'ArtSource/DawnI'\n    tiles")
s=s.replace('        d.vertex_color_import_option','        d.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS\n        d.vertex_color_import_option')
s=s.replace('    return catalog[',"""    o=ROOT/'ArtSource/DawnI'
    for file,h in ground.read(o/'pins.json').items():need(digest(o/file)==h,file)
    for key,rows in ground.read(o/'fringe.json').items():
        for m in rows:v4.pose(m,v4.WORLD_BASIS)
        placements[key].extend(rows)
    return catalog[""")
s=s.replace('    # Original boxes','''    import optics_i
    water=optics_i.install(u,ROOT,DEST,actors,load)
    # Original boxes''')
s=s.replace('    check_game(converted=True)','''    check_game(converted=True)
    import dawn_lighting,asset_rill_fl13_native
    actor('DawnWake')
    for tag,c,k in dawn_lighting.flow_actors(u,actors.get_all_level_actors()):
        if k==asset_rill_fl13_native.WATER:need(c.get_material(0)==water,tag)''')
(p/'dawn_i.py').write_text(s)
(p/'Review-I.ps1').write_text((p/'Review-Dawn.ps1').read_text().replace('DawnH','DawnI').replace('Dawn H','Dawn I').replace('dawn_h','dawn_i').replace('dawn-h','dawn-i'))
for f in ['DawnWake.h','DawnWake.cpp']:shutil.copy(src/f,p/'Source/MoonGarden'/f)
shutil.copy(src/'optics_i.py',p)
o=p/'ArtSource/DawnI'
(o/'pins.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in o.iterdir() if f.name!='pins.json'},indent=2))
