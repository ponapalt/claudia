<#
.SYNOPSIS
    Draws thumbnail.png (432 x 243) of each shell in the "soiree" style of
    docs/design-system.md. SSP shows it in the shell menu.
.DESCRIPTION
    Claudia (surface0) and Anthony (surface10) come from the shell folder itself, so
    the thumbnail always shows the shipped images. Claudia is 200px tall in every
    thumbnail; that is about the real size of the Small shell, whose images are drawn
    without scaling. The shell name comes from descript.txt, the Japanese caption
    from shell-text.txt (UTF-8), so that this script stays ASCII.
    The ground, frame and text are drawn at twice the size and scaled down; the
    characters are drawn on the result.
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File work/thumbnail/make-shell-thumbnails.ps1
#>
[CmdletBinding()]
param(
    [string[]]$Shell = @('master', 'master_old', 'small'),
    # write <shell>.png here instead of shell/<shell>/thumbnail.png
    [string]$OutDir = ''
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = (Resolve-Path (Join-Path $here '..\..')).Path
Add-Type -AssemblyName System.Drawing

# --- palette (docs/design-system.md) --------------------------------------
function C($r, $g, $b, $a = 255) { [System.Drawing.Color]::FromArgb($a, $r, $g, $b) }
$Night        = C 31 18 24
$NightInk     = C 243 230 208
$NightInkSoft = C 184 164 140
$NightGold    = C 201 161 94
$Clay         = C 180 83 47
$Wine         = C 109 31 44
$Vellum       = C 250 245 234

$W = 432; $H = 243
$Ground = 224          # y of the feet
$ClaudiaHeight = 200

function Read-Table($path, [char]$sep) {
    $t = @{}
    foreach ($line in [System.IO.File]::ReadAllLines($path, [System.Text.Encoding]::UTF8)) {
        $i = $line.IndexOf($sep)
        if ($i -gt 0) { $t[$line.Substring(0, $i)] = $line.Substring($i + 1) }
    }
    return $t
}

# bounds of the pixels that are not almost transparent
function Get-Bounds($b) {
    $x0 = $b.Width; $y0 = $b.Height; $x1 = -1; $y1 = -1
    for ($y = 0; $y -lt $b.Height; $y++) {
        for ($x = 0; $x -lt $b.Width; $x++) {
            if ($b.GetPixel($x, $y).A -gt 15) {
                if ($x -lt $x0) { $x0 = $x }; if ($x -gt $x1) { $x1 = $x }
                if ($y -lt $y0) { $y0 = $y }; if ($y -gt $y1) { $y1 = $y }
            }
        }
    }
    return New-Object System.Drawing.Rectangle $x0, $y0, ($x1 - $x0 + 1), ($y1 - $y0 + 1)
}

# a shell with dress-up parts keeps only the bare body in the surface; put the default parts on
function Get-Dressed($dir, $files) {
    # work/surfaces_svg/pack.py joins the parts of shell/master into one sheet per kind; pack.json holds, for each part, [left, width, height, x, y]
    $cells = @{}
    if ((Split-Path $dir -Leaf) -eq 'master') {
        $index = Get-Content -LiteralPath (Join-Path $root 'work\surfaces_svg\pack.json') -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($sheet in $index.PSObject.Properties) {
            foreach ($cell in $sheet.Value.PSObject.Properties) { $cells[$cell.Name + '.png'] = @($sheet.Name) + @($cell.Value) }
        }
    }
    $c = New-Object System.Drawing.Bitmap (Join-Path $dir $files[0])
    foreach ($part in $files[1..($files.Count - 1)]) {
        $file = Join-Path $dir $part
        $layer = $null
        if ($cells.ContainsKey($part)) {
            $name_, $left, $cw, $ch, $x, $y = $cells[$part]
            $sheetImage = New-Object System.Drawing.Bitmap (Join-Path $dir ($name_ + '.png'))
            $layer = New-Object System.Drawing.Bitmap $c.Width, $c.Height, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
            $lg = [System.Drawing.Graphics]::FromImage($layer)
            $lg.CompositingMode = 'SourceCopy'
            $lg.DrawImage($sheetImage, (New-Object System.Drawing.Rectangle $x, $y, $cw, $ch), $left, 0, $cw, $ch, 'Pixel')
            $lg.Dispose(); $sheetImage.Dispose()
        } elseif (Test-Path -LiteralPath $file) {
            $layer = New-Object System.Drawing.Bitmap $file
        } elseif ($cells.Count) {
            throw "part not found: $part"
        }
        if ($layer) {
            $full = New-Object System.Drawing.Bitmap $c.Width, $c.Height, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
            $fg = [System.Drawing.Graphics]::FromImage($full)
            foreach ($src in @($c, $layer)) { $fg.DrawImage($src, (New-Object System.Drawing.Rectangle 0, 0, $src.Width, $src.Height)) }
            $fg.Dispose(); $layer.Dispose(); $c.Dispose()
            $c = $full
        }
    }
    return $c
}

function Draw-Figure($g, $img, $r, [int]$cx, [double]$scale) {
    $dw = [int][Math]::Round($r.Width * $scale)
    $dh = [int][Math]::Round($r.Height * $scale)
    $dst = New-Object System.Drawing.Rectangle ($cx - [int][Math]::Floor($dw / 2)), ($Ground - $dh), $dw, $dh
    $attr = New-Object System.Drawing.Imaging.ImageAttributes
    $attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $g.DrawImage($img, $dst, $r.X, $r.Y, $r.Width, $r.Height, 'Pixel', $attr)
    $attr.Dispose()
}

# text with tracking, centered on cx; y is the top of the line box
function Draw-Spaced($g, [string]$s, $font, $color, [float]$cx, [float]$y, [float]$track) {
    $fmt = [System.Drawing.StringFormat]::GenericTypographic
    $widths = @()
    foreach ($ch in $s.ToCharArray()) { $widths += $g.MeasureString([string]$ch, $font, 1000, $fmt).Width }
    $x = $cx - (($widths | Measure-Object -Sum).Sum + $track * ($s.Length - 1)) / 2
    $brush = New-Object System.Drawing.SolidBrush $color
    for ($i = 0; $i -lt $s.Length; $i++) {
        $g.DrawString([string]$s[$i], $font, $brush, [float]$x, $y, $fmt)
        $x += $widths[$i] + $track
    }
    $brush.Dispose()
}

function Draw-Lozenge($g, [float]$cx, [float]$cy, [float]$hw, [float]$hh, $color) {
    $pts = [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF $cx, ($cy - $hh)),
        (New-Object System.Drawing.PointF ($cx + $hw), $cy),
        (New-Object System.Drawing.PointF $cx, ($cy + $hh)),
        (New-Object System.Drawing.PointF ($cx - $hw), $cy))
    $b = New-Object System.Drawing.SolidBrush $color
    $g.FillPolygon($b, $pts)
    $b.Dispose()
}

