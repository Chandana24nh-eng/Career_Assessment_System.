class ChatbotEngine:
    """Engine for generating improvement plans and career guidance"""

    def __init__(self):
        """Initialize the chatbot engine"""
        pass

    def generate_improvement_plan(self, weaknesses):
        """
        Generate personalized improvement plan based on weaknesses

        Args:
            weaknesses (list): List of weak skills with details

        Returns:
            dict: Improvement plan with resources and timeline
        """
        plan = {
            'skillsToImprove': [],
            'learningPath': [],
            'resources': [],
            'timeline': {}
        }

        for weakness in weaknesses:
            skill = weakness['skill']
            plan['skillsToImprove'].append(skill)

            # Add learning path
            plan['learningPath'].append({
                'skill': skill,
                'steps': [
                    f'Review fundamental concepts of {skill}',
                    f'Practice with hands-on exercises',
                    f'Work on real-world projects',
                    f'Get feedback from mentors or peers'
                ]
            })

            # Add resources
            plan['resources'].extend([
                {
                    'skill': skill,
                    'type': 'Online Course',
                    'title': f'{skill} Fundamentals Course',
                    'link': f'https://example.com/{skill.lower().replace(" ", "-")}-course'
                },
                {
                    'skill': skill,
                    'type': 'Practice Platform',
                    'title': f'{skill} Practice Exercises',
                    'link': f'https://example.com/{skill.lower().replace(" ", "-")}-practice'
                }
            ])

        # Create timeline (2 weeks per skill)
        weeks = 2 * len(weaknesses)
        plan['timeline'] = {
            'totalWeeks': weeks,
            'schedule': f'{weeks}-week improvement plan'
        }

        return plan

    def generate_career_guidance(self, recommended_roles):
        """
        Generate career guidance based on recommended roles

        Args:
            recommended_roles (list): List of recommended job roles

        Returns:
            str: Career guidance message
        """
        if not recommended_roles:
            return "Based on your assessment, I recommend exploring different career paths to find your ideal role."

        top_role = recommended_roles[0]['role']
        confidence = recommended_roles[0]['confidence']

        guidance = f"Based on your skills and assessment, I recommend considering a career as a {top_role}. "
        guidance += f"You have a {int(confidence * 100)}% match with this role. "

        if confidence >= 0.8:
            guidance += "You're well-suited for this role and should consider applying for positions in this field."
        elif confidence >= 0.6:
            guidance += "You have a good foundation for this role. Focus on developing the skills you're missing to increase your match."
        else:
            guidance += "While this role is a good fit, you'll need to develop additional skills to be competitive."

        return guidance

# Singleton instance
chatbot_engine = ChatbotEngine()