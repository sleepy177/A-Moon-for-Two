"""Build K from a cold private J source tree, never from a saved UE map."""
import json,hashlib,shutil
from pathlib import Path
src=Path(__file__).resolve().parent
out=Path('ArtSource/DawnK')
(out/'pins.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.name!='pins.json'},indent=2))
if (src/'garden_k.py').resolve()!=Path('garden_k.py').resolve():shutil.copy(src/'garden_k.py','garden_k.py')
s=Path('dawn_j.py').read_text().replace('DawnJ','DawnK').replace('dawn-j','dawn-k').replace('optics_j','optics_k').replace('M_BedJ','M_BedK')
s=s.replace('import asset_layer_v4 as v4','import asset_layer_v4 as v4\nimport garden_k as garden')
s=s.replace('    return catalog',"""    for key,rows in ground.read(o/'growth.json').items():
        for m in rows:v4.pose(m,v4.WORLD_BASIS)
        placements[key].extend(rows)
    for patch in ground.read(o/'gate.json'):
        v4.pose(patch['matrix'],v4.WORLD_BASIS)
        placements[patch['key']].append(patch['matrix'])
    for filename,pin in ground.read(ROOT/'ArtSource/DawnK/water.json')['textures'].items():
        need(digest(ROOT/'ArtSource/DawnK'/filename)==pin,filename)
    return catalog""")
s=s.replace("        need(edit.connect_material_property(colour,", "        if not vine:colour=garden.foliage(u,mat,node,colour)\n        need(edit.connect_material_property(colour,")
s=s.replace('        edit.recompile_material(mat)',"        need(not edit.recompile_material(mat),'Foliage compile')")
s=s.replace('    expected={}',"""    palette=garden.read_palette(ROOT)
    turf_codes={}
    wet_map=garden.wet_map(u,ROOT,load)
    stone=garden.stone(u,tools,DEST,wet_map)
    garden.sky(u,actors.get_all_level_actors())
    expected={}""")
s=s.replace('            expected[label]',"""            if key in ground.LIST:
                turf_codes[label]=garden.wind(c,cell,catalog[key][0]['bounds_m'][1][2],palette)
            if 'modelShape' in key:
                c.set_material(0,stone)
                c.set_cast_shadow(True)
            expected[label]""")
s=s.replace('    import dawn_lighting,asset_rill_fl13_native','    import asset_rill_fl13_native').replace('dawn_lighting.flow_actors','garden.flow_actors')
s=s.replace('        for i,(p,axes,s) in enumerate(poses):',"""        if key in ground.LIST:
            payload=list(c.get_editor_property('per_instance_sm_custom_data'))
            need(len(payload)==6*len(poses) and all(v4.close(payload[i*6:i*6+3],(p[0],-p[1],p[2]),.02) for i,(p,_,_) in enumerate(poses)),label+' wind')
            need(payload[5::6]==turf_codes[label],label+' terrain colours')
        if 'modelShape' in key:need(c.get_material(0)==stone,label+' weathering')
        for i,(p,axes,s) in enumerate(poses):""")
s=s.replace("    for name,tile in tiles.items():", """    cloud=garden.clouds(u,tools,DEST)
    import asset_layer_v5 as v5
    for ridge in v5.RIDGES:
        old,=actor('FLV5_'+ridge).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        need(old.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,'Scenic terrain only')
        old.set_visibility(False,False)
    for name,tile in tiles.items():""",1)
s=s.replace('mesh.set_material(0,terrain)',"mesh.set_material(0,cloud if name=='CloudBank' else terrain)")
s=s.replace('c.get_material(0)==terrain',"c.get_material(0)==(cloud if name=='CloudBank' else terrain)")
s=s.replace("                c.set_cast_shadow(True)","                c.set_cull_distances(1800,2750)")
s=s.replace("    actor('DawnWake')","""    actor('DawnWake')
    for ridge in v5.RIDGES:
        old,=actor('FLV5_'+ridge).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        need(not old.is_visible(),'Double skyline')""")
s=s.replace('    import optics_k','    garden.stream(u,ROOT,actors,load)\n    garden.ground_pines(u,actor)\n    import optics_k').replace('    check_game(converted=True)','    check_game(converted=True)\n    garden.stream(u,ROOT,actors,load,True)\n    garden.ground_pines(u,actor,True)')
call='water=optics_k.install(u,ROOT,DEST,actors,load)'
assert s.count(call)==1 and s.count('wet_map=garden.wet_map')==1
s=s.replace(call,call[:-1]+',wet_map)')
assert s.count("    old_basis=v4.calibrate({k:signatures[k][0] for k in reused},reused)")==1
s=s.replace("    old_basis=v4.calibrate({k:signatures[k][0] for k in reused},reused)","""    # Axis signs cannot be determined from centred plants alone. Include
    # the retained asymmetric V4 skyline as in the original V4 import.
    far,=actor('FLV4_'+v4.FAR).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
    reused[v4.FAR]=box(far.get_editor_property('static_mesh'))
    signatures[v4.FAR],=v4.glb_signatures(ROOT/'ArtSource/V4'/(v4.FAR+'.glb')).values()
    old_basis=v4.calibrate({k:signatures[k][0] for k in reused},reused)""")
Path('dawn_k.py').write_text(s)
s=Path('Review-J.ps1').read_text().replace('DawnJ','DawnK').replace('Dawn J','Dawn K').replace('dawn_j','dawn_k').replace('dawn-j','dawn-k')
Path('Review-K.ps1').write_text(s)
for name in ['optics_k.py','bed_k.py']:
    shutil.copyfile(src/name,name)
