#Requires -Version 5.1
<#
  windows-checkup probe - read-only performance evidence for a Windows PC.

  Usage:
    powershell -NoProfile -ExecutionPolicy Bypass -File probe.ps1 [-Drive G] [-Days 14] [-SampleSeconds 10] [-SpeedTest]

  Changes nothing on the machine. The one exception is -SpeedTest, which writes
  and deletes a temporary file on the focus drive and on the system drive.
  ASCII only, Windows PowerShell 5.1 syntax: it has to run on a customer's
  untouched machine, in any display language.
#>
param(
    [string]$Drive,
    [int]$Days = 14,
    [int]$SampleSeconds = 10,
    [switch]$SpeedTest,
    [int]$SpeedTestMB = 256
)

$ErrorActionPreference = 'Stop'
$flags = New-Object System.Collections.Generic.List[string]
$since = (Get-Date).AddDays(-$Days)
if ($Drive) { $Drive = $Drive.Trim().TrimEnd(':', '\').ToUpper() }

function Section([string]$title, [scriptblock]$body) {
    Write-Output ''
    Write-Output "== $title =="
    try { & $body }
    catch { Write-Output "UNAVAILABLE: $($_.Exception.Message)" }
}
function Table($rows) {
    if ($null -eq $rows -or @($rows).Count -eq 0) { Write-Output '(none)'; return }
    ($rows | Format-Table -AutoSize | Out-String -Width 220).TrimEnd() -split "`r?`n" |
        Where-Object { $_ -ne '' }
}
function GB($bytes) { [math]::Round($bytes / 1GB, 1) }

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
    ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

Write-Output "windows-checkup probe  $(Get-Date -Format 'yyyy-MM-dd HH:mm')  admin=$isAdmin  window=${Days}d  focus=$(if ($Drive) { "${Drive}:" } else { 'none' })"
if (-not $isAdmin) { Write-Output 'Not elevated: SMART counters and BitLocker state will be UNAVAILABLE. Re-run elevated for those.' }

# ---------------------------------------------------------------- system
Section 'SYSTEM' {
    $cs = Get-CimInstance Win32_ComputerSystem
    $os = Get-CimInstance Win32_OperatingSystem
    $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
    $uptime = (Get-Date) - $os.LastBootUpTime
    $ramTotal = $cs.TotalPhysicalMemory
    $ramFreePct = [math]::Round(($os.FreePhysicalMemory * 1KB) / $ramTotal * 100)
    Write-Output "Machine : $($cs.Manufacturer) $($cs.Model)"
    Write-Output "Windows : $($os.Caption -replace '[^\x20-\x7E]', '') build $($os.BuildNumber)"
    Write-Output "CPU     : $($cpu.Name.Trim())  cores=$($cpu.NumberOfCores) threads=$($cpu.NumberOfLogicalProcessors)"
    Write-Output "RAM     : $(GB $ramTotal) GB total, $ramFreePct% free"
    Write-Output ("Uptime  : {0}d {1}h (last boot {2:yyyy-MM-dd HH:mm})" -f $uptime.Days, $uptime.Hours, $os.LastBootUpTime)
    if ($ramFreePct -lt 10) { $flags.Add("RAM: only $ramFreePct% free - memory pressure, expect paging") }
    if ($uptime.TotalDays -gt 14) { $flags.Add("Uptime $($uptime.Days) days - restart before trusting any other reading") }
    $plan = (powercfg /getactivescheme) -replace '^.*\((.*)\).*$', '$1'
    Write-Output "Power   : $plan"
}

# ---------------------------------------------------------------- disks
$partByLetter = @{}
$diskByNumber = @{}
Section 'PHYSICAL DISKS' {
    $rows = foreach ($d in Get-Disk) {
        $diskByNumber[[int]$d.Number] = $d
        $pd = Get-PhysicalDisk | Where-Object { $_.DeviceId -eq "$($d.Number)" } | Select-Object -First 1
        if ($d.HealthStatus -ne 'Healthy') { $flags.Add("Disk $($d.Number) ($($d.FriendlyName)) health is $($d.HealthStatus)") }
        [pscustomobject]@{
            Disk = $d.Number; Model = $d.FriendlyName; Bus = $d.BusType
            Media = $(if ($pd) { $pd.MediaType } else { '?' })
            SizeGB = GB $d.Size; Health = $d.HealthStatus; Status = $d.OperationalStatus
            Style = $d.PartitionStyle
        }
    }
    Table $rows
    foreach ($p in Get-Partition | Where-Object { $_.DriveLetter }) { $partByLetter["$($p.DriveLetter)"] = $p }
}

Section 'DRIVE LETTERS' {
    # Win32_LogicalDisk is the base list on purpose: it also shows letters that have
    # no partition behind them (network shares, cloud-sync drives, virtual disks).
    $types = @{ 2 = 'Removable'; 3 = 'Local'; 4 = 'Network'; 5 = 'Optical'; 6 = 'RamDisk' }
    $rows = foreach ($l in Get-CimInstance Win32_LogicalDisk) {
        $letter = $l.DeviceID.TrimEnd(':')
        $p = $partByLetter[$letter]
        $on = '-'
        if ($p) { $dk = $diskByNumber[[int]$p.DiskNumber]; $on = "disk $($p.DiskNumber) ($($dk.BusType))" }
        elseif ($l.DriveType -eq 4) { $on = "network $($l.ProviderName)" }
        elseif ($l.DriveType -eq 3) { $on = 'NO PARTITION (virtual/cloud)' }
        $freePct = $null
        if ($l.Size) { $freePct = [math]::Round($l.FreeSpace / $l.Size * 100) }
        if ($l.DriveType -eq 3 -and $null -ne $freePct -and $freePct -lt 10) { $flags.Add("${letter}: is $freePct% free - too full") }
        if ($letter -eq $Drive) {
            if (-not $p -and $l.DriveType -eq 3) { $flags.Add("${letter}: has no partition on any physical disk - it is a virtual or cloud-sync drive ('$($l.VolumeName)'); the suspect is its sync client process, not hardware") }
            if ($l.DriveType -eq 4) { $flags.Add("${letter}: is a network drive ($($l.ProviderName)) - an unreachable share stalls Explorer and every app that enumerates drives") }
            if ($p -and $dk.BusType -eq 'USB') { $flags.Add("${letter}: sits on a USB disk ($($dk.FriendlyName)) - check the port speed, the cable and the enclosure") }
            if ($l.FileSystem -in 'FAT32', 'exFAT' -and $p) { $flags.Add("${letter}: is $($l.FileSystem) - no journal, slow with many small files") }
        }
        [pscustomobject]@{
            Letter = $l.DeviceID; Type = $types[[int]$l.DriveType]; Label = $l.VolumeName; FS = $l.FileSystem
            SizeGB = $(if ($l.Size) { GB $l.Size }); 'Free%' = $freePct; On = $on
        }
    }
    Table $rows
    if ($Drive -and -not ($rows | Where-Object { $_.Letter -eq "${Drive}:" })) {
        $flags.Add("${Drive}: is not present right now - a drive that comes and goes is itself a finding")
    }
}

Section 'DISK RELIABILITY (SMART)' {
    if (-not $isAdmin) { throw 'needs an elevated session' }
    $rows = foreach ($pd in Get-PhysicalDisk) {
        $r = $pd | Get-StorageReliabilityCounter
        if ($r.ReadErrorsUncorrected -gt 0 -or $r.WriteErrorsUncorrected -gt 0) { $flags.Add("Disk $($pd.DeviceId) ($($pd.FriendlyName)) has uncorrected read/write errors - back up first") }
        if ($r.Wear -ge 90) { $flags.Add("Disk $($pd.DeviceId) wear is $($r.Wear)%") }
        if ($r.Temperature -ge 60) { $flags.Add("Disk $($pd.DeviceId) is at $($r.Temperature) C") }
        [pscustomobject]@{
            Disk = $pd.DeviceId; Model = $pd.FriendlyName; TempC = $r.Temperature; 'Wear%' = $r.Wear
            PowerOnH = $r.PowerOnHours; ReadErrUncorr = $r.ReadErrorsUncorrected; WriteErrUncorr = $r.WriteErrorsUncorrected
            ReadLatMaxMs = $r.ReadLatencyMax
        }
    }
    Table $rows
}

# ---------------------------------------------------------------- live load
Section "LIVE LOAD (${SampleSeconds}s sample)" {
    # CIM perf classes, not Get-Counter: counter paths are translated on a
    # non-English Windows, class and property names are not.
    $d0 = Get-CimInstance Win32_PerfRawData_PerfDisk_PhysicalDisk | Where-Object { $_.Name -ne '_Total' }
    $p0 = @{}
    foreach ($p in Get-Process) { if ($null -ne $p.CPU) { $p0[$p.Id] = $p.CPU } }
    $cpu = @(); $freq = @(); $avail = @(); $pages = @()
    for ($i = 0; $i -lt $SampleSeconds; $i++) {
        Start-Sleep -Seconds 1
        $cpu += (Get-CimInstance Win32_PerfFormattedData_PerfOS_Processor -Filter "Name='_Total'").PercentProcessorTime
        $m = Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory
        $avail += $m.AvailableMBytes; $pages += $m.PagesPersec
        try { $freq += (Get-CimInstance Win32_PerfFormattedData_Counters_ProcessorInformation -Filter "Name='_Total'").PercentofMaximumFrequency } catch { }
    }
    $d1 = Get-CimInstance Win32_PerfRawData_PerfDisk_PhysicalDisk | Where-Object { $_.Name -ne '_Total' }

    $cpuAvg = [math]::Round(($cpu | Measure-Object -Average).Average)
    $pagesAvg = [math]::Round(($pages | Measure-Object -Average).Average)
    Write-Output "CPU avg $cpuAvg%  peak $(($cpu | Measure-Object -Maximum).Maximum)%"
    Write-Output "Memory available min $(($avail | Measure-Object -Minimum).Minimum) MB, hard page activity avg $pagesAvg pages/s"
    if ($cpuAvg -ge 80) { $flags.Add("CPU averaged $cpuAvg% while idle-sampling - see TOP PROCESSES") }
    # Pages/s also counts mapped-file reads, so it only means RAM shortage when free memory is low too.
    $availMin = ($avail | Measure-Object -Minimum).Minimum
    $ramMB = (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1MB
    if ($pagesAvg -ge 1000 -and $availMin -lt $ramMB * 0.15) { $flags.Add("Paging at $pagesAvg pages/s with only $availMin MB free - RAM is short or a process is leaking") }
    if ($freq.Count) {
        $freqAvg = [math]::Round(($freq | Measure-Object -Average).Average)
        Write-Output "CPU frequency avg $freqAvg% of maximum"
        if ($freqAvg -lt 60 -and $cpuAvg -ge 50) { $flags.Add("CPU is busy ($cpuAvg%) yet clocked at $freqAvg% of maximum - thermal or power throttling") }
    }

    $rows = foreach ($a in $d0) {
        $b = $d1 | Where-Object { $_.Name -eq $a.Name }
        if (-not $b) { continue }
        # Raw counters: value = delta(counter) / delta(base). Idle time and queue
        # length tick in 100ns units against the 100ns timestamp.
        $dt = [double]($b.Timestamp_Sys100NS - $a.Timestamp_Sys100NS)
        if ($dt -le 0) { continue }
        $idle = [math]::Max(0, [math]::Min(100, ($b.PercentIdleTime - $a.PercentIdleTime) / $dt * 100))
        $queue = ($b.AvgDiskQueueLength - $a.AvgDiskQueueLength) / $dt
        $ops = [double]($b.AvgDisksecPerTransfer_Base - $a.AvgDisksecPerTransfer_Base)
        $latMs = $null
        if ($ops -gt 0) { $latMs = [math]::Round(($b.AvgDisksecPerTransfer - $a.AvgDisksecPerTransfer) / $b.Frequency_PerfTime / $ops * 1000, 1) }
        $mbps = [math]::Round(($b.DiskBytesPersec - $a.DiskBytesPersec) / ($dt / 1e7) / 1MB, 1)
        $busy = [math]::Round(100 - $idle)
        if ($busy -ge 80) { $flags.Add("Disk '$($a.Name)' was $busy% busy during the sample") }
        if ($null -ne $latMs -and $latMs -ge 50 -and $ops -ge 20) { $flags.Add("Disk '$($a.Name)' answers in $latMs ms per I/O (healthy: SSD under 5, HDD under 25)") }
        [pscustomobject]@{ Disk = $a.Name; 'Busy%' = $busy; Queue = [math]::Round($queue, 2); LatencyMs = $latMs; IOs = $ops; 'MB/s' = $mbps }
    }
    Table $rows

    Write-Output ''
    Write-Output 'Top processes by CPU over the sample:'
    $n = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
    $procs = foreach ($p in Get-Process) {
        if ($null -eq $p.CPU -or -not $p0.ContainsKey($p.Id)) { continue }
        [pscustomobject]@{
            Name = $p.ProcessName; PID = $p.Id
            'CPU%' = [math]::Round(($p.CPU - $p0[$p.Id]) / $SampleSeconds / $n * 100, 1)
            RamMB = [math]::Round($p.WorkingSet64 / 1MB)
        }
    }
    Table ($procs | Sort-Object 'CPU%' -Descending | Select-Object -First 8)
    Write-Output ''
    Write-Output 'Top processes by memory:'
    Table ($procs | Sort-Object RamMB -Descending | Select-Object -First 8)
}

# ---------------------------------------------------------------- history
Section "ERRORS AND WARNINGS, System log, last $Days days" {
    $ev = Get-WinEvent -FilterHashtable @{ LogName = 'System'; Level = 1, 2, 3; StartTime = $since } -ErrorAction SilentlyContinue
    $rows = $ev | Group-Object ProviderName, Id | Sort-Object Count -Descending | Select-Object -First 15 | ForEach-Object {
        $last = $_.Group | Sort-Object TimeCreated -Descending | Select-Object -First 1
        $first = $_.Group | Sort-Object TimeCreated | Select-Object -First 1
        [pscustomobject]@{
            Count = $_.Count; Provider = $last.ProviderName; Id = $last.Id; Level = $last.LevelDisplayName
            First = $first.TimeCreated.ToString('MM-dd HH:mm'); Last = $last.TimeCreated.ToString('MM-dd HH:mm')
        }
    }
    Table $rows
    # Storage-stack providers: these are the ones that mean a device is retrying,
    # timing out or resetting, which freezes the whole machine while it happens.
    $storage = $ev | Where-Object { $_.ProviderName -match '^(disk|Ntfs|volmgr|volsnap|stor.*|iaStor.*|nvme.*|USBSTOR|partmgr|Microsoft-Windows-Ntfs)$' }
    if ($storage) {
        $flags.Add("$(@($storage).Count) storage-stack errors/warnings in the last $Days days - see STORAGE EVENTS")
        Write-Output ''
        Write-Output 'STORAGE EVENTS (latest 8):'
        $storage | Sort-Object TimeCreated -Descending | Select-Object -First 8 | ForEach-Object {
            $msg = ($_.Message -split "`r?`n")[0]
            if ($msg.Length -gt 150) { $msg = $msg.Substring(0, 150) }
            Write-Output ("{0:MM-dd HH:mm} {1} {2}: {3}" -f $_.TimeCreated, $_.ProviderName, $_.Id, $msg)
        }
    }
    $unexpected = @($ev | Where-Object { $_.ProviderName -eq 'Microsoft-Windows-Kernel-Power' -and $_.Id -eq 41 }).Count
    if ($unexpected) { $flags.Add("$unexpected unexpected shutdowns (Kernel-Power 41) in the last $Days days") }
    $whea = @($ev | Where-Object { $_.ProviderName -eq 'Microsoft-Windows-WHEA-Logger' }).Count
    if ($whea) { $flags.Add("$whea hardware error reports (WHEA-Logger) in the last $Days days") }
}

Section "WHAT CHANGED, last $Days days" {
    Write-Output 'Devices configured:'
    $pnp = Get-WinEvent -FilterHashtable @{ LogName = 'Microsoft-Windows-Kernel-PnP/Configuration'; Id = 400, 410; StartTime = $since } -ErrorAction SilentlyContinue
    $rows = $pnp | ForEach-Object {
        $x = [xml]$_.ToXml()
        $id = ($x.Event.EventData.Data | Where-Object { $_.Name -eq 'DeviceInstanceId' }).'#text'
        [pscustomobject]@{ Day = $_.TimeCreated.ToString('MM-dd'); Device = $id }
    } | Where-Object { $_.Device -notmatch '^(SWD|ROOT|BTH|HID)\\' } | Sort-Object Day, Device -Unique | Select-Object -Last 20
    Table $rows

    Write-Output ''
    Write-Output 'Programs installed:'
    $keys = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
            'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
            'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'
    $cut = $since.ToString('yyyyMMdd')
    $rows = Get-ItemProperty $keys -ErrorAction SilentlyContinue |
        Where-Object { $_.DisplayName -and $_.InstallDate -match '^\d{8}$' -and $_.InstallDate -ge $cut } |
        Sort-Object InstallDate | Select-Object InstallDate, DisplayName, DisplayVersion, Publisher
    Table $rows

    Write-Output ''
    Write-Output 'Windows updates:'
    $rows = Get-HotFix | Where-Object { $_.InstalledOn -and $_.InstalledOn -ge $since } |
        Sort-Object InstalledOn | Select-Object @{ n = 'Day'; e = { $_.InstalledOn.ToString('MM-dd') } }, HotFixID, Description
    Table $rows
}

# ---------------------------------------------------------------- background work
Section 'BACKGROUND WORK THAT TARGETS DRIVES' {
    $pf = Get-CimInstance Win32_PageFileUsage
    foreach ($f in $pf) {
        Write-Output "Pagefile : $($f.Name)  allocated $($f.AllocatedBaseSize) MB, in use $($f.CurrentUsage) MB, peak $($f.PeakUsage) MB"
        if ($Drive -and $f.Name -like "${Drive}:*") { $flags.Add("The pagefile lives on ${Drive}: - every memory spill now goes through the new drive") }
    }
    if (-not $pf) { Write-Output 'Pagefile : none' }

    $ws = Get-Service WSearch -ErrorAction SilentlyContinue
    if ($ws) { Write-Output "Indexing : Windows Search service is $($ws.Status)" }
    try {
        $mp = Get-MpComputerStatus
        Write-Output "Defender : realtime=$($mp.RealTimeProtectionEnabled)  last quick scan $($mp.QuickScanEndTime)  last full scan $($mp.FullScanEndTime)"
    } catch { Write-Output 'Defender : status unavailable (third-party antivirus?)' }
    $av = Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct -ErrorAction SilentlyContinue
    if ($av) { Write-Output "Antivirus: $(($av.displayName | Sort-Object -Unique) -join ', ')" }
    # Defender stays registered in passive mode beside a third-party product, so it does not count.
    $third = @($av.displayName | Where-Object { $_ -notmatch 'Defender' } | Sort-Object -Unique)
    if ($third.Count -gt 1) { $flags.Add("More than one third-party antivirus is registered: $($third -join ', ')") }

    if ($isAdmin) {
        try {
            foreach ($b in Get-BitLockerVolume) {
                Write-Output "BitLocker: $($b.MountPoint) $($b.VolumeStatus) $($b.EncryptionPercentage)%"
                if ($b.VolumeStatus -match 'InProgress') { $flags.Add("BitLocker is still converting $($b.MountPoint) ($($b.EncryptionPercentage)%) - heavy disk load until it finishes") }
            }
        } catch { Write-Output "BitLocker: unavailable ($($_.Exception.Message))" }
    } else { Write-Output 'BitLocker: UNAVAILABLE (needs an elevated session)' }
}

Section 'STARTUP ITEMS' {
    $rows = Get-CimInstance Win32_StartupCommand | Select-Object Name, Location, @{ n = 'Command'; e = { if ($_.Command.Length -gt 90) { $_.Command.Substring(0, 90) } else { $_.Command } } }
    Table $rows
    if (@($rows).Count -gt 15) { $flags.Add("$(@($rows).Count) startup items") }
    if ($Drive) {
        $onDrive = @($rows | Where-Object { $_.Command -match "(?i)\b${Drive}:\\" })
        if ($onDrive.Count) { $flags.Add("$($onDrive.Count) startup item(s) launch from ${Drive}: - $(($onDrive.Name) -join ', ')") }
    }
}

# ---------------------------------------------------------------- opt-in write test
if ($SpeedTest) {
    Section "WRITE SPEED TEST (${SpeedTestMB} MB, write-through)" {
        $targets = @($env:SystemDrive.TrimEnd(':'))
        if ($Drive -and $Drive -ne $targets[0]) { $targets += $Drive }
        $buf = New-Object byte[] (1MB)
        (New-Object Random).NextBytes($buf)
        $speed = @{}
        foreach ($t in $targets) {
            $dir = if ($t -eq $env:SystemDrive.TrimEnd(':')) { $env:TEMP } else { "${t}:\" }
            $file = Join-Path $dir "windows-checkup-$PID.tmp"
            try {
                $fs = New-Object IO.FileStream($file, [IO.FileMode]::Create, [IO.FileAccess]::Write, [IO.FileShare]::None, 1MB, [IO.FileOptions]::WriteThrough)
                $sw = [Diagnostics.Stopwatch]::StartNew()
                for ($i = 0; $i -lt $SpeedTestMB; $i++) { $fs.Write($buf, 0, $buf.Length) }
                $fs.Flush($true); $sw.Stop(); $fs.Dispose()
                $speed[$t] = [math]::Round($SpeedTestMB / $sw.Elapsed.TotalSeconds)
                Write-Output "${t}: $($speed[$t]) MB/s sequential write"
            }
            catch { Write-Output "${t}: test failed - $($_.Exception.Message)" }
            finally { if ($fs) { $fs.Dispose() }; Remove-Item $file -Force -ErrorAction SilentlyContinue }
        }
        if ($Drive -and $speed[$Drive] -and $speed[$Drive] -lt 30) { $flags.Add("${Drive}: writes at $($speed[$Drive]) MB/s - USB 2.0 class speed or a failing device") }
    }
}

# ---------------------------------------------------------------- verdict input
Write-Output ''
Write-Output '== FLAGS =='
if ($flags.Count -eq 0) { Write-Output 'none raised by the thresholds - read the sections; a clean flag list is not a clean machine' }
else { $flags | ForEach-Object { Write-Output "! $_" } }
