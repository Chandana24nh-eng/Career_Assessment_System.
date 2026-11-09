import os
import json
import re

def update_json_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Update questions and options
        if 'questions' in data:
            for difficulty in data['questions']:
                for question_obj in data['questions'][difficulty]:
                    if 'question' in question_obj:
                        # Remove "Problem #X:" prefix
                        question_obj['question'] = re.sub(r'^Problem #\d+:\s*', '', question_obj['question'])

                    if 'options' in question_obj:
                        # Remove prefixes from options
                        new_options = []
                        for option in question_obj['options']:
                            # Remove prefixes like "Incorrect approach #1:", "Wrong method #2:", etc.
                            cleaned_option = re.sub(r'^[A-Z][a-z]+ [a-z]+ #\d+:\s*', '', option)
                            new_options.append(cleaned_option)
                        question_obj['options'] = new_options

                    if 'correct_answer' in question_obj:
                        # Remove prefix from correct_answer
                        question_obj['correct_answer'] = re.sub(r'^[A-Z][a-z]+ [a-z]+ #\d+:\s*', '', question_obj['correct_answer'])

        # Write the updated data back to the file
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"Updated {file_path}")
        return True
    except Exception as e:
        print(f"Error updating {file_path}: {str(e)}")
        return False

def main():
    skills_dir = r'c:\Users\raksh\career_assessment_system\data\skills'

    # Process all JSON files in the skills directory
    for filename in os.listdir(skills_dir):
        if filename.endswith('.json'):
            file_path = os.path.join(skills_dir, filename)
            update_json_file(file_path)

    print("All files processed.")

if __name__ == "__main__":
    main()