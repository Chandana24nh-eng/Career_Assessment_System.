def analyze_communication_debug(answer):
    """Debug version of analyze_communication"""
    # Communication can be assessed by:
    # 1. Use of transition words (however, therefore, additionally)
    # 2. Logical flow (sentence structure)

    transition_words = ["however", "therefore", "additionally", "furthermore", "moreover",
                       "consequently", "nevertheless", "similarly", "otherwise", "finally"]

    answer_lower = answer.lower()
    print(f"Answer: {answer_lower}")
    print(f"Transition words to look for: {transition_words}")

    found_transitions = []
    for word in transition_words:
        if word in answer_lower:
            found_transitions.append(word)

    print(f"Found transitions: {found_transitions}")

    transition_count = len(found_transitions)
    print(f"Transition count: {transition_count}")

    # Score based on transitions (0-5 transitions = 0-1.0)
    communication_score = min(float(transition_count) / 5.0, 1.0)
    print(f"Communication score: {communication_score}")

    return communication_score

# Test with the sample answers
test_answer_1 = "Python is a high-level programming language that is widely used for web development, data analysis, and artificial intelligence. It has a simple syntax that makes it easy to learn. For example, you can create a function in just a few lines of code. Python also has many libraries like NumPy and Pandas that make data manipulation easier."

test_answer_2 = "Database normalization is the process of organizing data to minimize redundancy. There are several normal forms, including first, second, and third normal forms. This helps improve data integrity and reduces storage requirements. For instance, in a customer database, you would separate customer information from order information into different tables."

print("=== Debug Test 1: Python ===")
score1 = analyze_communication_debug(test_answer_1)

print("\n=== Debug Test 2: Database ===")
score2 = analyze_communication_debug(test_answer_2)