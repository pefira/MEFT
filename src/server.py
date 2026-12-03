import socket, sys, os, zipfile, tempfile, tkinter as tk, time
from tkinter import filedialog

RESET = "\033[0m"

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
GRAY = "\033[90m"

TYPE = int(sys.argv[1])

def selectFolder(typeTitle):
    root = tk.Tk()
    root.withdraw()

    folder = filedialog.askdirectory(
        title=typeTitle
    )

    root.destroy()
    return folder

def show_progress(received, total, started_at, width=35):
    if total > 0:
        fraction = min(received / total, 1.0)
        percentage = fraction * 100
    else:
        fraction = 1.0
        percentage = 100.0

    filled = int(width * fraction)
    bar = "█" * filled + "░" * (width - filled)

    elapsed = max(time.monotonic() - started_at, 0.001)
    speed = received / elapsed
    speed_text = (
        f"{speed / (1024 * 1024):.2f} MB/s"
        if speed >= 1024 * 1024
        else f"{speed / 1024:.1f} KB/s"
    )

    received_mb = received / (1024 * 1024)
    total_mb = total / (1024 * 1024)

    sys.stdout.write(
        f"\r{CYAN}[{bar}{CYAN}] "
        f"{percentage:6.2f}%  "
        f"{received_mb:.2f}/{total_mb:.2f} MB  "
        f"{speed_text}{RESET}"
    )
    sys.stdout.flush()

def main():
    if TYPE == 1:
        folder = selectFolder("Select mods folder")
    elif TYPE == 2:
        folder = selectFolder("Select resourcepack folder")
    elif TYPE == 3:
        folder = selectFolder("Select world folder")
    else:
        folder = selectFolder("Select mods folder")

    folderName = os.path.basename(os.path.normpath(folder))
    zipName = folderName + ".zip"

    with tempfile.TemporaryDirectory() as temp:
        zipPath = os.path.join(temp, zipName)

        print(f"{GREEN}Compacting zip...")

        with zipfile.ZipFile(
            zipPath, "w", zipfile.ZIP_DEFLATED
        ) as zipf:
            for root, directories, files in os.walk(folder):
                relative_path = os.path.relpath(root, folder)

                # Preserve empty directories
                if relative_path != "." and not files and not directories:
                    zipf.write(root, relative_path)

                for filename in files:
                    source = os.path.join(root, filename)

                    # Store files without the parent folder name
                    destination = os.path.relpath(source, folder)
                    zipf.write(source, destination)

        size = os.path.getsize(zipPath)
        size_mb = size / (1024 * 1024)
        bytesName = zipName.encode("utf-8")

        print(f"{GREEN}Compression complete: {size_mb:.2f} megabytes")
        print(f"{GREEN}Waiting the connection on port {CYAN}5000{GREEN}...")

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(("0.0.0.0", 5000))
            server.listen(1)

            conn, addr = server.accept()

            with conn:
                received = 0
                started_at = time.monotonic()

                print(f"{GREEN}Client connected: {CYAN}{addr}")

                conn.sendall(len(bytesName).to_bytes(4, "big"))
                conn.sendall(bytesName)
                conn.sendall(size.to_bytes(8, "big"))

                with open(zipPath, "rb") as fil:
                    while chunk := fil.read(65536):
                        conn.sendall(chunk)
                        received += len(chunk)
                        show_progress(received, size, started_at)

        print(f"{GREEN}Transfer complete!")

if __name__ == "__main__":
    main()