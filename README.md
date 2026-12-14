# RecoverIt
Python disk forensics tool for JPEG/PDF file carving and SHA-256 integrity verification
# RecoverIt
## Deleted File Carver for Disk Images

RecoverIt is a Python disk forensics project that searches small raw disk images for JPEG and PDF file signatures, extracts complete candidates, and records their offsets, sizes, and SHA-256 hashes.

## Team
- Bharathkumar S — MSDFR005
- Viraj
- Darshan kumar j,
- Amith p
- Siddaram reddy
- Yashwanth
- Rahul

Course: M.Sc. Digital Forensics and Information Security  
Project topic: Group 11 — Disk Forensics

## Features
- Desktop interface and terminal menu
- JPEG and PDF file carving
- Recovery logs exported to CSV
- Source-image SHA-256 verification before and after analysis
- Incomplete-file candidate detection
- Charts showing recovered file types, sizes, and offsets

## Requirements
- Python 3.11 or later
- Tkinter for the desktop interface
- pandas, NumPy, and Matplotlib

## Installation
Download and extract this repository, then open a terminal in the project folder.

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the Application

### Desktop interface
```powershell
python recoverit_gui.py
```

On Windows, you can also double-click `Launch_RecoverIt.bat`.

### Terminal menu
```powershell
python main.py
```

## Workflow
1. Select a raw disk image.
2. Choose JPEG, PDF, or both file types.
3. Select an output location.
4. Run recovery.
5. Inspect the recovered files and CSV log.
6. Compare the source-image hashes.
7. Generate and review the charts.

## Sample Results
The supplied synthetic image contains these candidates:

| Offset (bytes) | Type | Result | Size (bytes) |
|---:|---|---|---:|
| 512 | JPEG | Recovered | 1,522 |
| 4,096 | PDF | Recovered | 590 |
| 12,288 | JPEG | Missing footer | — |

The source-image SHA-256 matched before and after recovery.

## Output Files
- Recovered JPEG and PDF candidates
- `recovery_log.csv`
- `evidence_integrity.json`
- Charts showing recovery counts, file sizes, and image offsets

## Project Files
- `main.py` — Terminal menu
- `recoverit_gui.py` — Desktop interface
- `recoverit_scanner.py` — File carving and integrity verification
- `recoverit_analysis.py` — Analysis and chart generation
- `recoverit_sample.img` — Synthetic test image
- `requirements.txt` — Python dependencies
- `RecoverIt_Report.md` — Detailed project report

## Limitations
- Designed for small disk images, which it reads into memory.
- Supports contiguous JPEG and PDF candidates.
- Cannot reconstruct fragmented or overwritten files.
- Signature matches require further validation.
- Does not establish original filenames or deletion history.
- Matching hashes demonstrate unchanged content between measurements.

## Future Enhancements
- Support additional file formats.
- Scan large images in chunks.
- Add format-aware validation.
- Investigate fragmented-file recovery.

## Demonstration Data
The included sample image is synthetic and intended for educational testing.
