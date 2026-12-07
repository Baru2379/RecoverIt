import csv
from pathlib import Path

from recoverit_scanner import recover


def run_recovery():
    image_name = input("Disk image [recoverit_sample.img]: ").strip().strip('"')
    image_path = Path(image_name or "recoverit_sample.img")

    selections = {
        "1": ("jpg", "pdf"),
        "2": ("jpg",),
        "3": ("pdf",),
    }

    print("\n1. Both JPEG and PDF")
    print("2. JPEG only")
    print("3. PDF only")
    selection = input("Choose file types [1]: ").strip()
    file_types = selections.get(selection or "1")

    if file_types is None:
        print("Invalid file type option. Enter 1, 2, or 3.")
        return

    folder_name = input("New output folder [menu_recovery]: ").strip().strip('"')
    output_dir = Path(folder_name or "menu_recovery")

    try:
        recover(image_path, output_dir, file_types)
    except FileExistsError:
        print("That output folder already exists. Try a new folder name.")
    except (OSError, ValueError) as error:
        print(f"Recovery failed: {error}")
    else:
        print(f"Recovery log saved to {output_dir / 'recovery_log.csv'}")


def choose_log():
    default_path = Path("menu_recovery") / "recovery_log.csv"
    entered_path = input(f"Recovery log [{default_path}]: ").strip().strip('"')
    return Path(entered_path) if entered_path else default_path


def view_recovery_log():
    log_path = choose_log()

    try:
        with log_path.open("r", encoding="utf-8", newline="") as log_file:
            reader = csv.DictReader(log_file)
            print("\nOffset (bytes) | Type | Status | Filename")
            for row in reader:
                filename = row["filename"] or "-"
                print(
                    f'{row["offset"]} | {row["type"].upper()} | '
                    f'{row["status"]} | {filename}'
                )
    except (OSError, UnicodeError, csv.Error, KeyError) as error:
        print(f"Could not read the recovery log: {error}")


def analyze_recovery_log():
    log_path = choose_log()
    try:
        from recoverit_analysis import create_charts

        create_charts(log_path)
    except ImportError as error:
        print(f"Chart dependencies are unavailable: {error}")
    except (OSError, ValueError, TypeError) as error:
        print(f"Could not analyze the recovery log: {error}")


def main():
    while True:
        print("\n=== RecoverIt | Disk Forensics ===")
        print("1. Recover files from a disk image")
        print("2. View recovery log")
        print("3. Exit")
        print("4. Analyze recovery log and generate charts")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            run_recovery()
        elif choice == "2":
            view_recovery_log()
        elif choice == "3":
            print("Exiting RecoverIt.")
            break
        elif choice == "4":
            analyze_recovery_log()
        else:
            print("Invalid option. Enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()