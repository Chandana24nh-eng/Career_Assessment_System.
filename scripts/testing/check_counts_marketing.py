import json

# Load the Marketing skill file
with open('data/skills/marketing.json') as f:
    data = json.load(f)

# Count questions
easy_count = len(data['questions']['easy'])
medium_count = len(data['questions']['medium'])
advanced_count = len(data['questions']['advanced'])
total_questions = easy_count + medium_count + advanced_count

# Count coding tasks
coding_tasks_count = len(data['coding_tasks'])

print(f"Marketing questions - Easy: {easy_count}, Medium: {medium_count}, Advanced: {advanced_count}, Total: {total_questions}")
print(f"Marketing coding tasks: {coding_tasks_count}")