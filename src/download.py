import os, sys, shutil, tkinter as tk, re, sqlite3, uuid, time
from tkinter import filedialog

# Pasta onde ficam o MEFT.exe ou os arquivos .py.
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

RESET = "\033[0m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
GRAY = "\033[90m"

# TYPE recebido pelo MEFT.bat:
# 1 = mods, 2 = resourcepacks, 3 = worlds, 4 = todos.
CATEGORIES = {
    "1": ("mods", "mods", "Mods"),
    "2": ("resourcepack", "resourcepacks", "Resourcepacks"),
    "3": ("worlds", "saves", "Worlds"),
}

def select_folder(title, initial_dir=None):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    folder = filedialog.askdirectory(
        title=title,
        initialdir=initial_dir if initial_dir and os.path.isdir(initial_dir) else None
    )
    root.destroy()
    return folder


def list_subfolders(parent):
    if not os.path.isdir(parent):
        return []
    return sorted(
        name for name in os.listdir(parent)
        if os.path.isdir(os.path.join(parent, name))
    )


def choose_from_list(title, items):
    print(f"\n{CYAN}{title}{RESET}")
    for index, item in enumerate(items, start=1):
        print(f"  {MAGENTA}{index}{RESET}. {item}")
    while True:
        choice = input(f"{CYAN}>> {RESET}").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(items):
            return items[int(choice) - 1]
        print(f"{RED}Invalid option.{RESET}")


def wait_for_new_profile(app_name, profiles_dir):
    print(f"\n{YELLOW}To create a new profile, open {app_name} and create it there first.")
    print(f"Then return here and press ENTER to refresh the profile list.")
    input(f"{CYAN}>> {RESET}")

    profiles = list_subfolders(profiles_dir)
    if not profiles:
        print(f"{RED}No profiles were found in:{RESET} {profiles_dir}")
        return None
    return choose_profile(app_name, profiles_dir, profiles)


def choose_profile(app_name, profiles_dir, profiles):
    while True:
        print(f"\n{CYAN}{app_name} profiles{RESET}")
        for index, name in enumerate(profiles, start=1):
            print(f"  {MAGENTA}{index}{RESET}. {name}")
        print(f"  {MAGENTA}N{RESET}. Create a new profile")
        print(f"  {MAGENTA}R{RESET}. Refresh list")

        choice = input(f"{CYAN}>> {RESET}").strip()

        if choice.lower() == "n":
            return wait_for_new_profile(app_name, profiles_dir)
        if choice.lower() == "r":
            profiles = list_subfolders(profiles_dir)
            if not profiles:
                print(f"{YELLOW}No profiles found yet.{RESET}")
            continue
        if choice.isdigit() and 1 <= int(choice) <= len(profiles):
            return os.path.join(profiles_dir, profiles[int(choice) - 1])

        print(f"{RED}Invalid option.{RESET}")


def choose_tlauncher_directory():
    minecraft_dir = os.path.join(os.environ.get("APPDATA", ""), ".minecraft")

    if not os.path.isdir(minecraft_dir):
        print(f"{YELLOW}The default .minecraft folder was not found.{RESET}")
        minecraft_dir = select_folder("Select your TLauncher .minecraft folder")
        if not minecraft_dir:
            return None

    versions_dir = os.path.join(minecraft_dir, "versions")

    if not os.path.isdir(versions_dir):
        print(f"{RED}The 'versions' folder was not found:{RESET} {versions_dir}")
        print(f"{YELLOW}Open TLauncher and install/create a game version first.{RESET}")
        return None

    print(
        f"\n{YELLOW}Reminder: if the version you need is not listed, "
        f"create/install it in TLauncher first, then return here.{RESET}"
    )

    while True:
        versions = list_subfolders(versions_dir)
        if not versions:
            print(f"{RED}No versions were found. Create one in TLauncher first.{RESET}")
            input("Press ENTER to check again, or CTRL+C to cancel...")
            continue

        print(f"\n{CYAN}TLauncher versions{RESET}")
        for index, name in enumerate(versions, start=1):
            print(f"  {MAGENTA}{index}{RESET}. {name}")
        print(f"  {MAGENTA}R{RESET}. Refresh versions")

        choice = input(f"{CYAN}>> {RESET}").strip()
        if choice.lower() == "r":
            continue
        if choice.isdigit() and 1 <= int(choice) <= len(versions):
            selected = versions[int(choice) - 1]
            return os.path.join(versions_dir, selected)

        print(f"{RED}Invalid option.{RESET}")

