import socket, sys, os, zipfile, tempfile, tkinter as tk
from tkinter import filedialog

HOST = sys.argv[1]

RESET = "\033[0m"

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
GRAY = "\033[90m"

def receive_exact(sock, quantity):
    data = b""

    while len(data) < quantity:
        chunk = sock.recv(min(65536, quantity - len(data)))

        if not chunk:
            raise ConnectionError(f"{RED}Connection interrupted!")

        data += chunk

    return data


def select_destination():
    root = tk.Tk()
    root.withdraw()

    folder = filedialog.askdirectory(
        title="Select destination folder"
    )

    root.destroy()
    return folder


def main():
    destination = select_destination()

    if not destination:
        print(f"{RED}No destination selected.")
        return

    print(f"{GREEN}Connecting to {CYAN}{HOST}{GREEN}:{GRAY}5000{GREEN}...")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((HOST, 5000))

        filename_length = int.from_bytes(
            receive_exact(client, 4), "big"
        )

        filename = receive_exact(
            client, filename_length
        ).decode("utf-8")

        filename = os.path.basename(filename)

        file_size = int.from_bytes(
            receive_exact(client, 8), "big"
        )

        print(f"{GREEN}Receiving: {MAGENTA}{filename}")
        print(f"{GREEN}Size: {MAGENTA}{file_size}{GREEN} bytes")

        received = 0

        with tempfile.NamedTemporaryFile(
            mode="wb", suffix=".zip", dir=destination, delete=False
        ) as archive:
            zip_path = archive.name

            while received < file_size:
                chunk = client.recv(
                    min(65536, file_size - received)
                )

                if not chunk:
                    raise ConnectionError(f"{RED}Transfer interrupted!")

                archive.write(chunk)
                received += len(chunk)

    print(f"{GREEN}Download completed!")
    print(f"{GREEN}Extracting files...")

    try:
        folder_name = os.path.splitext(filename)[0]

        output_folder = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            folder_name
        )

        os.makedirs(output_folder, exist_ok=True)

        output_real = os.path.realpath(output_folder)

        with zipfile.ZipFile(zip_path, "r") as zipf:

            for member in zipf.infolist():
                path = os.path.realpath(
                    os.path.join(output_real, member.filename)
                )

                if os.path.commonpath(
                    [output_real, path]
                ) != output_real:
                    raise ValueError(f"{RED}Invalid ZIP file path!")

            zipf.extractall(output_real)

    finally:
        if os.path.exists(zip_path):
            os.remove(zip_path)

    print(f"{GREEN}Files extracted to: {CYAN}{output_folder}")
    print(f"{GREEN}Transfer completed!")


if __name__ == "__main__":
    main()