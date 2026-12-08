$ErrorActionPreference = 'Stop'
$iconPath = Join-Path $PSScriptRoot 'project_ui\leek.ico'
if (-not (Test-Path -LiteralPath $iconPath)) { throw "Icon missing: $iconPath" }
$extensionKey = 'HKCU:\Software\Classes\.leek'
if (-not (Test-Path -LiteralPath $extensionKey)) {
    New-Item -Path $extensionKey | Out-Null
}
# Scope the override to .leek; an existing ProgID may be shared by other extensions.
$iconKey = "$extensionKey\DefaultIcon"
if (-not (Test-Path -LiteralPath $iconKey)) {
    New-Item -Path $iconKey | Out-Null
}
Set-Item -LiteralPath $iconKey -Value ('"' + $iconPath + '",0')
if (-not ('LeekShellNotify' -as [type])) {
    Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class LeekShellNotify {
    [DllImport("shell32.dll")]
    public static extern void SHChangeNotify(uint eventId, uint flags, IntPtr item1, IntPtr item2);
}
"@
}
[LeekShellNotify]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)
Write-Output "Registered .leek icon: $iconPath"
Get-ItemProperty -LiteralPath $iconKey
