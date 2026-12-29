# Define source (network share) and destination (local directory)
$source = "\\bsw22-fs01.jbhome.com\share"
$destination = "E:\ShareDriveCopy"

# Initialize counters
$totalFiles = (Get-ChildItem -Recurse -Force $source).Count
$scannedFiles = 0
$syncedFiles = 0
$foldersScanned = 0
$filesNeedingSync = 0

# Create a WPF window for dynamic status updates
Add-Type -AssemblyName PresentationFramework

$SyncWindow = New-Object system.windows.window
$SyncWindow.Title = "Sync Status"
$SyncWindow.Width = 300
$SyncWindow.Height = 200
$SyncWindow.Topmost = $true

$TextBlock = New-Object system.windows.controls.textblock
$TextBlock.FontSize = 14
$TextBlock.TextAlignment = 'Center'
$TextBlock.Margin = '10,10,10,10'
$SyncWindow.Content = $TextBlock

$SyncWindow.Show()

# Function to sync folders, files, and their permissions (ACLs)
function Sync-Folders {
    param (
        [string]$sourcePath,
        [string]$destPath
    )

    # Scan for directories and files (including hidden)
    Get-ChildItem -Path $sourcePath -Recurse -Force | ForEach-Object {
        $item = $_
        $scannedFiles++

        # Check if it's a directory or file
        if ($item.PSIsContainer) {
            # Handle directories
            $foldersScanned++
            $relativePath = $item.FullName.Substring($sourcePath.Length)
            $destDir = Join-Path $destPath $relativePath
            if (-not (Test-Path $destDir)) {
                New-Item -Path $destDir -ItemType Directory
            }

            # Copy permissions (ACLs) from source to destination directory
            $sourceAcl = Get-Acl $item.FullName
            Set-Acl -Path $destDir -AclObject $sourceAcl
        } else {
            # Handle files
            $relativeFile = $item.FullName.Substring($sourcePath.Length)
            $destFile = Join-Path $destPath $relativeFile

            # Sync if the file doesn't exist or is older
            if (-not (Test-Path $destFile) -or ((Get-Item $item.FullName).LastWriteTime -gt (Get-Item $destFile).LastWriteTime)) {
                Copy-Item $item.FullName -Destination $destFile -Force
                $syncedFiles++
                $filesNeedingSync++

                # Copy permissions (ACLs) from source to destination file
                $sourceAcl = Get-Acl $item.FullName
                Set-Acl -Path $destFile -AclObject $sourceAcl
            }
        }

        # Calculate progress percentage
        $progressPercentage = [math]::Round(($scannedFiles / $totalFiles) * 100, 2)

        # Update the popup window dynamically
        $TextBlock.Text = "Sync in progress..." + "n" +
                          "Files Scanned: $scannedFilesn" +
                          "Files Needing Synced: $filesNeedingSyncn" +
                          "Files Synced: $syncedFilesn" +
                          "Folders Scanned: $foldersScannedn" +
                          "Progress: $progressPercentage%"
                          
        [System.Windows.Forms.Application]::DoEvents() # Allow the UI to update

        # Display current status in the console
        Clear-Host
        Write-Host "Current file: $($item.FullName)"
        Write-Host "<====$progressPercentage%====>"
        Write-Host "Files Scanned: $scannedFiles"
        Write-Host "Files Needing Synced: $filesNeedingSync"
        Write-Host "Files Synced: $syncedFiles"
        Write-Host "Folders Scanned: $foldersScanned"
    }
}

# Start the sync process, including permissions (ACLs)
Sync-Folders -sourcePath $source -destPath $destination

# Final sync status
$TextBlock.Text = "Sync completed!" + "n" +
                  "Files Scanned: $scannedFilesn" +
                  "Files Synced: $syncedFilesn" +
                  "Folders Scanned: $foldersScanned"