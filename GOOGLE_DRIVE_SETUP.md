# Google Drive Update System Setup

## Overview
NovaSignal Desktop uses Google Drive to distribute updates. This allows you to:
- Host updates for free using your Google Drive
- Automatically update the application when you make changes
- Provide a reliable download source for users

## Step-by-Step Setup

### 1. Initial Setup

1. **Create a Google Drive folder** for NovaSignal updates:
   ```
   Google Drive/
   └── NovaSignal-Updates/
       ├── versions/
       └── packages/
   ```

2. **Build your first package**:
   ```cmd
   build_installer.bat
   ```

### 2. Upload Files to Google Drive

1. **Upload the package**:
   - Go to your `NovaSignal-Updates/packages/` folder
   - Upload `NovaSignal-Desktop-v1.0.0.zip`

2. **Upload the version file**:
   - Go to your `NovaSignal-Updates/versions/` folder
   - Upload `version.json`

### 3. Get Google Drive File IDs

For each file you uploaded:

1. **Right-click the file** → **Get link**
2. **Copy the sharing link**. It looks like:
   ```
   https://drive.google.com/file/d/1BxA2Yc3D4E5F6G7H8I9J0K1L2M3N4O5P/view?usp=sharing
   ```
3. **Extract the file ID** (the part between `/d/` and `/view`):
   ```
   1BxA2Yc3D4E5F6G7H8I9J0K1L2M3N4O5P
   ```

### 4. Update Configuration

Edit `version.json` with your Google Drive file IDs:

```json
{
  "version": "1.0.0",
  "build": "20250916.001",
  "updateUrl": "https://drive.google.com/uc?export=download&id=YOUR_PACKAGE_FILE_ID",
  "versionCheckUrl": "https://drive.google.com/uc?export=download&id=YOUR_VERSION_FILE_ID",
  "releaseNotes": "Initial release with ChartNova integration",
  "minimumVersion": "1.0.0"
}
```

Replace:
- `YOUR_PACKAGE_FILE_ID` with the ID of your zip package
- `YOUR_VERSION_FILE_ID` with the ID of your version.json file

### 5. Make Files Public

For each file in Google Drive:
1. **Right-click** → **Share**
2. **Change access**: "Anyone with the link can view"
3. **Copy link** (you already did this above)

### 6. Re-upload Updated Version File

After updating `version.json` with the correct file IDs:
1. **Upload the updated `version.json`** to replace the old one
2. **Get the new file ID** if it changed
3. **Update your local `version.json`** if needed

## Publishing Updates

When you want to release a new version:

### 1. Update Version Information
Edit `version.json`:
```json
{
  "version": "1.1.0",
  "build": "20250920.001",
  "releaseNotes": "Added new features and bug fixes",
  ...
}
```

### 2. Build New Package
```cmd
build_installer.bat
```

### 3. Upload to Google Drive
1. Upload new package zip to `packages/` folder
2. Get the new file ID
3. Update `version.json` with new package file ID
4. Upload updated `version.json` to `versions/` folder

### 4. Test the Update
1. Run an older version of NovaSignal.exe
2. Check if it detects the update
3. Test the download and installation

## File Structure Example

Your Google Drive should look like:
```
NovaSignal-Updates/
├── packages/
│   ├── NovaSignal-Desktop-v1.0.0.zip
│   ├── NovaSignal-Desktop-v1.1.0.zip
│   └── NovaSignal-Desktop-v1.2.0.zip
└── versions/
    └── version.json (always the latest)
```

## Troubleshooting

### Downloads Fail
- **Check file permissions**: Ensure files are shared publicly
- **Verify file IDs**: Make sure IDs in version.json match actual files
- **Test direct links**: Try opening the direct download URLs in browser

### Updates Not Detected
- **Check version format**: Use semantic versioning (e.g., "1.0.0")
- **Verify version.json**: Ensure it's valid JSON and publicly accessible
- **Clear cache**: Delete local version.json and let app download fresh copy

### Large Files
Google Drive has daily download limits for large files:
- **Keep packages under 100MB** when possible
- **Consider file compression** for larger packages
- **Use multiple mirrors** for high-traffic scenarios

## Security Notes

- **Never include API keys** in the public package
- **Use .env.local** for sensitive configuration
- **Monitor download analytics** to detect unusual activity
- **Consider access restrictions** for beta versions

## Automation (Optional)

You can automate the upload process using Google Drive API:

1. **Create a service account** in Google Cloud Console
2. **Share your update folder** with the service account
3. **Use Google Drive API** to upload files programmatically
4. **Update version.json** automatically after successful upload

This allows you to run `build_installer.bat` and have it automatically upload to Google Drive without manual steps.