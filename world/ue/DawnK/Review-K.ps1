param([Parameter(Mandatory)][string]$UERoot, [switch]$PrepareF, [switch]$LaunchOnly)
$ErrorActionPreference='Stop'
$P=$PSScriptRoot
$Game=Join-Path $P 'MoonGarden.uproject'
$Bin=Join-Path $UERoot 'Engine/Binaries/Win64'
$Cmd=Join-Path $Bin 'UnrealEditor-Cmd.exe'
$Editor=Join-Path $Bin 'UnrealEditor.exe'
$Folder=Join-Path $P 'Saved/NativeDelivery'
$Receipt=Join-Path $Folder 'dawn-k.json'
$Script=Join-Path $P 'dawn_k.py'
$Map='/Game/MoonPort/DawnK/Maps/L_FirstLight_DawnK'
foreach($File in @($Game,$Cmd,$Editor,$Script)){if(!(Test-Path -LiteralPath $File)){throw "Unavailable $File"}}
if($PrepareF -and $LaunchOnly){throw 'Choose prepare or replay'}
if($PrepareF){
    & (Join-Path $P 'Build-And-Run.ps1') -SourceMode V5Retained -UERoot $UERoot -River36 -RiverDepth -DawnBanks -DawnLight -NoLaunch
}
if(!$LaunchOnly){
    if(Test-Path $Receipt){throw 'Review already built. Use -LaunchOnly.'}
    & $Cmd $Game "-ExecutePythonScript=$Script" -unattended -nop4 -nosplash -dx11 "-abslog=$Folder/DawnK-Editor.log" | Out-Host
    if($LASTEXITCODE -ne 0){throw 'Dawn K editor failure'}
}
$r=Get-Content -Raw -LiteralPath $Receipt | ConvertFrom-Json
if($r.level -cne $Map -or $r.plan -ine (Get-FileHash (Join-Path $P 'Understory.json')).Hash){throw 'Wrong review map or layout'}
$Token=[Guid]::NewGuid().ToString('N')
Start-Process -FilePath $Editor -WorkingDirectory $P -ArgumentList @(('"'+$Game+'"'),$Map,'-game','-dx11','-windowed','-ResX=1920','-ResY=1080','-NoVSync','-log','-csvGpuStats',('-abslog="'+$Folder+'/DawnK-'+$Token+'.log"'))
