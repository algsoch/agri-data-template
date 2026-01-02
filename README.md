# Agriculture AI Dataset Repository 🌾

[![Dataset Validation](https://github.com/algsoch/agri-data-template/actions/workflows/validate-dataset.yml/badge.svg)](https://github.com/algsoch/agri-data-template/actions/workflows/validate-dataset.yml)

Production-ready dataset template repository for **Precision Agriculture Analytics Using Drone Imagery** project.

## 🎯 Project Overview

This repository is designed for collecting and validating drone-captured agricultural data for:
- **Pest Detection** 🐛
- **Nutrient Deficiency Analysis** 🌱
- **Yield Prediction** 📊

## 📁 Repository Structure

```
indian_agriculture/
├── pest_detection/          # Images for pest detection
├── nutrient_deficiency/     # Images for nutrient deficiency detection
├── yield_data/              # Images for yield prediction
├── drone_images/            # Raw drone-captured images
├── rules.yaml               # Validation rules configuration
├── validate.py              # Automatic validation script
├── .github/
│   └── workflows/
│       └── validate-dataset.yml  # GitHub Actions workflow
└── README.md
```

## 🔒 Data Validation Rules

### Allowed Folders
Only these folders are permitted for image storage:
- `pest_detection/`
- `nutrient_deficiency/`
- `yield_data/`
- `drone_images/`

### File Naming Convention

**Format:** `crop_location_member_source_date_type.extension`

**Example:** `wheat_field1_john_dji_20260103_rgb.jpg`

| Component | Description | Example |
|-----------|-------------|---------|
| `crop` | Crop type | `wheat`, `rice`, `corn` |
| `location` | Field/location identifier | `field1`, `plot2a` |
| `member` | Team member name | `john`, `sarah` |
| `source` | Drone/camera model | `dji`, `parrot`, `gopro` |
| `date` | Date in YYYYMMDD format | `20260103` |
| `type` | Image type | `rgb`, `ndvi`, `thermal` |
| `extension` | File extension | `jpg`, `jpeg`, `png` |

### Image Requirements

- ✅ **Allowed Extensions:** `.jpg`, `.jpeg`, `.png`
- ✅ **Minimum Resolution:** 512×512 pixels
- ✅ **Maximum File Size:** 50 MB
- ✅ **No Duplicates:** SHA-256 hash-based detection
- ✅ **No Corruption:** All images must be valid and readable

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/algsoch/agri-data-template.git
cd agri-data-template
```

### 2. Install Dependencies

```bash
pip install PyYAML Pillow
```

### 3. Add Your Images

Place your images in the appropriate folders following the naming convention:

```bash
# Example: Adding a pest detection image
cp my_image.jpg pest_detection/wheat_field1_john_dji_20260103_rgb.jpg
```

### 4. Validate Locally (Before Pushing)

```bash
python validate.py
```

Expected output:
```
======================================================================
Starting Dataset Validation
======================================================================

Validating folder: pest_detection/
Validating folder: nutrient_deficiency/
Validating folder: yield_data/
Validating folder: drone_images/

======================================================================
Validation Results
======================================================================

Total files scanned: 10
Valid files: 10
Invalid files: 0
Duplicates found: 0

======================================================================
VALIDATION PASSED ✓
======================================================================
```

### 5. Push to GitHub

```bash
git add .
git commit -m "Add dataset images"
git push origin main
```

## 🤖 Automated Validation

### GitHub Actions Workflow

Every push triggers automatic validation that checks:
- ✓ Files are in allowed folders only
- ✓ File extensions are valid (jpg, jpeg, png)
- ✓ Images meet minimum resolution (512×512)
- ✓ File names follow the naming convention
- ✓ No duplicate images exist
- ✓ Images are not corrupted
- ✓ File sizes are within limits

### Validation Status

- ✅ **Pass:** All checks succeeded, images are ready for use
- ❌ **Fail:** Validation errors detected, push is blocked

View validation results in the [Actions tab](https://github.com/algsoch/agri-data-template/actions).

## 📋 Validation Examples

### ✅ Valid Filenames

```
wheat_field1_john_dji_20260103_rgb.jpg
rice_plot2a_sarah_parrot_20260103_ndvi.png
corn_field3_mike_phantom_20260103_thermal.jpeg
```

### ❌ Invalid Filenames

```
image001.jpg                                    # Missing metadata
wheat_field1.jpg                                # Incomplete naming
Wheat_Field1_John_DJI_20260103_RGB.jpg         # Uppercase not allowed
wheat-field1-john-dji-20260103-rgb.jpg         # Wrong separator (use _)
wheat_field1_john_dji_2026-01-03_rgb.jpg       # Wrong date format
```

## 🛠️ Customization

### Modify Validation Rules

Edit `rules.yaml` to customize:

```yaml
# Change minimum resolution
min_resolution:
  width: 1024
  height: 1024

# Add more allowed folders
allowed_folders:
  - pest_detection
  - nutrient_deficiency
  - yield_data
  - drone_images
  - custom_folder  # Add your folder here

# Adjust file size limit
validation_options:
  max_file_size_mb: 100  # Increase to 100MB
```

## 📊 Validation Report

After each validation run, you can view detailed statistics:

```python
python validate.py
```

The script reports:
- Total files scanned
- Valid vs. invalid files
- Number of duplicates
- Specific errors for each invalid file
- Warnings for missing folders

## 🧪 Testing the Validation

### Test with sample files

```bash
# Create a test image with correct naming
convert -size 512x512 xc:green pest_detection/wheat_test_john_dji_20260103_rgb.jpg

# Run validation
python validate.py

# Should pass ✓
```

### Test with invalid files

```bash
# Invalid: wrong naming convention
cp image.jpg pest_detection/image.jpg

# Invalid: resolution too low
convert -size 100x100 xc:red pest_detection/wheat_test_john_dji_20260103_rgb.jpg

# Run validation
python validate.py

# Should fail ❌
```

## 👥 Team Collaboration

### Adding Team Members

To add collaborators:
1. Go to **Settings** → **Collaborators and teams**
2. Click **Add people**
3. Enter their GitHub username
4. Set permissions (recommended: **Write** access)

**Benefits:**
- ✅ Direct push access (no forking needed)
- ✅ Automatic validation on their pushes
- ✅ Can create branches and pull requests
- ✅ Better team coordination
- ✅ Shared repository management

### Before Pushing Images

1. **Check naming convention** - Use the format specified above
2. **Validate locally** - Run `python validate.py`
3. **Review errors** - Fix any validation issues
4. **Commit and push** - Only after local validation passes

### For Team Members

Each team member should:
- Use their name in the `member` field (lowercase, no spaces)
- Follow the same naming convention
- Validate before pushing
- Document the data collection details

## 🔍 Troubleshooting

### Common Issues

| Error | Solution |
|-------|----------|
| "Invalid filename" | Check naming convention format |
| "Resolution too low" | Ensure images are at least 512×512 |
| "Duplicate image detected" | Remove or rename duplicate files |
| "Unauthorized folder" | Move files to allowed folders |
| "Corrupted image" | Re-export or re-capture the image |

### Need Help?

1. Check the validation error message - it includes specific details
2. Review `rules.yaml` for current rules
3. Run `python validate.py` locally to test before pushing
4. Check GitHub Actions logs for detailed error traces

## 📝 Best Practices

1. **Always validate locally first** before pushing to GitHub
2. **Use descriptive identifiers** in filenames (clear crop types, locations)
3. **Maintain consistent naming** across the team
4. **Document special cases** in commit messages
5. **Review validation errors** immediately after failed pushes
6. **Keep images organized** in correct folders
7. **Avoid uploading duplicates** - check existing files first

## 📄 License

This dataset repository is for the Precision Agriculture Analytics project.

## 🤝 Contributing

Team members should:
1. Fork the repository (if external collaborators)
2. Create a feature branch for bulk additions
3. Validate locally before pushing
4. Submit pull requests for review
5. Address validation failures promptly

## 📧 Contact

For questions about the dataset structure or validation rules, contact the project team lead.

---

**Happy Data Collection! 🚜📸🌾**
