import json
import os

class DataLoader:
    """Utility for loading dataset files"""

    @staticmethod
    def load_json_file(file_path):
        """
        Load JSON file

        Args:
            file_path (str): Path to JSON file

        Returns:
            dict: Loaded JSON data or None if file not found
        """
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"File not found: {file_path}")
            return None
        except json.JSONDecodeError:
            print(f"Invalid JSON in file: {file_path}")
            return None

    @staticmethod
    def load_category_jobrole_mapping():
        """
        Load category to job role mapping

        Returns:
            dict: Category to job role mapping
        """
        file_path = os.path.join('backend', 'ml', 'data', 'category_to_jobrole.json')
        return DataLoader.load_json_file(file_path)

    @staticmethod
    def load_jobrole_skills_mapping():
        """
        Load job role to skills mapping

        Returns:
            dict: Job role to skills mapping
        """
        file_path = os.path.join('backend', 'ml', 'data', 'jobrole_to_skills.json')
        return DataLoader.load_json_file(file_path)

# Singleton instance
data_loader = DataLoader()