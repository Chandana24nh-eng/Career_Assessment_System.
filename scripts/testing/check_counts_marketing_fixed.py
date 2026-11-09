import json

# Load the Marketing skill file
with open('data/skills/marketing.json') as f:
    data = json.load(f)

# Count questions
easy_count = len(data['questions']['easy'])
medium_count = len(data['questions']['medium'])
advanced_count = len(data['questions']['advanced'])
total_questions = easy_count + medium_count + advanced_count

# Check if coding tasks exist
if 'coding_tasks' in data:
    coding_tasks_count = len(data['coding_tasks'])
else:
    coding_tasks_count = 0

print(f"Marketing questions - Easy: {easy_count}, Medium: {medium_count}, Advanced: {advanced_count}, Total: {total_questions}")
print(f"Marketing coding tasks: {coding_tasks_count}")