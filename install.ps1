# Instala a skill para Claude Code, Codex e OpenCode. Uso: .\install.ps1 [claude|codex|opencode|all]
param([string]$Alvo = "all")
$src = Join-Path $PSScriptRoot "skills\desfocar-dados-em-video"
function Inst($dir) {
  New-Item -ItemType Directory -Force $dir | Out-Null
  $dest = Join-Path $dir "desfocar-dados-em-video"
  if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
  Copy-Item -Recurse $src $dest
  Write-Host "Instalado em $dir"
}
$codex = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$cfg = if ($env:XDG_CONFIG_HOME) { $env:XDG_CONFIG_HOME } else { Join-Path $HOME ".config" }
if ($Alvo -in "claude","all")   { Inst (Join-Path $HOME ".claude\skills") }
if ($Alvo -in "codex","all")    { Inst (Join-Path $codex "skills") }
if ($Alvo -in "opencode","all") { Inst (Join-Path $cfg "opencode\skills") }
