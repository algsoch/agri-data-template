#!/usr/bin/env python3
"""
Dataset Validation Script for Agriculture AI Project

This script validates image datasets according to rules defined in rules.yaml.
It checks:
- Allowed folders only
- Allowed image extensions
- Minimum resolution requirements
- File naming convention
- Duplicate images using SHA-256 hashing
- Image corruption
- File size limits

Usage:
    python validate.py
    python validate.py --rules rules.yaml
"""

import os
import sys
import hashlib
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple
import yaml
from PIL import Image


class DatasetValidator:
    """Validates agriculture dataset according to defined rules."""
    
    def __init__(self, rules_path: str = "rules.yaml"):
        """Initialize validator with rules from YAML file."""
        self.rules_path = rules_path
        self.rules = self._load_rules()
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.file_hashes: Dict[str, List[str]] = {}
        self.stats = {
            'total_files': 0,
            'valid_files': 0,
            'invalid_files': 0,
            'duplicates': 0
        }
    
    def _load_rules(self) -> Dict:
        """Load validation rules from YAML file."""
        try:
            with open(self.rules_path, 'r') as f:
                rules = yaml.safe_load(f)
            print(f"✓ Loaded validation rules from {self.rules_path}")
            return rules
        except FileNotFoundError:
            print(f"✗ Error: Rules file '{self.rules_path}' not found")
            sys.exit(1)
        except yaml.YAMLError as e:
            print(f"✗ Error parsing YAML file: {e}")
            sys.exit(1)
    
    def _get_file_hash(self, file_path: str) -> str:
        """Calculate SHA-256 hash of a file."""
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception as e:
            self.errors.append(f"Error hashing file {file_path}: {e}")
            return ""
    
    def _check_image_resolution(self, file_path: str) -> Tuple[bool, int, int]:
        """Check if image meets minimum resolution requirements."""
        try:
            with Image.open(file_path) as img:
                width, height = img.size
                min_width = self.rules['min_resolution']['width']
                min_height = self.rules['min_resolution']['height']
                
                if width < min_width or height < min_height:
                    return False, width, height
                return True, width, height
        except Exception as e:
            self.errors.append(f"Error reading image {file_path}: {e}")
            return False, 0, 0
    
    def _check_image_corruption(self, file_path: str) -> bool:
        """Check if image file is corrupted."""
        try:
            with Image.open(file_path) as img:
                img.verify()
            # Re-open for additional check
            with Image.open(file_path) as img:
                img.load()
            return True
        except Exception as e:
            self.errors.append(f"Corrupted image {file_path}: {e}")
            return False
    
    def _check_file_size(self, file_path: str) -> bool:
        """Check if file size is within limits."""
        max_size_mb = self.rules['validation_options']['max_file_size_mb']
        max_size_bytes = max_size_mb * 1024 * 1024
        
        try:
            file_size = os.path.getsize(file_path)
            if file_size > max_size_bytes:
                self.errors.append(
                    f"File too large: {file_path} "
                    f"({file_size / (1024*1024):.2f}MB > {max_size_mb}MB)"
                )
                return False
            return True
        except Exception as e:
            self.errors.append(f"Error checking file size {file_path}: {e}")
            return False
    
    def _validate_filename(self, filename: str) -> bool:
        """Validate filename against naming convention."""
        pattern = self.rules['naming_convention']['pattern']
        if not re.match(pattern, filename.lower()):
            self.errors.append(
                f"Invalid filename: {filename}\n"
                f"  Expected format: {self.rules['naming_convention']['description']}\n"
                f"  Example: {self._get_example_filename()}"
            )
            return False
        return True
    
    def _get_example_filename(self) -> str:
        """Generate example filename from rules."""
        parts = self.rules['naming_convention']['parts']
        examples = [part['example'] for part in parts]
        return f"{'_'.join(examples)}.jpg"
    
    def _validate_folder(self, folder_path: Path) -> bool:
        """Validate if folder is in allowed folders list."""
        folder_name = folder_path.name
        allowed = self.rules['allowed_folders']
        
        if folder_name not in allowed:
            self.errors.append(
                f"Unauthorized folder: {folder_name}\n"
                f"  Allowed folders: {', '.join(allowed)}"
            )
            return False
        return True
    
    def _validate_extension(self, file_path: Path) -> bool:
        """Validate file extension."""
        extension = file_path.suffix.lower().lstrip('.')
        allowed = self.rules['allowed_extensions']
        
        if extension not in allowed:
            self.errors.append(
                f"Invalid extension: {file_path}\n"
                f"  Allowed extensions: {', '.join(allowed)}"
            )
            return False
        return True
    
    def validate_file(self, file_path: Path) -> bool:
        """Validate a single file against all rules."""
        self.stats['total_files'] += 1
        file_valid = True
        
        # Check extension
        if not self._validate_extension(file_path):
            file_valid = False
        
        # Check filename convention
        if not self._validate_filename(file_path.name):
            file_valid = False
        
        # Check file size
        if not self._check_file_size(str(file_path)):
            file_valid = False
        
        # Check image corruption
        if self.rules['validation_options']['check_corruption']:
            if not self._check_image_corruption(str(file_path)):
                file_valid = False
                return file_valid  # Skip further checks if corrupted
        
        # Check resolution
        valid_res, width, height = self._check_image_resolution(str(file_path))
        if not valid_res:
            self.errors.append(
                f"Resolution too low: {file_path}\n"
                f"  Current: {width}x{height}, "
                f"  Required: {self.rules['min_resolution']['width']}x{self.rules['min_resolution']['height']}"
            )
            file_valid = False
        
        # Check for duplicates using hash
        if self.rules['duplicate_detection']['enabled']:
            file_hash = self._get_file_hash(str(file_path))
            if file_hash:
                if file_hash in self.file_hashes:
                    self.file_hashes[file_hash].append(str(file_path))
                    self.errors.append(
                        f"Duplicate image detected: {file_path}\n"
                        f"  Matches: {', '.join(self.file_hashes[file_hash][:-1])}"
                    )
                    self.stats['duplicates'] += 1
                    file_valid = False
                else:
                    self.file_hashes[file_hash] = [str(file_path)]
        
        if file_valid:
            self.stats['valid_files'] += 1
        else:
            self.stats['invalid_files'] += 1
        
        return file_valid
    
    def validate_dataset(self, root_path: str = ".") -> bool:
        """Validate entire dataset in the given root path."""
        root = Path(root_path)
        print(f"\n{'='*70}")
        print(f"Starting Dataset Validation")
        print(f"{'='*70}\n")
        
        # Get all allowed folders
        allowed_folders = self.rules['allowed_folders']
        
        # Check if allowed folders exist
        for folder in allowed_folders:
            folder_path = root / folder
            if not folder_path.exists():
                self.warnings.append(f"Allowed folder does not exist: {folder}")
        
        # Scan all image files
        for folder_name in allowed_folders:
            folder_path = root / folder_name
            
            if not folder_path.exists():
                continue
            
            print(f"Validating folder: {folder_name}/")
            
            # Get all image files in folder
            image_files = []
            for ext in self.rules['allowed_extensions']:
                image_files.extend(folder_path.glob(f"*.{ext}"))
                image_files.extend(folder_path.glob(f"*.{ext.upper()}"))
            
            if not image_files:
                print(f"  No images found in {folder_name}/")
                continue
            
            for file_path in image_files:
                self.validate_file(file_path)
        
        # Check for unauthorized files in root or other folders
        for item in root.iterdir():
            if item.is_file() and item.suffix.lower().lstrip('.') in self.rules['allowed_extensions']:
                self.errors.append(
                    f"Image file in unauthorized location: {item}\n"
                    f"  Images must be in one of: {', '.join(allowed_folders)}"
                )
                self.stats['total_files'] += 1
                self.stats['invalid_files'] += 1
            elif item.is_dir() and item.name not in allowed_folders and not item.name.startswith('.'):
                # Check if unauthorized folder contains images
                for ext in self.rules['allowed_extensions']:
                    unauthorized_images = list(item.glob(f"*.{ext}")) + list(item.glob(f"*.{ext.upper()}"))
                    if unauthorized_images:
                        self._validate_folder(item)
                        break
        
        return self._print_results()
    
    def _print_results(self) -> bool:
        """Print validation results and return success status."""
        print(f"\n{'='*70}")
        print(f"Validation Results")
        print(f"{'='*70}\n")
        
        # Print statistics
        print(f"Total files scanned: {self.stats['total_files']}")
        print(f"Valid files: {self.stats['valid_files']}")
        print(f"Invalid files: {self.stats['invalid_files']}")
        print(f"Duplicates found: {self.stats['duplicates']}")
        
        # Print warnings
        if self.warnings:
            print(f"\n⚠ Warnings ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        # Print errors
        if self.errors:
            print(f"\n✗ Errors ({len(self.errors)}):")
            for i, error in enumerate(self.errors, 1):
                print(f"\n{i}. {error}")
            print(f"\n{'='*70}")
            print(f"VALIDATION FAILED ❌")
            print(f"{'='*70}\n")
            return False
        else:
            print(f"\n{'='*70}")
            print(f"VALIDATION PASSED ✓")
            print(f"{'='*70}\n")
            return True


def main():
    """Main entry point for the validation script."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Validate agriculture dataset according to rules.yaml"
    )
    parser.add_argument(
        '--rules',
        default='rules.yaml',
        help='Path to rules.yaml file (default: rules.yaml)'
    )
    parser.add_argument(
        '--path',
        default='.',
        help='Path to dataset root directory (default: current directory)'
    )
    
    args = parser.parse_args()
    
    # Create validator and run validation
    validator = DatasetValidator(rules_path=args.rules)
    success = validator.validate_dataset(root_path=args.path)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
