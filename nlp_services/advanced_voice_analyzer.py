import json
import sys
import re
from collections import Counter
import numpy as np

# Mock imports for demonstration (in a real implementation, these would be actual imports)
# import spacy
# from textstat import flesch_reading_ease, flesch_kincaid_grade
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity

class AdvancedVoiceAnalyzer:
    def __init__(self):
        """Initialize the advanced voice analyzer"""
        self.nlp_model = None
        self.framework_loaded = False

    def load_nlp_framework(self):
        """Load NLP framework (simulated)"""
        try:
            # In a real implementation:
            # self.nlp_model = spacy.load("en_core_web_lg")
            self.framework_loaded = True
            print("NLP framework loaded successfully", file=sys.stderr)
            return True
        except Exception as e:
            print(f"Failed to load NLP framework: {e}", file=sys.stderr)
            # Fall back to basic analysis
            self.framework_loaded = True
            return True

    def analyze_voice_answer(self, user_answer, expected_answer=None, skill_name="General"):
        """
        Perform advanced analysis of voice answer using NLP techniques

        Args:
            user_answer (str): The user's spoken answer converted to text
            expected_answer (str): The expected/reference answer
            skill_name (str): Name of the skill being assessed

        Returns:
            dict: Detailed analysis results
        """
        if not self.framework_loaded:
            raise Exception("NLP framework not loaded")

        # Perform various analyses
        analysis_results = {
            "semantic_similarity": self._calculate_semantic_similarity(user_answer, expected_answer),
            "concept_coverage": self._analyze_concept_coverage(user_answer, expected_answer),
            "clarity_metrics": self._assess_clarity(user_answer),
            "technical_depth": self._evaluate_technical_depth(user_answer, skill_name),
            "communication_effectiveness": self._assess_communication(user_answer)
        }

        # Calculate overall score
        overall_score = self._calculate_overall_score(analysis_results)

        # Generate detailed feedback
        feedback = self._generate_detailed_feedback(analysis_results, skill_name)

        return {
            "overall_score": round(overall_score, 2),
            "detailed_scores": analysis_results,
            "feedback": feedback,
            "skill_name": skill_name
        }

    def _calculate_semantic_similarity(self, user_answer, expected_answer):
        """Calculate semantic similarity between user and expected answers"""
        if not expected_answer:
            return 0.7  # Default score when no expected answer

        # In a real implementation, this would use sentence transformers:
        # from sentence_transformers import SentenceTransformer
        # model = SentenceTransformer('all-MiniLM-L6-v2')
        # embeddings = model.encode([user_answer, expected_answer])
        # similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]

        # For simulation, we'll use a simple keyword overlap approach
        user_words = set(user_answer.lower().split())
        expected_words = set(expected_answer.lower().split())

        if not user_words or not expected_words:
            return 0.0

        # Jaccard similarity
        intersection = user_words.intersection(expected_words)
        union = user_words.union(expected_words)
        similarity = len(intersection) / len(union) if union else 0.0

        # Boost score slightly for longer answers that maintain relevance
        length_ratio = min(len(user_answer) / len(expected_answer), 2.0) if expected_answer else 1.0
        adjusted_similarity = min(similarity * length_ratio, 1.0)

        return round(adjusted_similarity, 2)

    def _analyze_concept_coverage(self, user_answer, expected_answer):
        """Analyze how well key concepts are covered"""
        if not expected_answer:
            return 0.6  # Default score

        # Extract key terms (in real implementation, would use NLP)
        expected_terms = self._extract_key_terms(expected_answer)
        user_terms = self._extract_key_terms(user_answer)

        if not expected_terms:
            return 0.5

        # Calculate coverage
        covered_terms = set(user_terms).intersection(set(expected_terms))
        coverage = len(covered_terms) / len(expected_terms) if expected_terms else 0.0

        return round(coverage, 2)

    def _extract_key_terms(self, text):
        """Extract key terms from text (simplified version)"""
        # In real implementation, this would use spaCy NER and noun chunking
        # For now, we'll use a simple heuristic approach
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can'}

        # Simple tokenization and filtering
        words = re.findall(r'\b\w+\b', text.lower())
        key_terms = [word for word in words if word not in stop_words and len(word) > 2]

        # Get most frequent terms
        term_freq = Counter(key_terms)
        top_terms = [term for term, freq in term_freq.most_common(10)]

        return top_terms

    def _assess_clarity(self, text):
        """Assess the clarity of the answer"""
        if not text.strip():
            return {"readability": 0.0, "sentence_structure": 0.0, "coherence": 0.0}

        # In real implementation, this would use textstat and NLP:
        # readability_ease = flesch_reading_ease(text)
        # grade_level = flesch_kincaid_grade(text)

        # For simulation, we'll calculate basic metrics
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        words = text.split()
        avg_sentence_length = len(words) / len(sentences) if sentences else 0

        # Readability score (simplified)
        readability = max(0, min(1, 1 - (avg_sentence_length - 15) / 50))

        # Sentence structure score
        complex_words = [w for w in words if len(w) > 10]
        structure_score = max(0, min(1, 1 - len(complex_words) / len(words))) if words else 0

        # Coherence (simplified - based on sentence count and length variation)
        length_variation = np.std([len(s.split()) for s in sentences]) if len(sentences) > 1 else 0
        coherence = max(0, min(1, 1 - length_variation / 20))

        return {
            "readability": round(readability, 2),
            "sentence_structure": round(structure_score, 2),
            "coherence": round(coherence, 2)
        }

    def _evaluate_technical_depth(self, text, skill_name):
        """Evaluate the technical depth of the answer"""
        # Skill-specific technical terms
        skill_keywords = {
            "Python": ["function", "class", "object", "method", "variable", "list", "dictionary", "loop", "exception", "module", "package", "decorator", "generator", "async", "await"],
            "JavaScript": ["function", "object", "array", "closure", "prototype", "promise", "async", "callback", "event", "dom", "scope", "hoisting", "arrow", "es6", "module"],
            "Java": ["class", "object", "interface", "inheritance", "polymorphism", "encapsulation", "abstraction", "exception", "thread", "collection", "stream", "lambda", "annotation"],
            "SQL": ["query", "select", "join", "index", "primary", "foreign", "constraint", "transaction", "view", "procedure", "function", "trigger", "normalization"],
            "Communication": ["listen", "empathy", "clarify", "feedback", "nonverbal", "assertive", "conflict", "collaboration", "presentation", "negotiation"],
            "Problem Solving": ["analyze", "identify", "solution", "approach", "strategy", "evaluate", "implement", "test", "iterate", "optimize"]
        }

        # Get relevant keywords for the skill
        keywords = skill_keywords.get(skill_name, [])

        # Count keyword occurrences
        text_lower = text.lower()
        keyword_matches = sum(1 for keyword in keywords if keyword.lower() in text_lower)

        # Calculate depth score
        depth_score = min(1.0, keyword_matches / max(len(keywords) * 0.3, 1))

        return round(depth_score, 2)

    def _assess_communication(self, text):
        """Assess communication effectiveness"""
        if not text.strip():
            return {"confidence": 0.0, "structure": 0.0, "engagement": 0.0}

        # Confidence indicators (fewer fillers = more confident)
        fillers = ["um", "uh", "like", "you know", "so", "well", "actually", "basically"]
        filler_count = sum(text.lower().count(filler) for filler in fillers)
        confidence = max(0, min(1, 1 - filler_count / (len(text.split()) / 20)))

        # Structure (use of connecting words)
        connectors = ["first", "second", "next", "then", "finally", "because", "therefore", "however", "moreover", "furthermore"]
        connector_count = sum(text.lower().count(connector) for connector in connectors)
        structure = min(1, connector_count / 5)

        # Engagement (use of examples, questions, etc.)
        engagement_indicators = ["for example", "for instance", "such as", "consider", "imagine", "what if"]
        engagement_count = sum(text.lower().count(indicator) for indicator in engagement_indicators)
        engagement = min(1, engagement_count / 3)

        return {
            "confidence": round(confidence, 2),
            "structure": round(structure, 2),
            "engagement": round(engagement, 2)
        }

    def _calculate_overall_score(self, analysis_results):
        """Calculate overall score from individual metrics"""
        # Weighted average of different metrics
        weights = {
            "semantic_similarity": 0.25,
            "concept_coverage": 0.20,
            "clarity_metrics": 0.20,
            "technical_depth": 0.20,
            "communication_effectiveness": 0.15
        }

        # Extract individual scores
        semantic = analysis_results["semantic_similarity"]
        concept = analysis_results["concept_coverage"]

        # Average clarity metrics
        clarity_metrics = analysis_results["clarity_metrics"]
        clarity = (clarity_metrics["readability"] + clarity_metrics["sentence_structure"] + clarity_metrics["coherence"]) / 3

        # Technical depth
        technical = analysis_results["technical_depth"]

        # Average communication metrics
        comm_metrics = analysis_results["communication_effectiveness"]
        communication = (comm_metrics["confidence"] + comm_metrics["structure"] + comm_metrics["engagement"]) / 3

        # Calculate weighted score
        overall = (
            semantic * weights["semantic_similarity"] +
            concept * weights["concept_coverage"] +
            clarity * weights["clarity_metrics"] +
            technical * weights["technical_depth"] +
            communication * weights["communication_effectiveness"]
        )

        return overall

    def _generate_detailed_feedback(self, analysis_results, skill_name):
        """Generate detailed feedback based on analysis results"""
        feedback_parts = []

        # Semantic similarity feedback
        semantic = analysis_results["semantic_similarity"]
        if semantic >= 0.8:
            feedback_parts.append("Excellent alignment with expected concepts!")
        elif semantic >= 0.6:
            feedback_parts.append("Good conceptual understanding with minor gaps.")
        else:
            feedback_parts.append("Focus on addressing the core concepts more directly.")

        # Concept coverage feedback
        concept = analysis_results["concept_coverage"]
        if concept >= 0.8:
            feedback_parts.append(f"Comprehensive coverage of {skill_name} concepts.")
        elif concept >= 0.6:
            feedback_parts.append(f"Good {skill_name} concept coverage with room for expansion.")
        else:
            feedback_parts.append(f"Expand on {skill_name} concepts for deeper understanding.")

        # Clarity feedback
        clarity_metrics = analysis_results["clarity_metrics"]
        avg_clarity = (clarity_metrics["readability"] + clarity_metrics["sentence_structure"] + clarity_metrics["coherence"]) / 3
        if avg_clarity >= 0.8:
            feedback_parts.append("Clear and well-structured explanation.")
        elif avg_clarity >= 0.6:
            feedback_parts.append("Explanation is understandable with minor clarity improvements.")
        else:
            feedback_parts.append("Work on structuring your explanation more clearly.")

        # Technical depth feedback
        technical = analysis_results["technical_depth"]
        if technical >= 0.8:
            feedback_parts.append(f"Excellent technical depth in {skill_name}.")
        elif technical >= 0.6:
            feedback_parts.append(f"Good {skill_name} technical knowledge with potential for deeper insights.")
        else:
            feedback_parts.append(f"Develop deeper {skill_name} technical expertise.")

        # Communication feedback
        comm_metrics = analysis_results["communication_effectiveness"]
        avg_comm = (comm_metrics["confidence"] + comm_metrics["structure"] + comm_metrics["engagement"]) / 3
        if avg_comm >= 0.8:
            feedback_parts.append("Confident and engaging communication.")
        elif avg_comm >= 0.6:
            feedback_parts.append("Good communication with minor improvements possible.")
        else:
            feedback_parts.append("Focus on more confident and structured communication.")

        return " ".join(feedback_parts)

def main():
    """Main function to run the analyzer from command line"""
    if len(sys.argv) < 2:
        print("Usage: python advanced_voice_analyzer.py '<json_input>'", file=sys.stderr)
        sys.exit(1)

    try:
        # Parse input JSON
        input_data = json.loads(sys.argv[1])

        # Extract parameters
        user_answer = input_data.get('answer', '')
        expected_answer = input_data.get('expected_answer', '')
        skill_name = input_data.get('skill_name', 'General')

        # Initialize analyzer
        analyzer = AdvancedVoiceAnalyzer()
        if not analyzer.load_nlp_framework():
            print("Failed to load NLP framework", file=sys.stderr)
            sys.exit(1)

        # Analyze the response
        result = analyzer.analyze_voice_answer(user_answer, expected_answer, skill_name)

        # Output result as JSON
        print(json.dumps(result))

    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()