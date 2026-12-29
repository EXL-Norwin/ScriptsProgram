import os
import shutil
import time
from tqdm import tqdm

# Define the source and destination directories
source = r"\\bsw22-fs01.jbhome.com\share"
destination = r"E:\ShareDriveCopy"

# Create destination directory if it doesn't exist
if not os.path.exists(destination):
    os.makedirs(destination)

# Function to synchronize files based on modification timestamps
def sync_files(source_dir, dest_dir):
    total_files = 0
    total_folders = 0
    synced_files = 0
    scanned_files = 0
    scanned_folders = 0

    # Walk through the source directory
    for root, dirs, files in os.walk(source_dir):
        for dir_name in dirs:
            scanned_folders += 1
            total_folders += 1
            # Create the corresponding folder in the destination if it doesn't exist
            dest_folder = os.path.join(dest_dir, os.path.relpath(os.path.join(root, dir_name), source_dir))
            if not os.path.exists(dest_folder):
                os.makedirs(dest_folder)
        
        for file_name in tqdm(files, desc="Syncing files", unit="file"):
            scanned_files += 1
            total_files += 1

            # Get the source and destination file paths
            source_file = os.path.join(root, file_name)
            dest_file = os.path.join(dest_dir, os.path.relpath(source_file, source_dir))

            # Check if the file exists in the destination and if it needs to be updated
            if os.path.exists(dest_file):
                if os.path.getmtime(source_file) > os.path.getmtime(dest_file):
                    shutil.copy2(source_file, dest_file)  # Copy if the source is newer
                    synced_files += 1
            else:
                shutil.copy2(source_file, dest_file)  # Copy if the file doesn't exist
                synced_files += 1

    # Final summary
    print(f"\nSync complete!")
    print(f"Files scanned: {scanned_files}")
    print(f"Files synced: {synced_files}")
    print(f"Folders scanned: {scanned_folders}")

# Call the sync function
sync_files(source, destination)
