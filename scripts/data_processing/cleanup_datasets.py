import os
import json
import shutil

def identify_unwanted_datasets():
    """Identify unwanted or old datasets in the skills directory"""
    skills_dir = 'data/skills'

    if not os.path.exists(skills_dir):
        print("Skills directory not found")
        return []

    skill_files = [f for f in os.listdir(skills_dir) if f.endswith('.json')]
    print(f"Total skill files found: {len(skill_files)}")

    # According to documentation, there should be around 300 skills
    # Files beyond this count might include unwanted generated files
    unwanted_files = []

    for file in skill_files:
        file_path = os.path.join(skills_dir, file)
        file_size = os.path.getsize(file_path)

        # Files with 0KB size are definitely unwanted
        if file_size == 0:
            unwanted_files.append(file)
            continue

        # Check for unusual naming patterns that suggest generated files
        # These might include very long names with multiple underscores or special patterns
        name_without_extension = file.replace('.json', '')

        # Look for files with more than 10 underscores (likely generated)
        if name_without_extension.count('_') > 10:
            unwanted_files.append(file)
            continue

        # Look for files with very long names (over 50 characters)
        if len(name_without_extension) > 50:
            unwanted_files.append(file)
            continue

        # Look for files with specific patterns that indicate generated content
        suspicious_patterns = [
            'natural_language_processing_for_',
            'advanced_ci_cd_',
            'certified_business_intelligence_',
            'scikit_learn_',
            'deep_learning_'
        ]

        if any(pattern in name_without_extension for pattern in suspicious_patterns):
            # Check if it's a very long name with these patterns
            if len(name_without_extension) > 40:
                unwanted_files.append(file)

    print(f"Identified {len(unwanted_files)} potentially unwanted files")
    return unwanted_files

def backup_datasets():
    """Create a backup of the current datasets"""
    backup_dir = 'data_backup'
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)

    # Backup job roles
    if os.path.exists('data/job_roles'):
        shutil.copytree('data/job_roles', os.path.join(backup_dir, 'job_roles'), dirs_exist_ok=True)

    # Backup skills (only a sample to save space)
    skills_dir = 'data/skills'
    backup_skills_dir = os.path.join(backup_dir, 'skills')
    if not os.path.exists(backup_skills_dir):
        os.makedirs(backup_skills_dir)

    if os.path.exists(skills_dir):
        skill_files = [f for f in os.listdir(skills_dir) if f.endswith('.json')]
        # Backup only first 10 files as sample
        for file in skill_files[:10]:
            shutil.copy2(os.path.join(skills_dir, file), backup_skills_dir)

    print(f"Created backup in {backup_dir}")

def remove_unwanted_datasets(unwanted_files):
    """Remove identified unwanted datasets"""
    skills_dir = 'data/skills'
    removed_count = 0

    for file in unwanted_files:
        file_path = os.path.join(skills_dir, file)
        try:
            os.remove(file_path)
            removed_count += 1
            if removed_count % 10 == 0:  # Reduced frequency for better feedback
                print(f"Removed {removed_count} files...")
        except Exception as e:
            print(f"Error removing {file}: {e}")

    print(f"Removed {removed_count} unwanted files")
    return removed_count

def verify_remaining_datasets():
    """Verify that remaining datasets are valid"""
    skills_dir = 'data/skills'
    if not os.path.exists(skills_dir):
        print("Skills directory not found")
        return

    skill_files = [f for f in os.listdir(skills_dir) if f.endswith('.json')]
    print(f"Remaining skill files: {len(skill_files)}")

    # Check a sample of files for validity
    valid_files = 0
    sample_size = min(10, len(skill_files))

    for file in skill_files[:sample_size]:
        file_path = os.path.join(skills_dir, file)
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                # Check if required fields exist
                if 'skill' in data and 'job_roles' in data and 'questions' in data:
                    valid_files += 1
        except Exception as e:
            print(f"Invalid file {file}: {e}")

    print(f"Validated {valid_files}/{sample_size} sample files")

def main():
    print("Starting dataset cleanup process...")

    # Create backup first
    print("Creating backup...")
    backup_datasets()

    # Identify unwanted datasets
    print("Identifying unwanted datasets...")
    unwanted_files = identify_unwanted_datasets()

    if not unwanted_files:
        print("No unwanted datasets found. Exiting.")
        return

    # Show sample of files to be removed
    print("Sample of files to be removed:")
    for file in unwanted_files[:10]:
        print(f"  - {file}")

    # Automatically proceed with cleanup (no user input required)
    print(f"\nAutomatically removing {len(unwanted_files)} unwanted files...")

    # Remove unwanted datasets
    print("Removing unwanted datasets...")
    removed_count = remove_unwanted_datasets(unwanted_files)

    # Verify remaining datasets
    print("Verifying remaining datasets...")
    verify_remaining_datasets()

    print(f"\nCleanup complete! Removed {removed_count} unwanted files.")

if __name__ == "__main__":
    main()