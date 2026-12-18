# Windows diagnosis — lessons behind the `windows-checkup` skill

From the 2026-12-03 and 2026-12-09 sessions. Machine details are deliberately left out.

- Read performance through CIM classes, not `Get-Counter`: counter paths are translated on
  a non-English Windows, class names are not.
- List drive letters from `Win32_LogicalDisk` and join partitions onto them. A letter with
  no partition is a cloud or network drive, not a disk; say so before testing hardware.
- A sync client holding a full core with zero pending uploads is in a rescan loop, not a
  first upload. The usual cause is one client backing up folders that already sit inside
  another client's folder.
- Error bursts just before a shutdown or sleep are a symptom of the shutdown, not a lead.
- Two thresholds false-alarmed on a real machine and were corrected: Defender in passive
  mode beside a third-party antivirus is normal, and Pages/s means little while half the
  RAM is free.
- The probe is written in Windows PowerShell 5.1 syntax so it runs on a stock machine.
- A session that is not elevated cannot read SMART counters or BitLocker state, and cannot
  remove a driver. Write a script for the owner to run as administrator; it stops unless a
  recent restore point and a driver backup exist.
