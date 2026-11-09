class AnalysisEngine:
    """Engine for strength/weakness detection and detailed analysis"""

    def __init__(self):
        """Initialize the analysis engine"""
        pass

    def identify_strengths_weaknesses(self, skill_scores):
        """
        Identify strengths and weaknesses from skill scores

        Args:
            skill_scores (dict): Dictionary of skill names and scores

        Returns:
            dict: Analysis of strengths and weaknesses
        """
        strengths = []
        weaknesses = []

        for skill, score in skill_scores.items():
            if score >= 80:
                strengths.append({
                    'skill': skill,
                    'score': score,
                    'recommendation': f'Excellent proficiency in {skill}. Continue to challenge yourself with advanced topics.'
                })
            elif score >= 60:
                strengths.append({
                    'skill': skill,
                    'score': score,
                    'recommendation': f'Good foundation in {skill}. Consider practicing more to strengthen your skills.'
                })
            elif score >= 40:
                weaknesses.append({
                    'skill': skill,
                    'score': score,
                    'recommendation': f'Moderate proficiency in {skill}. Focus on core concepts and practice regularly.'
                })
            else:
                weaknesses.append({
                    'skill': skill,
                    'score': score,
                    'recommendation': f'Needs improvement in {skill}. Review fundamentals and work on practical exercises.'
                })

        return {
            'strengths': strengths,
            'weaknesses': weaknesses
        }

    def generate_performance_summary(self, analysis_results):
        """
        Generate overall performance summary

        Args:
            analysis_results (dict): Results from strength/weakness analysis

        Returns:
            str: Performance summary
        """
        strengths = analysis_results.get('strengths', [])
        weaknesses = analysis_results.get('weaknesses', [])

        if not strengths and not weaknesses:
            return "No performance data available."

        total_skills = len(strengths) + len(weaknesses)
        avg_proficiency = 0

        if total_skills > 0:
            total_score = sum([s['score'] for s in strengths]) + sum([w['score'] for w in weaknesses])
            avg_proficiency = total_score / total_skills

        if avg_proficiency >= 80:
            return "Outstanding performance! You have strong skills across all assessed areas. Consider pursuing advanced certifications or taking on leadership roles in your field."
        elif avg_proficiency >= 60:
            return "Solid foundation with room for growth. Focus on strengthening your weaker areas while continuing to develop your strengths."
        elif avg_proficiency >= 40:
            return "Moderate proficiency overall. Develop a structured learning plan to improve across all skill areas."
        else:
            return "Significant improvement needed. Consider foundational courses and hands-on practice to build core competencies."

# Singleton instance
analysis_engine = AnalysisEngine()