def choose_curseforge_directory():
    userprofile = os.environ.get("USERPROFILE", os.path.expanduser("~"))
    instances_dir = os.path.join(
        userprofile, "curseforge", "minecraft", "Instances"
    )

    if not os.path.isdir(instances_dir):
        print(f"{YELLOW}The default CurseForge Instances folder was not found.")
        print("If you changed the Minecraft modding folder in CurseForge,")
        print("select the 'Instances' folder inside that custom location.")
        instances_dir = select_folder("Select the CurseForge 'Instances' folder")
        if not instances_dir:
            return None

    profiles = list_subfolders(instances_dir)
    if not profiles:
        return wait_for_new_profile("CurseForge", instances_dir)

    return choose_profile("CurseForge", instances_dir, profiles)

def create_modrinth_profile(
    name,
    game_version,
    loader="fabric",
    loader_version="0.20.1",
    db_path=None
):
    if db_path is None:
        db_path = os.path.join(
            os.environ["APPDATA"],
            "ModrinthApp",
            "app.db"
        )

    if not os.path.isfile(db_path):
        raise FileNotFoundError("Modrinth app.db not found!")

    name = name.strip()

    if not name:
        raise ValueError("Profile name cannot be empty.")

    if loader not in ("vanilla", "fabric", "forge", "neoforge", "quilt"):
        raise ValueError("Unsupported loader.")

    if loader == "vanilla":
        loader_version = None
    elif not loader_version:
        raise ValueError("Loader version is required.")

    # Sanitize folder name
    folder_name = re.sub(r'[<>:"/\\|?*]', "_", name).strip(" .")

    if not folder_name:
        raise ValueError("Invalid profile name.")

    connection = sqlite3.connect(db_path, timeout=10)
    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        # Find an existing unmanaged instance to use as template
        template = connection.execute("""
            SELECT i.*
            FROM instances i
            JOIN instance_links l
                ON l.instance_id = i.id
            WHERE l.link_kind = 'unmanaged'
            LIMIT 1
        """).fetchone()

        if template is None:
            raise RuntimeError("No unmanaged profile template found.")

        # Get Modrinth installation directory
        settings = connection.execute("""
            SELECT custom_dir
            FROM settings
            WHERE id = 0
        """).fetchone()

        app_dir = (
            settings["custom_dir"]
            if settings and settings["custom_dir"]
            else os.path.dirname(db_path)
        )

        profiles_dir = os.path.join(app_dir, "profiles")
        os.makedirs(profiles_dir, exist_ok=True)

        # Avoid duplicate profile paths
        final_name = folder_name
        counter = 1

        while os.path.exists(os.path.join(profiles_dir, final_name)):
            counter += 1
            final_name = f"{folder_name} ({counter})"

        profile_path = os.path.join(profiles_dir, final_name)

        # Generate identifiers
        instance_id = f"local:{uuid.uuid4()}"
        content_set_id = f"content-set:{uuid.uuid4()}"

        timestamp = int(time.time())

        # Backup database
        backup_path = db_path + f".backup_{timestamp}"

        backup = sqlite3.connect(backup_path)
        connection.backup(backup)
        backup.close()

        os.makedirs(profile_path)

        # Required game directories
        for directory in ("mods", "resourcepacks", "saves"):
            os.makedirs(
                os.path.join(profile_path, directory),
                exist_ok=True
            )

        with connection:
            # Create instance
            connection.execute("""
                INSERT INTO instances (
                    id,
                    path,
                    applied_content_set_id,
                    install_stage,
                    launcher_feature_version,
                    update_channel,
                    name,
                    icon_path,
                    created,
                    modified,
                    last_played,
                    submitted_time_played,
                    recent_time_played
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                instance_id,
                final_name,
                content_set_id,
                template["install_stage"],
                template["launcher_feature_version"],
                "release",
                name,
                None,
                timestamp,
                timestamp,
                None,
                0,
                0
            ))

            # Create content set
            connection.execute("""
                INSERT INTO instance_content_sets (
                    id,
                    instance_id,
                    name,
                    source_kind,
                    status,
                    game_version,
                    protocol_version,
                    loader,
                    loader_version,
                    created,
                    modified
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                content_set_id,
                instance_id,
                "Default",
                "local",
                "available",
                game_version,
                None,
                loader,
                loader_version,
                timestamp,
                timestamp
            ))

            # Register as unmanaged
            connection.execute("""
                INSERT INTO instance_links (
                    instance_id,
                    link_kind,
                    shared_instance_restored_from_remote
                )
                VALUES (?, 'unmanaged', 0)
            """, (instance_id,))

            # Copy icon configuration from template
            icon = connection.execute("""
                SELECT background, symbol
                FROM instance_icon_configs
                WHERE instance_id = ?
            """, (template["id"],)).fetchone()

            if icon:
                connection.execute("""
                    INSERT INTO instance_icon_configs
                    (instance_id, background, symbol)
                    VALUES (?, ?, ?)
                """, (
                    instance_id,
                    icon["background"],
                    icon["symbol"]
                ))

            # Copy launch overrides from template
            overrides = connection.execute("""
                SELECT overrides
                FROM instance_launch_overrides
                WHERE instance_id = ?
            """, (template["id"],)).fetchone()

            if overrides:
                connection.execute("""
                    INSERT INTO instance_launch_overrides
                    (instance_id, overrides)
                    VALUES (?, ?)
                """, (
                    instance_id,
                    overrides["overrides"]
                ))

            # Apply default synchronization preferences
            connection.execute("""
                INSERT INTO instance_sync_preferences (
                    instance_id,
                    feature,
                    enabled
                )
                SELECT ?, feature, new_instance_default
                FROM sync_feature_settings
            """, (instance_id,))

            # Update onboarding status
            connection.execute("""
                UPDATE onboarding_checklist
                SET has_created_instance = 1
                WHERE id = 0
            """)

        print(f"Profile created: {name}")
        print(f"Directory: {profile_path}")
        print(f"Backup: {backup_path}")

        return profile_path

    except Exception:
        if "profile_path" in locals() and os.path.isdir(profile_path):
            shutil.rmtree(profile_path, ignore_errors=True)

        raise

    finally:
        connection.close()


