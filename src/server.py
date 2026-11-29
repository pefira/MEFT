import socket, sys, os, zipfile, tempfile, tkinter as tk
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
        bytesName = zipName.encode("utf-8")

        print(f"{GREEN}Compression complete: {size} bytes")
        print(f"{GREEN}Waiting the connection on port {CYAN}5000{GREEN}...")

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(("0.0.0.0", 5000))
            server.listen(1)

            conn, addr = server.accept()

            with conn:
                print(f"{GREEN}Client connected: {CYAN}{addr}")

                conn.sendall(len(bytesName).to_bytes(4, "big"))
                conn.sendall(bytesName)
                conn.sendall(size.to_bytes(8, "big"))

                with open(zipPath, "rb") as fil:
                    while chunk := fil.read(65536):
                        conn.sendall(chunk)

        print(f"{GREEN}Transfer complete!")

if __name__ == "__main__":
    main()