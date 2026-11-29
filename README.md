<h1 align="center">MEFT</h1>
<h3 align="center">Minecraft External Files Transferer</h3>

<p align="center">
  A lightweight Python tool designed to make Minecraft file transfers and installations easier.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Language-Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" />
  <img src="https://img.shields.io/badge/License-TBD-gray?style=for-the-badge" />
</p>

---

## About

**MEFT** (Minecraft External Files Transferer) is an independent tool developed in Python to simplify the process of transferring Minecraft files between computers and installing content into different Minecraft launcher profiles, mods, resourcepacks and worlds.

Whether you're transferring mods, resource packs, or entire worlds, MEFT aims to make the process easier and more convenient.

## Features

| Feature | Description |
|:--|:--|
| Network Transfer | Transfer files between computers using TCP connections. |
| Mod Installation | Install mods into Minecraft profiles. |
| Resource Packs | Transfer and install resource packs. |
| World Transfer | Move Minecraft worlds between installations. |
| Launcher Integration | Select profiles from supported launchers. |
| Automatic Setup | Automatically prepares destination directories. |
| Directory Preservation | Maintains folder structures during transfers. |

### Automatic Download Supported Launchers

- TLauncher
- Modrinth App
- CurseForge

## Requirements

- Windows 10 or later
- Python 3.10+ (for running the source code)
- A network connection (for remote transfers)

MEFT primarily uses Python's standard library, so no external dependencies are currently required.

## Installation

### Option 1 — Run from source

Clone the repository:

```bash
git clone https://github.com/pefira/MEFT.git
```

Navigate to the project directory:

```bash
cd MEFT/src
```

Run the application:

```powershell
.\MEFT.bat
```

### Option 2 — Standalone executable

Download the compressed package from the Releases page, extract its contents, and run MEFT.bat to launch the application.

## Network Transfer

MEFT uses TCP sockets to transfer files between computers.

Basic workflow:

1. Start the server on the source computer.
2. Start the client on the destination computer.
3. Provide the required connection information.
4. Wait for the transfer and extraction process to finish.

> **Note:** Both computers must be able to communicate over the network.

## Project Structure

```text
MEFT/
├── src
│   ├── client.py
│   ├── server.py
│   ├── download.py
│   ├── MEFT.py
│   ├── worlds
│   ├── resourcepacks
│   └── mods
├── LICENSE
├── .gitignore
├── README.md
├── MEFT.spec
├── requirements.txt
├── build/
└── dist/
```

*The directory structure may change as development progresses.*

## 🛠️ Built With

- [Python](https://www.python.org/) — Main programming language.
- [SQLite](https://www.sqlite.org/) — Database support.
- [TCP Sockets](https://docs.python.org/3/library/socket.html) — Network communication.
- [PyInstaller](https://pyinstaller.org/) — Executable packaging.

## ⚠️ Disclaimer

MEFT is an independent project. It is not affiliated with, endorsed by, or officially associated with Mojang Studios, Microsoft, Modrinth, CurseForge, or TLauncher.

Minecraft is a trademark of Mojang Studios.

## 👨‍💻 Author

**Developed by pefira**

---

<p align="center">
  <b>MEFT</b> · Minecraft External Files Transferer
  <br/>
  <sub>Making Minecraft file management easier, one transfer at a time.</sub>
</p>
