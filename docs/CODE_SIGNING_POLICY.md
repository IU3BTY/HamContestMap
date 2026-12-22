# Code signing policy

**Status:** Ham Contest Map is applying to the [SignPath Foundation](https://signpath.org/) open-source program.
Until the application is approved, `HamContestMap.exe` is **not** signed.

Once approved, the Windows release will use:
*Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).*

## What is signed

- `HamContestMap.exe`, attached to each GitHub Release as `HamContestMap_vX.Y.Z.zip`.

Nothing else is signed with the project certificate.

## How it is built

- Built only by GitHub Actions (`.github/workflows/release.yml`) from the public source of the repository
  [iu3bty/HamContestMap](https://github.com/iu3bty/HamContestMap), when a Release is published.
- Each build publishes `SHA256SUMS.txt` and a GitHub build-provenance attestation.
- Every signing request is approved by hand by the approver below.

## Team roles

| Role | Member |
| --- | --- |
| Author (committer) | Valerio Spagnolo, IU3BTY ([@iu3bty](https://github.com/iu3bty)) |
| Reviewer | Valerio Spagnolo, IU3BTY |
| Approver | Valerio Spagnolo, IU3BTY |

All team members use multi-factor authentication on GitHub and SignPath.

## Privacy

Ham Contest Map does not collect, send or sell personal data and has no telemetry or tracking.
It works on your PC: QSOs and settings are stored in files next to the program.
It connects to the Internet only for these features, which you can use or ignore:

- `api.github.com` – check whether a new version has been released (no data sent apart from the normal web request);
- `contestonlinescore.com` – show the online scoreboard of the current contest;
- `n1mmwp.hamdocs.com` – download the public call history files of N1MM Logger+.
- `www.country-files.com` – download the latest DXCC prefix file (CTY) when you press "Update CTY file".

The web page of the program is served only on your PC (`127.0.0.1`) or, if you turn on the smartphone view,
on your local network.

## Changes to your system

The program changes nothing in Windows. It only edits the N1MM+ settings file when you press
"Set up N1MM+ for me", and it always makes a backup copy first.
To uninstall it, close it and delete its folder.
