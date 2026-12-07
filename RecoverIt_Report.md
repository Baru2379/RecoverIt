# RecoverIt
## Deleted File Carver for Disk Images

Solo Python Programming project | MSc Digital Forensics and Information Security  
Domain: Disk Forensics | Assignment topic: RecoverIt (Group 11)

## Objective and evidence

RecoverIt examines a small raw disk image for contiguous JPEG and PDF file
candidates, records their offsets, and verifies the image's SHA-256 before
and after the scan. The 16,384-byte synthetic evidence image,
`recoverit_sample.img`, contains a complete JPEG, a complete PDF and a
JPEG deliberately truncated before its end marker. The image was created
for this experiment.

## Method

1. Select the image and the JPEG/PDF file types from the interactive menu.
2. Read the image bytes in binary mode and calculate their SHA-256.
3. Locate JPEG headers (`FF D8 FF`) and PDF headers (`%PDF-`). Search for
   JPEG end markers (`FF D9`) or PDF end markers (`%%EOF`) before the
   next header of the same type. Include the PDF EOF line ending when present.
4. Write complete candidates to a new output directory and hash each file.
   Record candidates without a footer as `missing_footer` in the CSV.
5. Reopen the evidence image in read-only mode, hash it again, and write
   the timestamps and hash comparison to `evidence_integrity.json`.
6. Use pandas and NumPy to summarize the log and Matplotlib to create the
   three labeled charts.

## Results

| Byte offset (zero-based) | Type | Status | Size (bytes) |
|---:|---|---|---:|
| 512 | JPEG | Recovered | 1,522 |
| 4,096 | PDF | Recovered | 590 |
| 12,288 | JPEG | Missing footer | |

The two recovered files totaled 2,112 bytes, with a mean and median of
1,056 bytes. The recovered JPEG started 3,584 bytes before the PDF. The
recovered files matched the corresponding bytes of the input image and
their recorded SHA-256 values. The same evidence SHA-256 was measured
before and after analysis:

```
1b0e96e3c53eadaba1c10d9e3c211e03d99412fb4bf829578c3117b6ddc7ab85
```

### Charts

![Recovered count by file type](final_demo/charts/recovered_by_type.png)

![Histogram of recovered file sizes](final_demo/charts/size_histogram.png)

![Recovered sizes at their image offsets](final_demo/charts/offset_scatter.png)

## Testing and interpretation

The full menu workflow recovered both file types, displayed the CSV, and
generated all three plots. A PDF-only test recovered just the PDF. A
signature-free image produced a header-only log and three charts with zero
recoveries. A missing source image was rejected, and an existing output
directory was protected from overwrite.

The results show that contiguous file bytes can be located without
filesystem metadata. A signature match is a candidate. The method cannot
establish original filenames, deletion history, or file ownership.
Fragmentation, overwriting, embedded signatures, and multiple PDF EOF
markers can affect the result. The scanner reads the entire image into
memory and is designed for small sample images.

## Run the project

Open PowerShell in the extracted project folder. The packaged versions
were tested with Python 3.13. Install the dependencies if needed:

```powershell
python -m pip install -r requirements.txt
python main.py
```

Choose **1**, then press Enter at the three prompts to use the sample,
both file types, and the default output folder `menu_recovery`. For a
repeat run, choose a fresh folder. Choose **2** to read the CSV and **4**
to generate charts. The default CSV path uses `menu_recovery`. To browse the
packaged demonstration, enter `final_demo/recovery_log.csv` at the prompt.
Choose **3** to exit.

## Source files and demonstration

- `main.py` provides the integrated menu.
- `recoverit_scanner.py` handles carving, logging, and hashing.
- `recoverit_analysis.py` computes statistics and creates the charts.
- `final_demo/` contains the recovered files, CSV, integrity record and plots
  from the verified run.

For the viva, explain why hexadecimal signatures are useful, what a byte
offset represents, why the incomplete JPEG was skipped, and what matching
SHA-256 values establish about the sample image.

## Desktop interface

Launch the desktop window by double-clicking Launch_RecoverIt.bat or running
python recoverit_gui.py from the project folder.

Browse Image selects a sample disk image. JPEG and PDF checkboxes select
the recovery types. Recover Files asks for a parent folder and creates
a uniquely named recovery directory. Results appear in a table, with the
recorded before-and-after SHA-256 values underneath the controls.

View Log opens an existing RecoverIt CSV, including logs from the terminal
version. View Charts generates and displays three charts in tabs.
Open Output Folder reveals the result directory in Windows Explorer.
Open Selected File opens a recovered file using its associated application.

The interface was tested by loading the existing demonstration log, running
recovery in a background worker, checking all three result rows and the
matching hashes, and generating and displaying all three PNG charts.
