param([string]$Root = "D:\us-tech-quant")
$ErrorActionPreference = "Stop"
Write-Host "=== RESTORE V18.23C-R6 PRICE CACHE START ==="
$dest = "D:\us-tech-quant\state\v18\price_cache\AA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\AA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AAL.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\AAL.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ABR.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\ABR.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ADBE.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\ADBE.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ADMA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\ADMA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ADSK.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\ADSK.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AEIS.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\AEIS.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AEVA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\AEVA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AFRM.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\AFRM.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AGX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\AGX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ALM.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\ALM.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\APG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\APG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\APO.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\APO.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\APP.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\APP.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\ARGT.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\ARGT.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\AXON.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\AXON.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BABA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BABA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BAC.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BAC.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BALL.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BALL.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BIDU.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BIDU.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BITF.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BITF.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BKNG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BKNG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BLTE.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BLTE.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BN.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BN.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\BSX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\BSX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CART.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CART.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CDNS.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CDNS.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CHPT.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CHPT.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CHRW.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CHRW.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CLF.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CLF.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CLH.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CLH.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CLSK.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CLSK.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\CMG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\CMG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LPLA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\LPLA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LSCC.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\LSCC.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LYB.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\LYB.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\LYFT.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\LYFT.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\MA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MCK.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\MCK.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MELI.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\MELI.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MOH.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\MOH.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MPLX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\MPLX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MTSI.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\MTSI.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\MTZ.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\MTZ.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NAMS.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\NAMS.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NFLX.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\NFLX.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NI.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\NI.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NRG.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\NRG.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NTRA.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\NTRA.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NU.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\NU.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\NUVB.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\NUVB.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
$dest = "D:\us-tech-quant\state\v18\price_cache\OC.csv"
$src = "D:\us-tech-quant\archive\v18\price_cache_backups\V18_23C_R6_20260521_220826\OC.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
Write-Host "=== RESTORE V18.23C-R6 PRICE CACHE END ==="
exit 0
