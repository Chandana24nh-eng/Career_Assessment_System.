import json
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
import os

def load_data():
    """Load job roles and skills data"""
    # Load job role skills mapping
    with open('data/job_role_skills_mapping.json', 'r') as f:
        mapping_data = json.load(f)

    job_role_skills = mapping_data['job_role_skills_mapping']

    # Load skills data to get descriptions
    skills_data = {}
    skills_dir = 'data/skills'
    for filename in os.listdir(skills_dir):
        if filename.endswith('.json'):
            with open(os.path.join(skills_dir, filename), 'r') as f:
                skill_info = json.load(f)
                skill_name = skill_info['skill']
                skills_data[skill_name] = {
                    'description': skill_info.get('description', ''),
                    'job_roles': skill_info.get('job_roles', [])
                }

    return job_role_skills, skills_data

def create_job_role_skill_matrix(job_role_skills):
    """Create a matrix of job roles and their required skills"""
    # Get all unique job roles and skills
    all_job_roles = list(job_role_skills.keys())
    all_skills = set()
    for skills in job_role_skills.values():
        all_skills.update(skills)
    all_skills = list(all_skills)

    # Create binary matrix (job roles x skills)
    matrix = np.zeros((len(all_job_roles), len(all_skills)))

    for i, job_role in enumerate(all_job_roles):
        for skill in job_role_skills[job_role]:
            if skill in all_skills:
                j = all_skills.index(skill)
                matrix[i, j] = 1

    # Create DataFrame
    df = pd.DataFrame(matrix, columns=all_skills, index=all_job_roles)
    return df, all_job_roles, all_skills

def create_skill_recommendation_dataset(job_role_skills, skills_data):
    """Create dataset for skill recommendation model"""
    data = []

    for job_role, skills in job_role_skills.items():
        # For each job role, create a record with all its skills
        record = {
            'job_role': job_role,
            'skills': '|'.join(skills),  # Join skills with separator
            'skills_count': len(skills)
        }

        # Add skill descriptions as features
        descriptions = []
        for skill in skills:
            if skill in skills_data:
                descriptions.append(skills_data[skill]['description'])

        record['skill_descriptions'] = ' '.join(descriptions)
        data.append(record)

    return pd.DataFrame(data)

def create_user_proficiency_dataset(job_role_skills):
    """Create synthetic user proficiency dataset for training"""
    data = []

    # Generate synthetic user data
    np.random.seed(42)  # For reproducibility

    for job_role, required_skills in job_role_skills.items():
        # Generate 50 synthetic users for each job role
        for user_id in range(50):
            user_record = {
                'user_id': f"user_{user_id}_{job_role.replace(' ', '_')}",
                'target_job_role': job_role
            }

            # For each required skill, generate a proficiency score (0-100)
            for skill in required_skills:
                proficiency = np.random.normal(70, 15)  # Mean 70, std 15
                proficiency = max(0, min(100, proficiency))  # Clamp between 0-100
                user_record[f"skill_{skill.replace(' ', '_')}"] = proficiency

            # Add some additional skills not required (noise)
            all_skills = set()
            for skills in job_role_skills.values():
                all_skills.update(skills)

            additional_skills = np.random.choice(list(all_skills),
                                               size=min(10, len(all_skills) - len(required_skills)),
                                               replace=False)

            for skill in additional_skills:
                if skill not in required_skills:
                    proficiency = np.random.normal(30, 15)  # Lower proficiency for non-required skills
                    proficiency = max(0, min(100, proficiency))
                    user_record[f"skill_{skill.replace(' ', '_')}"] = proficiency

            data.append(user_record)

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Fill NaN values with 0 (skills not present for user)
    df = df.fillna(0)

    return df

def create_career_transition_dataset(job_role_skills):
    """Create dataset for career transition recommendations"""
    transitions = []

    # Get all job roles
    job_roles = list(job_role_skills.keys())

    for i, current_role in enumerate(job_roles):
        current_skills = set(job_role_skills[current_role])

        # Find similar job roles based on skill overlap
        for j, target_role in enumerate(job_roles):
            if i != j:  # Don't compare role with itself
                target_skills = set(job_role_skills[target_role])

                # Calculate skill overlap
                common_skills = current_skills.intersection(target_skills)
                similarity = len(common_skills) / len(target_skills) if target_skills else 0

                # Only include transitions with significant overlap
                if similarity > 0.3:  # At least 30% skill overlap
                    transition = {
                        'current_role': current_role,
                        'target_role': target_role,
                        'similarity_score': similarity,
                        'common_skills_count': len(common_skills),
                        'common_skills': '|'.join(list(common_skills))
                    }
                    transitions.append(transition)

    return pd.DataFrame(transitions)

def save_datasets():
    """Main function to create and save all ML datasets"""
    print("Loading data...")
    job_role_skills, skills_data = load_data()

    print("Creating job role-skill matrix...")
    job_skill_matrix, job_roles, skills = create_job_role_skill_matrix(job_role_skills)
    job_skill_matrix.to_csv('ml_datasets/job_role_skill_matrix.csv')

    print("Creating skill recommendation dataset...")
    skill_rec_df = create_skill_recommendation_dataset(job_role_skills, skills_data)
    skill_rec_df.to_csv('ml_datasets/skill_recommendation_dataset.csv', index=False)

    print("Creating user proficiency dataset...")
    user_prof_df = create_user_proficiency_dataset(job_role_skills)
    user_prof_df.to_csv('ml_datasets/user_proficiency_dataset.csv', index=False)

    print("Creating career transition dataset...")
    career_trans_df = create_career_transition_dataset(job_role_skills)
    career_trans_df.to_csv('ml_datasets/career_transition_dataset.csv', index=False)

    # Save metadata
    metadata = {
        'total_job_roles': len(job_roles),
        'total_skills': len(skills),
        'job_role_skill_matrix_shape': job_skill_matrix.shape,
        'skill_recommendation_rows': len(skill_rec_df),
        'user_proficiency_rows': len(user_prof_df),
        'career_transition_rows': len(career_trans_df)
    }

    with open('ml_datasets/dataset_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)

    print("Datasets created successfully!")
    print(f"Metadata: {metadata}")

def create_ml_directories():
    """Create directories for ML datasets"""
    if not os.path.exists('ml_datasets'):
        os.makedirs('ml_datasets')
        print("Created ml_datasets directory")

if __name__ == "__main__":
    create_ml_directories()
    save_datasets()