def choose_modrinth_directory():
    import sqlite3

    appdata = os.environ.get("APPDATA", "")
    db_path = os.path.join(appdata, "ModrinthApp", "app.db")

    if not os.path.isfile(db_path):
        print(f"{RED}Modrinth database not found!{RESET}")
        return None

    # Find the actual Modrinth directory
    try:
        connection = sqlite3.connect(db_path)

        result = connection.execute("""
            SELECT custom_dir
            FROM settings
            WHERE id = 0
        """).fetchone()

        connection.close()

        app_dir = result[0] if result and result[0] else os.path.dirname(db_path)

    except sqlite3.Error as error:
        print(f"{RED}Database error: {error}{RESET}")
        return None

    profiles_dir = os.path.join(app_dir, "profiles")

    os.makedirs(profiles_dir, exist_ok=True)

    while True:
        profiles = sorted(
            folder for folder in os.listdir(profiles_dir)
            if os.path.isdir(os.path.join(profiles_dir, folder))
        )

        print(f"\n{CYAN}Modrinth profiles:{RESET}")

        for index, profile in enumerate(profiles, start=1):
            print(f"  {MAGENTA}{index}{RESET}. {profile}")

        print(f"  {MAGENTA}N{RESET}. Create new profile")
        print(f"  {MAGENTA}R{RESET}. Refresh profiles")

        choice = input(f"{CYAN}>> {RESET}").strip()

        # Create new profile
        if choice.lower() == "n":

            print(f"\n{CYAN}Create Modrinth profile{RESET}")

            name = input(f"{CYAN}Profile name: {MAGENTA}").strip()

            if not name:
                print(f"{RED}Profile name cannot be empty!{RESET}")
                continue

            game_version = input(
                f"{CYAN}Minecraft version: {MAGENTA}"
            ).strip()

            if not game_version:
                print(f"{RED}Minecraft version cannot be empty!{RESET}")
                continue

            print(f"\n{CYAN}Choose loader:{RESET}")
            print(f"  {MAGENTA}1{RESET}. Vanilla")
            print(f"  {MAGENTA}2{RESET}. Fabric")
            print(f"  {MAGENTA}3{RESET}. Forge")
            print(f"  {MAGENTA}4{RESET}. NeoForge")
            print(f"  {MAGENTA}5{RESET}. Quilt")

            loaders = {
                "1": "vanilla",
                "2": "fabric",
                "3": "forge",
                "4": "neoforge",
                "5": "quilt"
            }

            loader_choice = input(f"{CYAN}>> {RESET}").strip()

            if loader_choice not in loaders:
                print(f"{RED}Invalid loader!{RESET}")
                continue

            loader = loaders[loader_choice]

            loader_version = None

            if loader != "vanilla":
                loader_version = input(
                    f"{CYAN}{loader.capitalize()} version: {MAGENTA}"
                ).strip()

                if not loader_version:
                    print(f"{RED}Loader version cannot be empty!{RESET}")
                    continue

            try:
                profile_path = create_modrinth_profile(
                    name=name,
                    game_version=game_version,
                    loader=loader,
                    loader_version=loader_version,
                    db_path=db_path
                )

                print(f"\n{GREEN}Profile created successfully!{RESET}")

                return profile_path

            except Exception as error:
                print(f"\n{RED}Could not create profile:{RESET}")
                print(f"{RED}{error}{RESET}")
                return None

        # Refresh list
        elif choice.lower() == "r":
            continue

        # Select existing profile
        elif choice.isdigit() and 1 <= int(choice) <= len(profiles):
            selected = profiles[int(choice) - 1]

            return os.path.join(profiles_dir, selected)

        else:
            print(f"{RED}Invalid option!{RESET}")

