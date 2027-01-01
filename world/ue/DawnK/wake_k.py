"""Upgrade the staged J receiver without changing the J release or other maps."""
def upgrade(source):
    if 'const bool Curved=' in source:
        if 'const int Index=Pawn?Seat++:2;' not in source:
            raise ValueError('Use the original J input, not a previously staged K receiver')
        return source

    def edit(old,new):
        nonlocal source
        if source.count(old)!=1:
            raise ValueError('Unexpected DawnWake source at '+old)
        source=source.replace(old,new)

    include='#include "DawnRillShoreline.h"'
    edit(include,include+'\n#include "GardenKShore.h"\n#include "Engine/World.h"')
    edit('    int Seat=0;', '''    const bool Curved=GetWorld()->GetMapName().EndsWith(TEXT("L_FirstLight_DawnK"));
    int Seat=0;''')
    edit('!Dawn::RillWaterContact(P.X,N,Foot-8,Z)',
         '!(Curved ? DawnK::RillWaterContact(P.X,N,Foot-8,Z) : Dawn::RillWaterContact(P.X,N,Foot-8,Z))')
    # Reserve each player's zone even when grounded or stationary. Otherwise
    # the other player steals its slot, cutting off the decaying wave field.
    edit('        if(Pawn && Seat>=2)continue;\n        int Index=Pawn?Seat++:2;','')
    edit('        const FVector P=Pawn?', '''        if(Pawn && Seat>=2)continue;
        const int Index=Pawn?Seat++:2;
        const FVector P=Pawn?''')
    edit('if(Seat || Input.Boat.Z>0)', 'if(Input.A.Z>0 || Input.B.Z>0 || Input.Boat.Z>0)')
    # Sleeping skips compute but must still track exits. Preserve pending
    # entries on substeps shorter than 1/90 s until the GPU can consume them.
    edit('if(Life<=0){InWater.Reset();return;}',
         'if(Life<=0){InWater=MoveTemp(Wet);return;}')
    return source
