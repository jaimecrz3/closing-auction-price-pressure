$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$qa=Join-Path $root 'outputs/poster_qa'
$data=Get-Content (Join-Path $qa 'poster_content.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$final=Join-Path $root 'presentation/final_poster/final'
New-Item -ItemType Directory -Force $final | Out-Null
function RGB([string]$hex) {return [Convert]::ToInt32($hex.Substring(0,2),16)+256*[Convert]::ToInt32($hex.Substring(2,2),16)+65536*[Convert]::ToInt32($hex.Substring(4,2),16)}
$navy=RGB '102D43';$teal=RGB '00838D';$ink=RGB '354F61';$gray=RGB 'A9BAC4'
function ShapeById($slide,$id) {foreach($shape in $slide.Shapes) {if($shape.Id -eq $id){return $shape}};throw "Shape $id absent"}
function StyleText($s,[string]$text,[double]$size,[string]$font,[int]$color,[bool]$tablecell=$false) {
 if(-not $tablecell){$s.TextFrame.AutoSize=0;$s.TextFrame.WordWrap=-1}
 $s.TextFrame.TextRange.Text=$text.Replace("`n","`r")
 $s.TextFrame.MarginLeft=0;$s.TextFrame.MarginRight=0;$s.TextFrame.MarginTop=0;$s.TextFrame.MarginBottom=0
 $s.TextFrame.VerticalAnchor=1
 $r=$s.TextFrame.TextRange;$r.Font.Name=$font;$r.Font.Size=$size;$r.Font.Bold=0;$r.Font.Color.RGB=$color
 $s.TextFrame2.TextRange.Font.Spacing=0
 $r.ParagraphFormat.SpaceBefore=0;$r.ParagraphFormat.SpaceAfter=0
 $r.ParagraphFormat.LineRuleWithin=-1;$r.ParagraphFormat.SpaceWithin=1.05
 $r.ParagraphFormat.Alignment=1
}
function Text($name,[string]$text,[double]$x,[double]$y,[double]$w,[double]$h,[double]$size,[int]$color,[bool]$bold=$false) {
 $s=$slide.Shapes.AddTextbox(1,$x,$y,$w,$h);$s.Name=$name
 StyleText $s $text $size 'Arial' $color
 if($bold){$s.TextFrame.TextRange.Font.Bold=-1}
 return $s
}
function Line($name,[double]$x1,[double]$y1,[double]$x2,[double]$y2,[int]$color,[double]$weight=1) {
 $s=$slide.Shapes.AddLine($x1,$y1,$x2,$y2);$s.Name=$name;$s.Line.ForeColor.RGB=$color;$s.Line.Weight=$weight;return $s
}
function Interval($name,[double]$minimum,[double]$maximum,[double]$lo,[double]$point,[double]$hi,[double]$x,[double]$y,[double]$width,$ticks) {
 $scale=$width/($maximum-$minimum)
 $zero=$x+(0-$minimum)*$scale
 $null=Line "$name axis" $x ($y+22) ($x+$width) ($y+22) $gray .8
 $z=Line "$name zero" $zero ($y-26) $zero ($y+22) $gray 1;$z.Line.DashStyle=4
 foreach($tick in $ticks) {
  $tx=$x+($tick-$minimum)*$scale
  $null=Line "$name tick $tick" $tx ($y+22) $tx ($y+26) $gray .7
  $s=Text "$name tick label $tick" ([string]$tick) ($tx-22) ($y+29) 44 18 11.5 $ink
  $s.TextFrame.TextRange.ParagraphFormat.Alignment=2
 }
 $lx=$x+($lo-$minimum)*$scale;$px=$x+($point-$minimum)*$scale;$hx=$x+($hi-$minimum)*$scale
 $null=Line "$name 95 percent bootstrap interval" $lx $y $hx $y $teal 4
 $null=Line "$name lower CI" $lx ($y-7) $lx ($y+7) $teal 2
 $null=Line "$name upper CI" $hx ($y-7) $hx ($y+7) $teal 2
 $dot=$slide.Shapes.AddShape(9,$px-6,$y-6,12,12);$dot.Name="$name estimate";$dot.Fill.ForeColor.RGB=$navy;$dot.Line.Visible=0
}
$ppt=New-Object -ComObject PowerPoint.Application
try {
 $p=$ppt.Presentations.Open((Join-Path $root 'presentation/final_poster/template/final_poster.pptx'),-1,0,0)
 $slide=$p.Slides.Item(1)
 foreach($prop in $data.shapes.PSObject.Properties) {
  $c=$prop.Value;$s=ShapeById $slide ([int]$prop.Name)
  if($null -ne $c.x){$s.Left=[single]$c.x};if($null -ne $c.y){$s.Top=[single]$c.y}
  if($null -ne $c.w){$s.Width=[single]$c.w};if($null -ne $c.h){$s.Height=[single]$c.h}
  if($c.label) {
   if($null -eq $c.x){$s.Left=if([int]$prop.Name -ge 36){1117.1}else{44.2}}
   if($null -eq $c.w){$s.Width=if([int]$prop.Name -ge 36){419.8}else{423.5}}
   $size=14.5;if($c.size){$size=$c.size}
   StyleText $s ($c.label+"`r"+$c.body) $size 'Arial' $ink
   $label=$s.TextFrame.TextRange.Paragraphs(1,1);$label.Font.Name='Arial Black';$label.Font.Size=11;$label.Font.Color.RGB=$teal;$label.ParagraphFormat.SpaceAfter=7
  } else {
   $size=13;if($c.size){$size=$c.size};$font='Arial';if($c.font){$font=$c.font};$color=$ink;if($c.color){$color=RGB $c.color}
   StyleText $s $c.text $size $font $color
  }
 }
 $null=Text 'Verified author and programme' ($data.author+'  |  '+$data.affiliation+'  |  '+$data.date) 44.2 164 1170 22 13 ([int](RGB 'FFFFFF')) $true
 # Keep template banners, academic identity, five headings, rules and panels.
 $null=Text 'Primary figure title' 'Late-day gains tend to reverse overnight' 530 376 526 27 18 $navy $true
 $hero=Text 'Primary magnitude' (([char]0x2212)+'47.12 bp') 530 414 526 47 36 $navy $true;$hero.TextFrame.TextRange.ParagraphFormat.Alignment=2
 $s=Text 'Primary conditional interpretation' 'Conditional overnight change for a +1% final-ten-minute return' 530 470 526 22 13 $ink;$s.TextFrame.TextRange.ParagraphFormat.Alignment=2
 Interval 'Reversal' -100 20 $data.chart.beta_ci[0] $data.chart.beta_bp $data.chart.beta_ci[1] 555 525 477 @(-100,-75,-50,-25,0,20)
 $s=Text 'Primary interval label' ('95% 20-date block-bootstrap CI: ['+([char]0x2212)+'82.60, '+([char]0x2212)+'5.46] bp') 530 582 526 21 14 $navy $true;$s.TextFrame.TextRange.ParagraphFormat.Alignment=2
 # Adapt the original editable table rather than replacing it with an image.
 $tableShape=ShapeById $slide 31;$tableShape.Left=510.1;$tableShape.Top=690;$tableShape.Width=566.6;$tableShape.Height=126
 $table=$tableShape.Table;$table.Columns.Item(1).Width=218;$table.Columns.Item(2).Width=108;$table.Columns.Item(3).Width=240.6
 $values=@(@('Result','Estimate','95% bootstrap CI'),@(('Reversal ('+[char]0x03B2+')'),'-0.471','[-0.826, -0.055]'),@(('Auction interaction ('+[char]0x03B4+')'),'+0.815','[-1.065, +2.243]'),@('Sample','15 stocks','37,160 stock-days; 2016-2025'))
 for($r=1;$r -le 4;$r++) {for($c=1;$c -le 3;$c++) {
  $cell=$table.Cell($r,$c).Shape
  StyleText $cell $values[$r-1][$c-1] 13 'Arial' $ink $true
  $cell.TextFrame.MarginLeft=9;$cell.TextFrame.MarginRight=5;$cell.TextFrame.MarginTop=7
  if($r -eq 1){$cell.TextFrame.TextRange.Font.Bold=-1;$cell.TextFrame.TextRange.Font.Color.RGB=RGB 'FFFFFF'}
 }}
 $null=Text 'Auction figure title' 'Does greater auction participation dampen reversal?' 530 846 526 24 15.5 $navy $true
 $null=Text 'Quartile response levels' ('Lower quartile: '+([char]0x2212)+'50.13 bp     Higher quartile: '+([char]0x2212)+'45.07 bp') 530 874 526 20 13 $ink
 $null=Text 'Auction contrast estimate' ('Higher minus lower: +5.06 bp | 95% bootstrap CI ['+([char]0x2212)+'6.62, +13.94] bp') 530 897 526 20 13 $navy $true
 Interval 'Auction difference' -15 20 $data.chart.difference_ci[0] $data.chart.difference_bp $data.chart.difference_ci[1] 555 940 477 @(-15,-10,-5,0,5,10,15,20)
 $footer=ShapeById $slide 47
 $footer.TextFrame.TextRange.ActionSettings(1).Hyperlink.Address=$data.materials
 # Human-readable object names and editable vector chart geometry survive SaveAs.
 $pptx=Join-Path $final 'Project2_Final_Poster.pptx';$pdf=Join-Path $final 'Project2_Final_Poster.pdf'
 $p.SaveAs($pptx,24)
 $p.SaveAs($pdf,32)
 $slide.Export((Join-Path $qa 'poster_powerpoint.png'),'PNG',3200,2261)
 $measurements=@()
 foreach($s in $slide.Shapes) {
  if($s.HasTextFrame -and $s.TextFrame.HasText) {
   $measurements += [pscustomobject]@{Id=$s.Id;Name=$s.Name;Left=$s.Left;Top=$s.Top;Width=$s.Width;Height=$s.Height;TextHeight=$s.TextFrame.TextRange.BoundHeight;Text=$s.TextFrame.TextRange.Text}
  }
 }
 $measurements | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $qa 'text_bounds.json') -Encoding UTF8
 [pscustomobject]@{width_points=$p.PageSetup.SlideWidth;height_points=$p.PageSetup.SlideHeight;pptx=$pptx;pdf=$pdf} | ConvertTo-Json | Set-Content (Join-Path $qa 'export_receipt.json') -Encoding UTF8
 $p.Close()
} finally {$ppt.Quit()}





