param([string]$Root = "D:\us-tech-quant")
$ErrorActionPreference = "Stop"
Write-Host "=== RESTORE V18.23C-R6 PRICE CACHE START ==="
$dest = "D:\us-tech-quant\state\v18\price_cache\AA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\AA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AAL.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\AAL.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ABR.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\ABR.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ADBE.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\ADBE.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ADMA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\ADMA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ADSK.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\ADSK.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AEIS.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\AEIS.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AEVA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\AEVA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AFRM.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\AFRM.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AGX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\AGX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ALM.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\ALM.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\APG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\APG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\APO.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\APO.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\APP.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\APP.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ARGT.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\ARGT.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AXON.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\AXON.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BABA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BABA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BAC.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BAC.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BALL.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BALL.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BIDU.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BIDU.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BITF.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BITF.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BKNG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BKNG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BLTE.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BLTE.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BN.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BN.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BSX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\BSX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CART.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CART.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CDNS.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CDNS.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CHPT.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CHPT.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CHRW.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CHRW.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CLF.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CLF.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CLH.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CLH.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CLSK.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CLSK.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CMG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\CMG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LPLA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\LPLA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LSCC.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\LSCC.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LYB.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\LYB.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LYFT.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\LYFT.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\MA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MCK.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\MCK.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MELI.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\MELI.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MOH.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\MOH.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MPLX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\MPLX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MTSI.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\MTSI.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MTZ.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\MTZ.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NAMS.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\NAMS.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NFLX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\NFLX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NI.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\NI.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NRG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\NRG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NTRA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\NTRA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NU.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\NU.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NUVB.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\NUVB.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\OC.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220718\OC.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
Write-Host "=== RESTORE V18.23C-R6 PRICE CACHE END ==="
exit 0
