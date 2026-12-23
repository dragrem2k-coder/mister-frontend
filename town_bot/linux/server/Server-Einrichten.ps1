# Dragend-Server von Windows 11 aus einrichten.
#
# Kopiert das Paket und - beim Umzug - die Daten vom alten PC auf den
# Linux-Rechner und startet dort die Einrichtung. Benutzt nur, was in
# Windows 11 eingebaut ist: ssh, scp und tar.
#
#   powershell -ExecutionPolicy Bypass -File .\Server-Einrichten.ps1
#
# Am alten PC wird nichts geaendert oder geloescht.
param(
    [string]$Server = "",
    [string]$Benutzer = "",
    [string]$BotOrdner = "",
    [string]$NetplayOrdner = "",
    [switch]$Neu
)
$ErrorActionPreference = "Stop"
$Paket = Join-Path $PSScriptRoot "Dragend_Server_Linux.tar.gz"

function Ende([string]$Text) {
    Write-Host ""
    Write-Host "ABBRUCH: $Text" -ForegroundColor Red
    exit 1
}

function Ordner-Fragen([string]$Frage, [string]$Datei) {
    # Ein Ordner, in dem $Datei liegt - oder "" (Enter = gibt es nicht)
    while ($true) {
        $a = (Read-Host $Frage).Trim().Trim('"')
        if ($a -eq "") { return "" }
        if (Test-Path -LiteralPath (Join-Path $a $Datei) -PathType Leaf) { return $a }
        Write-Host "  Dort liegt keine Datei $Datei. Noch einmal, oder nur Enter." -ForegroundColor Yellow
    }
}

foreach ($p in "ssh", "scp", "tar") {
    if (-not (Get-Command $p -ErrorAction SilentlyContinue)) {
        Ende "$p fehlt. In Windows: Einstellungen > System > Optionale Features > OpenSSH-Client hinzufuegen."
    }
}
if (-not (Test-Path -LiteralPath $Paket)) {
    Ende "Dragend_Server_Linux.tar.gz muss im selben Ordner liegen wie dieses Skript."
}

Write-Host "Dragend-Server einrichten" -ForegroundColor Cyan
if ($Server -eq "") { $Server = (Read-Host "IP-Adresse des Linux-Rechners (z. B. 192.168.178.60)").Trim() }
if ($Benutzer -eq "") { $Benutzer = (Read-Host "Dein Benutzername dort").Trim() }
if ($Server -notmatch '^[A-Za-z0-9][A-Za-z0-9.\-]*$') { Ende "das ist keine gueltige Adresse: $Server" }
if ($Benutzer -notmatch '^[a-z_][a-z0-9_\-]*$') { Ende "das ist kein gueltiger Linux-Benutzername: $Benutzer" }

if (-not $Neu) {
    Write-Host ""
    Write-Host "Umzug vom alten PC. Gibt es etwas nicht, einfach Enter druecken."
    if ($BotOrdner -eq "") { $BotOrdner = Ordner-Fragen "Ordner des Town-Bots (mit town_bot.json)" "town_bot.json" }
    if ($NetplayOrdner -eq "") { $NetplayOrdner = Ordner-Fragen "Ordner des Netplay-Servers (mit netplay-server.ini)" "netplay-server.ini" }
}

# Laufen die alten Programme noch, waeren die Daten nicht vollstaendig.
while (Get-Process -Name "Dragend-Town-Bot", "netplay-server" -ErrorAction SilentlyContinue) {
    Write-Host ""
    Write-Host "Bot oder Netplay-Server laufen auf diesem PC noch. Bitte beide Fenster schliessen." -ForegroundColor Yellow
    Read-Host "Danach Enter druecken" | Out-Null
}

$Arbeit = Join-Path ([IO.Path]::GetTempPath()) ("dragend_umzug_" + [Guid]::NewGuid().ToString("N"))
$Umzug = Join-Path $Arbeit "umzug"
New-Item -ItemType Directory -Path $Umzug | Out-Null
$Fertig = $false
try {
    $Dateien = @()
    if ($BotOrdner -ne "") {
        foreach ($n in "town_bot.json", "town.db") { $Dateien += Join-Path $BotOrdner $n }
    }
    if ($NetplayOrdner -ne "") {
        foreach ($n in "netplay-server.ini", "data", "bsx") { $Dateien += Join-Path $NetplayOrdner $n }
    }
    foreach ($d in $Dateien) {
        if (Test-Path -LiteralPath $d) {
            Copy-Item -LiteralPath $d -Destination $Umzug -Recurse
            Write-Host ("  nehme mit: " + (Split-Path $d -Leaf))
        }
    }
    Copy-Item -LiteralPath $Paket -Destination $Arbeit
    Push-Location $Arbeit
    try {
        & tar -cf umzug.tar -C umzug .
        if ($LASTEXITCODE -ne 0) { Ende "die Daten liessen sich nicht packen." }
        Write-Host ""
        Write-Host "Kopiere auf den Linux-Rechner. Beim ersten Mal die Frage mit yes beantworten,"
        Write-Host "dann dein Linux-Passwort eingeben (es bleibt beim Tippen unsichtbar)."
        & scp Dragend_Server_Linux.tar.gz umzug.tar "${Benutzer}@${Server}:"
        if ($LASTEXITCODE -ne 0) { Ende "Kopieren fehlgeschlagen - stimmen Adresse, Benutzername und Passwort?" }
    } finally { Pop-Location }

    Write-Host ""
    Write-Host "Starte die Einrichtung (noch einmal dein Linux-Passwort)."
    # umzug/ immer frisch: Reste eines abgebrochenen Versuchs duerfen sich
    # nicht mit den Dateien von jetzt mischen
    $Befehl = "chmod 600 umzug.tar && tar xzf Dragend_Server_Linux.tar.gz && " +
        "rm -rf dragend_server_linux/umzug && mkdir -m 700 dragend_server_linux/umzug && " +
        "tar xf umzug.tar --no-same-permissions -C dragend_server_linux/umzug && rm -f umzug.tar && " +
        "cd dragend_server_linux && ./einrichten.sh"
    & ssh -t "${Benutzer}@${Server}" $Befehl
    if ($LASTEXITCODE -ne 0) { Ende "die Einrichtung ist nicht fertig geworden (siehe oben). Du kannst dieses Skript einfach noch einmal starten." }
    $Fertig = $true
} finally {
    # die Kopien von Token und Schluessel nicht liegen lassen
    Remove-Item -LiteralPath $Arbeit -Recurse -Force -ErrorAction SilentlyContinue
}
if ($Fertig) {
    Write-Host ""
    Write-Host "Fertig. Weiter in der Anleitung: Fritzbox und Tailscale." -ForegroundColor Green
    Write-Host "Bot und Netplay-Server auf diesem PC jetzt nicht mehr starten." -ForegroundColor Yellow
}
