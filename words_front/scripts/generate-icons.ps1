$iconsDir = Join-Path $PSScriptRoot "../images/icons"
if (-not (Test-Path $iconsDir)) {
    New-Item -ItemType Directory -Path $iconsDir -Force | Out-Null
}

Add-Type -AssemblyName System.Drawing

$iconSize = 48

$colors = @{
    "gray" = [System.Drawing.Color]::FromArgb(153, 153, 153)
    "orange" = [System.Drawing.Color]::FromArgb(255, 102, 0)
    "white" = [System.Drawing.Color]::FromArgb(255, 255, 255)
    "red" = [System.Drawing.Color]::FromArgb(255, 50, 50)
    "blue" = [System.Drawing.Color]::FromArgb(52, 152, 219)
    "green" = [System.Drawing.Color]::FromArgb(46, 204, 113)
    "purple" = [System.Drawing.Color]::FromArgb(155, 89, 182)
    "gold" = [System.Drawing.Color]::FromArgb(255, 215, 0)
}

function DrawHomeIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $points = @(
        [System.Drawing.Point]::new(24, 6),
        [System.Drawing.Point]::new(42, 22),
        [System.Drawing.Point]::new(42, 42),
        [System.Drawing.Point]::new(6, 42),
        [System.Drawing.Point]::new(6, 22)
    )
    $g.FillPolygon($brush, $points)
    $g.DrawPolygon($pen, $points)
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(16, 28, 16, 14))
    $pen.Dispose()
    $brush.Dispose()
}

function DrawSearchIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawArc($pen, 6, 6, 36, 36, 0, 360)
    $g.DrawLine($pen, 34, 34, 46, 46)
    $pen.Dispose()
}

function DrawPlaylistIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.DrawRectangle($pen, 6, 6, 36, 36)
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(14, 14, 28, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(14, 24, 24, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(14, 34, 20, 6))
    $pen.Dispose()
    $brush.Dispose()
}

function DrawProfileIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 2)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.FillEllipse($brush, [System.Drawing.Rectangle]::new(6, 6, 36, 36))
    $g.DrawEllipse($pen, [System.Drawing.Rectangle]::new(6, 6, 36, 36))
    $g.FillEllipse([System.Drawing.Brushes]::White, [System.Drawing.Rectangle]::new(16, 16, 6, 6))
    $g.FillEllipse([System.Drawing.Brushes]::White, [System.Drawing.Rectangle]::new(26, 16, 6, 6))
    $g.FillEllipse($brush, [System.Drawing.Rectangle]::new(18, 18, 2, 2))
    $g.FillEllipse($brush, [System.Drawing.Rectangle]::new(28, 18, 2, 2))
    $g.DrawArc($pen, 14, 24, 20, 10, 0, 180)
    $pen.Dispose()
    $brush.Dispose()
}

function DrawPlayIcon($g, $color) {
    $brush = New-Object System.Drawing.SolidBrush($color)
    $points = @(
        [System.Drawing.Point]::new(14, 8),
        [System.Drawing.Point]::new(38, 24),
        [System.Drawing.Point]::new(14, 40)
    )
    $g.FillPolygon($brush, $points)
    $brush.Dispose()
}

function DrawPauseIcon($g, $color) {
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(12, 8, 10, 32))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(26, 8, 10, 32))
    $brush.Dispose()
}

function DrawBackIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawLine($pen, 32, 8, 12, 24)
    $g.DrawLine($pen, 32, 40, 12, 24)
    $g.DrawLine($pen, 12, 8, 12, 40)
    $pen.Dispose()
}

function DrawFavoriteIcon($g, $color) {
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.FillPolygon($brush, @(
        [System.Drawing.Point]::new(24, 8),
        [System.Drawing.Point]::new(28, 20),
        [System.Drawing.Point]::new(42, 22),
        [System.Drawing.Point]::new(32, 32),
        [System.Drawing.Point]::new(36, 46),
        [System.Drawing.Point]::new(24, 38),
        [System.Drawing.Point]::new(12, 46),
        [System.Drawing.Point]::new(16, 32),
        [System.Drawing.Point]::new(6, 22),
        [System.Drawing.Point]::new(20, 20)
    ))
    $brush.Dispose()
}

function DrawMoreIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawLine($pen, 24, 10, 24, 16)
    $g.DrawLine($pen, 24, 24, 24, 30)
    $g.DrawLine($pen, 24, 38, 24, 44)
    $pen.Dispose()
}

function DrawShareIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawArc($pen, 6, 6, 36, 36, 0, 360)
    $g.DrawLine($pen, 24, 24, 36, 36)
    $g.DrawLine($pen, 36, 36, 42, 30)
    $g.DrawLine($pen, 36, 36, 42, 42)
    $pen.Dispose()
}

function DrawDownloadIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawLine($pen, 12, 12, 12, 36)
    $g.DrawLine($pen, 36, 12, 36, 36)
    $g.DrawLine($pen, 12, 36, 36, 36)
    $g.DrawLine($pen, 24, 12, 24, 28)
    $g.DrawLine($pen, 24, 28, 18, 36)
    $g.DrawLine($pen, 24, 28, 30, 36)
    $pen.Dispose()
}

function DrawSettingIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawArc($pen, 6, 6, 36, 36, 0, 360)
    $g.FillRectangle([System.Drawing.SolidBrush]$color, [System.Drawing.Rectangle]::new(22, 2, 4, 8))
    $g.FillRectangle([System.Drawing.SolidBrush]$color, [System.Drawing.Rectangle]::new(42, 22, 8, 4))
    $g.FillRectangle([System.Drawing.SolidBrush]$color, [System.Drawing.Rectangle]::new(22, 38, 4, 8))
    $g.FillRectangle([System.Drawing.SolidBrush]$color, [System.Drawing.Rectangle]::new(-2, 22, 8, 4))
    $pen.Dispose()
}

function DrawHistoryIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.DrawArc($pen, 6, 6, 36, 36, 0, 270)
    $g.DrawLine($pen, 6, 24, 6, 6)
    $g.DrawLine($pen, 24, 42, 6, 42)
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(14, 14, 10, 4))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(14, 24, 14, 4))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(14, 34, 8, 4))
    $pen.Dispose()
    $brush.Dispose()
}

function DrawAddIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawLine($pen, 24, 6, 24, 42)
    $g.DrawLine($pen, 6, 24, 42, 24)
    $pen.Dispose()
}

function DrawDeleteIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawLine($pen, 10, 10, 38, 38)
    $g.DrawLine($pen, 38, 10, 10, 38)
    $pen.Dispose()
}

function DrawClearIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $g.DrawLine($pen, 14, 14, 34, 34)
    $g.DrawLine($pen, 34, 14, 14, 34)
    $pen.Dispose()
}

function DrawVipIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $points = @(
        [System.Drawing.Point]::new(24, 4),
        [System.Drawing.Point]::new(28, 16),
        [System.Drawing.Point]::new(44, 16),
        [System.Drawing.Point]::new(32, 26),
        [System.Drawing.Point]::new(36, 42),
        [System.Drawing.Point]::new(24, 34),
        [System.Drawing.Point]::new(12, 42),
        [System.Drawing.Point]::new(16, 26),
        [System.Drawing.Point]::new(4, 16),
        [System.Drawing.Point]::new(20, 16)
    )
    $g.FillPolygon($brush, $points)
    $g.DrawPolygon($pen, $points)
    $pen.Dispose()
    $brush.Dispose()
}

function DrawListIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 8, 32, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 20, 32, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 32, 32, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 14, 8, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 26, 8, 6))
    $pen.Dispose()
    $brush.Dispose()
}

function DrawMenuIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 8, 32, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 20, 32, 6))
    $g.FillRectangle($brush, [System.Drawing.Rectangle]::new(8, 32, 32, 6))
    $pen.Dispose()
    $brush.Dispose()
}

function DrawPrevIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.FillPolygon($brush, @(
        [System.Drawing.Point]::new(30, 8),
        [System.Drawing.Point]::new(10, 24),
        [System.Drawing.Point]::new(30, 40)
    ))
    $g.DrawLine($pen, 10, 8, 10, 40)
    $pen.Dispose()
    $brush.Dispose()
}

function DrawNextIcon($g, $color) {
    $pen = New-Object System.Drawing.Pen($color, 3)
    $brush = New-Object System.Drawing.SolidBrush($color)
    $g.FillPolygon($brush, @(
        [System.Drawing.Point]::new(18, 8),
        [System.Drawing.Point]::new(38, 24),
        [System.Drawing.Point]::new(18, 40)
    ))
    $g.DrawLine($pen, 38, 8, 38, 40)
    $pen.Dispose()
    $brush.Dispose()
}

function CreateIcon($name, $colorName) {
    $bitmap = New-Object System.Drawing.Bitmap($iconSize, $iconSize)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.Clear([System.Drawing.Color]::Transparent)
    
    $color = $colors[$colorName]
    
    switch ($name) {
        "home" { DrawHomeIcon $graphics $color }
        "home-active" { DrawHomeIcon $graphics $color }
        "search" { DrawSearchIcon $graphics $color }
        "search-active" { DrawSearchIcon $graphics $color }
        "playlist" { DrawPlaylistIcon $graphics $color }
        "playlist-active" { DrawPlaylistIcon $graphics $color }
        "profile" { DrawProfileIcon $graphics $color }
        "profile-active" { DrawProfileIcon $graphics $color }
        "play" { DrawPlayIcon $graphics $color }
        "pause" { DrawPauseIcon $graphics $color }
        "back" { DrawBackIcon $graphics $color }
        "back-white" { DrawBackIcon $graphics $color }
        "favorite" { DrawFavoriteIcon $graphics $color }
        "favorite-empty" { DrawFavoriteIcon $graphics $color }
        "more" { DrawMoreIcon $graphics $color }
        "share" { DrawShareIcon $graphics $color }
        "download" { DrawDownloadIcon $graphics $color }
        "setting" { DrawSettingIcon $graphics $color }
        "history" { DrawHistoryIcon $graphics $color }
        "add" { DrawAddIcon $graphics $color }
        "delete" { DrawDeleteIcon $graphics $color }
        "clear" { DrawClearIcon $graphics $color }
        "vip" { DrawVipIcon $graphics $color }
        "play-default" { DrawPlayIcon $graphics $color }
        "list" { DrawListIcon $graphics $color }
        "menu" { DrawMenuIcon $graphics $color }
        "next" { DrawNextIcon $graphics $color }
        "prev" { DrawPrevIcon $graphics $color }
    }
    
    $bitmap.Save((Join-Path $iconsDir "$name.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $graphics.Dispose()
    $bitmap.Dispose()
    Write-Host "Created $name.png"
}

CreateIcon "home" "gray"
CreateIcon "home-active" "orange"
CreateIcon "search" "gray"
CreateIcon "search-active" "orange"
CreateIcon "playlist" "gray"
CreateIcon "playlist-active" "orange"
CreateIcon "profile" "gray"
CreateIcon "profile-active" "orange"
CreateIcon "play-default" "orange"
CreateIcon "back" "gray"
CreateIcon "back-white" "white"
CreateIcon "play" "orange"
CreateIcon "pause" "orange"
CreateIcon "favorite" "red"
CreateIcon "favorite-empty" "gray"
CreateIcon "share" "gray"
CreateIcon "more" "gray"
CreateIcon "download" "blue"
CreateIcon "setting" "gray"
CreateIcon "history" "purple"
CreateIcon "add" "green"
CreateIcon "delete" "red"
CreateIcon "clear" "gray"
CreateIcon "vip" "gold"
CreateIcon "list" "gray"
CreateIcon "menu" "gray"
CreateIcon "next" "gray"
CreateIcon "prev" "gray"

Write-Host "All icons created successfully!"