def choose_automatic_destination():
    print(f"\n{CYAN}Choose your Minecraft launcher:{RESET}")
    print(f"  {MAGENTA}1{RESET}. TLauncher")
    print(f"  {MAGENTA}2{RESET}. Modrinth")
    print(f"  {MAGENTA}3{RESET}. CurseForge")

    while True:
        choice = input(f"{CYAN}>> {RESET}").strip()
        if choice == "1":
            return choose_tlauncher_directory()
        if choice == "2":
            return choose_modrinth_directory()
        if choice == "3":
            return choose_curseforge_directory()
        print(f"{RED}Invalid option.{RESET}")

def get_categories():
    if TYPE == "4":
        return list(CATEGORIES.values())
    return [CATEGORIES[TYPE]]


def copy_category(source_name, destination_name, display_name, destination_root):
    source_dir = os.path.join(APP_DIR, source_name)

    if not os.path.isdir(source_dir):
        print(f"{YELLOW}Skipping {display_name}: source folder not found ({source_dir}).{RESET}")
        return

    files_to_copy = []
    for current_root, _, filenames in os.walk(source_dir):
        for filename in filenames:
            source_path = os.path.join(current_root, filename)
            relative_path = os.path.relpath(source_path, source_dir)
            files_to_copy.append((source_path, relative_path))

    if not files_to_copy:
        print(f"{YELLOW}Skipping {display_name}: source folder is empty.{RESET}")
        return

    target_dir = os.path.join(destination_root, destination_name)
    os.makedirs(target_dir, exist_ok=True)

    total = len(files_to_copy)
    print(f"\n{CYAN}Installing {display_name} ({total} files)...{RESET}")

    for index, (source_path, relative_path) in enumerate(files_to_copy, start=1):
        target_path = os.path.join(target_dir, relative_path)
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        shutil.copy2(source_path, target_path)
        print(
            f"{GREEN}Copied:{RESET} {relative_path} "
            f"{GRAY}({index}/{total}){RESET}"
        )

    print(f"{GREEN}{display_name} installed in: {target_dir}{RESET}")


def main():
    if len(sys.argv) < 2:
        print(f"{RED}Missing TYPE argument. Use 1, 2, 3 or 4.{RESET}")
        return

    global TYPE
    TYPE = str(sys.argv[1]).strip()

    if TYPE not in ("1", "2", "3", "4"):
        print(f"{RED}Invalid TYPE. Use 1, 2, 3 or 4.{RESET}")
        return

    categories = get_categories()

    print(f"{CYAN}Install manually or automatically {GRAY}(1/2){CYAN}?{RESET}")
    option = input(f"{MAGENTA}>> {RESET}").strip()

    if option == "1":
        for source_name, destination_name, display_name in categories:
            destination = select_folder(
                f"Select the Minecraft destination for {display_name}"
            )
            if not destination:
                print(f"{YELLOW}Selection cancelled. Skipping {display_name}.{RESET}")
                continue
            copy_category(
                source_name, destination_name, display_name, destination
            )

    elif option == "2":
        destination = choose_automatic_destination()
        if not destination:
            print(f"{RED}No destination selected. Installation cancelled.{RESET}")
            return

        # Modrinth/CurseForge profiles normally use the profile folder itself
        # as the Minecraft game directory. TLauncher uses the selected version.
        for source_name, destination_name, display_name in categories:
            copy_category(
                source_name, destination_name, display_name, destination
            )

    else:
        print(f"{RED}Invalid option.{RESET}")
        return

    print(f"\n{GREEN}Installation process completed.{RESET}")

if __name__ == "__main__":
    main()