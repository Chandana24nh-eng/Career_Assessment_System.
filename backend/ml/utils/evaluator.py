class Evaluator:
    """Utility for evaluating user responses and calculating scores"""

    @staticmethod
    def evaluate_mcq_answer(user_answer, correct_answer):
        """
        Evaluate MCQ answer

        Args:
            user_answer (int): User's answer index
            correct_answer (int): Correct answer index

        Returns:
            bool: True if correct, False otherwise
        """
        return user_answer == correct_answer

    @staticmethod
    def calculate_section_score(answers, questions):
        """
        Calculate score for a section of questions

        Args:
            answers (dict): User answers {question_id: answer}
            questions (list): List of questions with correct answers

        Returns:
            dict: Score information
        """
        correct = 0
        total = len(questions)

        for question in questions:
            question_id = question.get('id')
            correct_answer = question.get('correct_answer')
            user_answer = answers.get(question_id)

            if user_answer is not None and Evaluator.evaluate_mcq_answer(user_answer, correct_answer):
                correct += 1

        return {
            'correct': correct,
            'total': total,
            'score': (correct / total * 100) if total > 0 else 0
        }

# Singleton instance
evaluator = Evaluator()