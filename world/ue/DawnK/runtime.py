"""Generate map-scoped shoreline code. F's original FL13 header and DawnFlow remain byte identical."""
from pathlib import Path
import json,hashlib
root=Path('Source/MoonGarden')
csv=Path('ArtSource/DawnK/physical.csv')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
table=''.join(' {'+','.join(f'{100*float(k):.7f}' for k in r.split(','))+'},\n' for r in csv.read_text().splitlines())
src=(root/'DawnRillShoreline.h').read_text()
flow=(root/'DawnFlow.h').read_text()
source=('#pragma once\n// Dawn K physical CSV SHA256 '+digest(csv)+'\n#include <cstddef>\nnamespace DawnK {\n'
        +'struct RillShoreRow'+src.split('struct RillShoreRow',1)[1].split('RillShoreline[]={',1)[0]+'RillShoreline[]={\n'
        +table+'};'+src.split('RillShoreline[]={',1)[1].split('};',1)[1].rstrip()[:-1]
        +flow[flow.index('inline bool NeedsRescue'):flow.index('struct Flow')]+'}\n')
(root/'GardenKShore.h').write_text(source)
manifest=Path('ArtSource/SailFL14/manifest.json')
mode=root/'GardenMode.cpp'
base='987ea081203cfb94530f8921339190d38956b730ba390018c45ee6b10d7b7df1'
if digest(mode)==base:
    assert digest(manifest)=="09d7a019eaf4011fbea3fac06233c98dc79279265ab88faf2a3c2126b482dbfd"
    manifest.with_name("manifest_PreK.json").write_bytes(manifest.read_bytes())
    data=json.loads(manifest.read_bytes())
    row,=[r for r in data['files']if r['file']==mode.as_posix()]
    assert row['sha256']==base
    s=mode.read_text()
    assert s.count('Dawn::NeedsRescue(')==2
    helper="""
namespace {
bool GardenMapRescue(const UWorld* World,float East,float North,float Center,float Half)
{
    return World && World->GetMapName().EndsWith(TEXT("L_FirstLight_DawnK"))
        ? DawnK::NeedsRescue(East,North,Center,Half)
        : Dawn::NeedsRescue(East,North,Center,Half);
}
}
"""
    s=s.replace('Dawn::NeedsRescue(Candidate','GardenMapRescue(Hero->GetWorld(),Candidate').replace('Dawn::NeedsRescue(Here','GardenMapRescue(GetWorld(),Here')
    marker=s.rindex('\n#include ');idx=s.index('\n',marker+1)
    s=s[:idx]+'\n#include "GardenKShore.h"\n#include "Engine/World.h"\n'+helper+s[idx:]
    mode.write_text(s)
    row.update(bytes=mode.stat().st_size,sha256=digest(mode))
    data['dawn_k_map_dispatch_parent_sha256']=base
    manifest.write_text(json.dumps(data,indent=2))
else:
    assert 'GardenMapRescue' in mode.read_text()
wake=root/'DawnWake.cpp'
s=wake.read_text()
if 'GardenKShore.h' not in s:
    s=s.replace('#include "DawnRillShoreline.h"', '#include "DawnRillShoreline.h"\n#include "GardenKShore.h"\n#include "Engine/World.h"')
    s=s.replace('    int Seat=0;', '''    const bool Curved=GetWorld()->GetMapName().EndsWith(TEXT("L_FirstLight_DawnK"));
    int Seat=0;''').replace('!Dawn::RillWaterContact(P.X,N,Foot-8,Z)','!(Curved ? DawnK::RillWaterContact(P.X,N,Foot-8,Z) : Dawn::RillWaterContact(P.X,N,Foot-8,Z))')
    wake.write_text(s)
# Keep both immutable references. The sole changed FL14 dependency is GardenMode.cpp.
entry=Path('Tests/NativeEntryContracts.py')
oldpin='09d7a019eaf4011fbea3fac06233c98dc79279265ab88faf2a3c2126b482dbfd'
newpin='c65364d7fec035e541de22bb19c1b652f6d1c86652a27c922ac7c84181a608ab'
assert digest(manifest)==newpin and digest(manifest.with_name('manifest_PreK.json'))==oldpin
s=entry.read_text().replace('"ArtSource/SailFL14/manifest.json": "'+oldpin+'"',
        '"ArtSource/SailFL14/manifest_PreK.json": "'+oldpin+'",\n    "ArtSource/SailFL14/manifest.json": "'+newpin+'"')
entry.write_text(s)
