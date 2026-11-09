import json
import os

def verify_dataset():
    print("Verifying Career Assessment System Dataset...")

    # Check job roles files
    technical_roles_file = 'data/job_roles/technical.json'
    non_technical_roles_file = 'data/job_roles/non_technical.json'

    if os.path.exists(technical_roles_file):
        with open(technical_roles_file, 'r') as f:
            tech_data = json.load(f)
            print(f"✓ Technical job roles file found: {len(tech_data['roles'])} roles")
    else:
        print("✗ Technical job roles file not found")

    if os.path.exists(non_technical_roles_file):
        with open(non_technical_roles_file, 'r') as f:
            non_tech_data = json.load(f)
            print(f"✓ Non-technical job roles file found: {len(non_tech_data['roles'])} roles")
    else:
        print("✗ Non-technical job roles file not found")

    # Check skills directory
    skills_dir = 'data/skills'
    if os.path.exists(skills_dir):
        skill_files = os.listdir(skills_dir)
        json_files = [f for f in skill_files if f.endswith('.json')]
        print(f"✓ Skills directory found: {len(json_files)} skill files")

        # Check a few sample skill files
        sample_files = json_files[:5]
        for file in sample_files:
            with open(os.path.join(skills_dir, file), 'r') as f:
                try:
                    skill_data = json.load(f)
                    skill_name = skill_data.get('skill', 'Unknown')
                    job_roles_count = len(skill_data.get('job_roles', []))
                    questions_count = sum(len(level) for level in skill_data.get('questions', {}).values())
                    print(f"  - {skill_name}: {job_roles_count} job roles, {questions_count} questions")
                except Exception as e:
                    print(f"  ✗ Error reading {file}: {e}")
    else:
        print("✗ Skills directory not found")

    # Check mapping file
    mapping_file = 'data/job_role_skills_mapping.json'
    if os.path.exists(mapping_file):
        with open(mapping_file, 'r') as f:
            mapping_data = json.load(f)
            job_roles_count = mapping_data.get('job_roles_count', 0)
            skills_count = mapping_data.get('skills_count', 0)
            mappings = mapping_data.get('job_role_skills_mapping', {})
            print(f"✓ Job role skills mapping file found: {job_roles_count} job roles, {skills_count} skills")
            print(f"  Mapping contains data for {len(mappings)} job roles")
    else:
        print("✗ Job role skills mapping file not found")

    print("\nDataset Verification Complete!")

if __name__ == "__main__":
    verify_dataset()