function Set-Quality($g) {
    $g.SmoothingMode = 'AntiAlias'
    $g.InterpolationMode = 'HighQualityBicubic'
    $g.PixelOffsetMode = 'HighQuality'
    $g.CompositingQuality = 'HighQuality'
    $g.TextRenderingHint = 'AntiAlias'
}

$px = [System.Drawing.GraphicsUnit]::Pixel
$italic = [System.Drawing.FontStyle]::Italic
$fName = New-Object System.Drawing.Font 'Palatino Linotype', 30, $italic, $px
$fCap  = New-Object System.Drawing.Font 'Yu Mincho Demibold', 14, $px
$fSeal = New-Object System.Drawing.Font 'Palatino Linotype', 12, $italic, $px
$captions = Read-Table (Join-Path $here 'shell-text.txt') '='

foreach ($name in $Shell) {
    $dir = Join-Path $root "shell\$name"
    $title = (Read-Table (Join-Path $dir 'descript.txt') ',')['name']

    $bmp = New-Object System.Drawing.Bitmap ($W * 2), ($H * 2), ([System.Drawing.Imaging.PixelFormat]::Format32bppPArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    Set-Quality $g
    $g.ScaleTransform(2, 2)
    $g.Clear($Night)

    # glow behind the characters
    $glow = New-Object System.Drawing.Drawing2D.GraphicsPath
    $glow.AddEllipse(-20, 5, 310, 250)
    $pgb = New-Object System.Drawing.Drawing2D.PathGradientBrush $glow
    $pgb.CenterPoint = New-Object System.Drawing.PointF 135, 140
    $pgb.CenterColor = [System.Drawing.Color]::FromArgb(34, $Clay)
    $pgb.SurroundColors = [System.Drawing.Color[]]@([System.Drawing.Color]::FromArgb(0, $Clay))
    $g.FillPath($pgb, $glow)
    $pgb.Dispose(); $glow.Dispose()

    # double frame, 6px and 9px from the edge
    $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(230, $NightGold)), 1
    $g.DrawRectangle($pen, 6.5, 6.5, ($W - 13), ($H - 13))
    $pen.Color = [System.Drawing.Color]::FromArgb(150, $NightGold)
    $g.DrawRectangle($pen, 9.5, 9.5, ($W - 19), ($H - 19))
    $pen.Dispose()

    # caption column
    $tx = 345
    Draw-Spaced $g $title $fName $NightInk $tx 76 0.5
    $dy = 125.5
    foreach ($side in @(-1, 1)) {
        $x0 = $tx + $side * 14; $x1 = $tx + $side * 64
        $lb = New-Object System.Drawing.Drawing2D.LinearGradientBrush (
            (New-Object System.Drawing.PointF $x0, $dy), (New-Object System.Drawing.PointF $x1, $dy),
            ([System.Drawing.Color]::FromArgb(220, $NightGold)), ([System.Drawing.Color]::FromArgb(0, $NightGold)))
        $lp = New-Object System.Drawing.Pen $lb, 1
        $g.DrawLine($lp, [float]$x0, [float]$dy, [float]$x1, [float]$dy)
        $lp.Dispose(); $lb.Dispose()
    }
    Draw-Lozenge $g $tx $dy 5 2.5 $NightGold
    Draw-Lozenge $g ($tx - 10) $dy 2 1.5 $NightGold
    Draw-Lozenge $g ($tx + 10) $dy 2 1.5 $NightGold
    Draw-Spaced $g $captions[$name] $fCap $NightInkSoft $tx 138 1.5

    # wax seal (bottom right)
    $sx = 404; $sy = 215; $sr = 11
    $pts = New-Object 'System.Drawing.PointF[]' 36
    for ($i = 0; $i -lt 36; $i++) {
        $t = 2 * [Math]::PI * $i / 36
        $rr = $sr + 0.7 * [Math]::Sin($t * 5 + 0.7) + 0.4 * [Math]::Sin($t * 9)
        $pts[$i] = New-Object System.Drawing.PointF ([float]($sx + $rr * [Math]::Cos($t))), ([float]($sy + $rr * [Math]::Sin($t)))
    }
    $sb = New-Object System.Drawing.SolidBrush $Wine
    $g.FillClosedCurve($sb, $pts)
    $sb.Dispose()
    Draw-Spaced $g 'C' $fSeal ([System.Drawing.Color]::FromArgb(220, $Vellum)) $sx ($sy - 8) 0
    $g.Dispose()

    # scale down, then put the characters on
    $out = New-Object System.Drawing.Bitmap $W, $H, ([System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $og = [System.Drawing.Graphics]::FromImage($out)
    Set-Quality $og
    $attr = New-Object System.Drawing.Imaging.ImageAttributes
    $attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $og.DrawImage($bmp, (New-Object System.Drawing.Rectangle 0, 0, $W, $H), 0, 0, $bmp.Width, $bmp.Height, 'Pixel', $attr)
    $attr.Dispose(); $bmp.Dispose()

    $c = Get-Dressed $dir @('surface0.png', 'dress_0.png', 'dress_front_0.png', 'tiara_0.png', 'rose_0.png', 'fan_western_0.png', 'dress_hand_0.png')
    $a = Get-Dressed $dir @('surface10.png', 'butler_tailcoat_10.png', 'tray_tea_10.png')
    $cr = Get-Bounds $c
    $ar = Get-Bounds $a
    # one scale for both, so that they keep the proportion of the shell
    $scale = $ClaudiaHeight / $cr.Height
    if ([Math]::Abs($scale - 1) -lt 0.03) { $scale = 1.0 }
    Draw-Figure $og $a $ar 212 $scale
    Draw-Figure $og $c $cr 95 $scale
    $c.Dispose(); $a.Dispose(); $og.Dispose()

    if ($OutDir) { $path = Join-Path $OutDir "$name.png" } else { $path = Join-Path $dir 'thumbnail.png' }
    $out.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $out.Dispose()
    Write-Host ("wrote: {0} (claudia {1}px, scale {2:N3})" -f $path, $cr.Height, $scale)
}
foreach ($f in @($fName, $fCap, $fSeal)) { $f.Dispose() }
