from pathlib import Path
import sys,json,hashlib,shutil
p=Path(sys.argv[1]);src=Path(__file__).parent
o=p/'ArtSource/DawnJ'
(o/'pins.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in o.iterdir() if f.name!='pins.json'},indent=2))
s=(p/'dawn_i.py').read_text().replace('DawnI','DawnJ').replace('dawn-i','dawn-j').replace('optics_i','optics_j')
s=s.replace("=='SM_G421_GuardedMeadow'","==('Inside' if converted else 'SM_G421_GuardedMeadow')")
s=s.replace('        mesh.set_material(0,terrain)','''        mesh.set_material(0,terrain)
        if name=='Inside':
            mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            c=actor('Meadow').static_mesh_component
            need(c.set_static_mesh(mesh),'Core mesh replacement')
            continue''')
s=s.replace('        c=actor(name).static_mesh_component',"""        if name=='Inside':
            c=actor('Meadow').static_mesh_component
            need(c.get_material(0).get_name()=='M_BedJ' and c.get_editor_property('static_mesh').get_num_triangles(0)==41480,'Bed persistence')
            continue
        c=actor(name).static_mesh_component""")
s=s.replace("    actor('DawnWake')","    actor('DawnWake')\n    need(actor('SailVisibleSolid').actor_has_tag(u.Name('DawnBoat')),'FL14 missing wake binding')")
s=s.replace("    import optics_j",'''    def settings():
        world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
        return u.GameplayStatics.get_actor_of_class(world,u.WorldSettings)
    mode=u.load_class(None,'/Script/MoonGarden.PetalMode')
    need(mode and settings(),'PetalMode unavailable')
    settings().set_editor_property('default_game_mode',mode)
    import optics_j''').replace("    actor('DawnWake')","    actor('DawnWake')\n    need(settings().get_editor_property('default_game_mode')==mode,'Mode persistence')")
(p/'dawn_j.py').write_text(s)
(p/'Review-J.ps1').write_text((p/'Review-I.ps1').read_text().replace('DawnI','DawnJ').replace('Dawn I','Dawn J').replace('dawn_i','dawn_j').replace('dawn-i','dawn-j'))
for f in ['optics_j.py','bed.py']:shutil.copy(src/f,p)
for folder,files in [('Source/MoonGarden',['DawnWake.h','DawnWake.cpp','PetalMode.h','PetalMode.cpp','PetalPair.h']),('Source/DawnWaves',['DawnWaves.h','DawnWaves.cpp','DawnWaves.Build.cs']),('Shaders',['Wave.usf'])]:
 (p/folder).mkdir(exist_ok=True)
 for f in files:shutil.copy(src/f,p/folder)
project=p/'MoonGarden.uproject'
d=json.loads(project.read_text())
if not any(m['Name']=='DawnWaves' for m in d['Modules']):
 d['Modules'].append(dict(Name='DawnWaves',Type='Runtime',LoadingPhase='PostConfigInit'))
 project.write_text(json.dumps(d,indent=2))
build=p/'Source/MoonGarden/MoonGarden.Build.cs'
if '"DawnWaves"' not in build.read_text():
 build.write_text(build.read_text().replace('PrivateDependencyModuleNames.Add("SlateCore");','PrivateDependencyModuleNames.AddRange(new[]{"SlateCore","DawnWaves","RHI","RenderCore"});'))
star=p/'Source/MoonGarden/GardenStar.h'
code=star.read_text()
if 'IsOnDisplay()' not in code:
    assert '    AGardenStar();' in code
    star.write_text(code.replace('    AGardenStar();','    AGardenStar();\n    bool IsOnDisplay() const { return OnDisplay; }'))
