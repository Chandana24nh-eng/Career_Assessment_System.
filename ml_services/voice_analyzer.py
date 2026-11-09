#!/usr/bin/env python3
"""
ML Service for Voice Response Analysis
"""
import json
import numpy as np
from pathlib import Path

# Make librosa optional since it might not be available
try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    print("Warning: librosa not available, using mock audio analysis")

class VoiceAnalyzer:
    def __init__(self):
        """Initialize the voice analyzer"""
        self.is_loaded = False

    def load_models(self):
        """Load voice analysis models"""
        try:
            # For demonstration, we'll just set the flag
            # In a real implementation, you would load actual models
            self.is_loaded = True
            print("Voice analysis models loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading voice analysis models: {e}")
            return False

    def analyze_voice_features(self, audio_file_path=None, audio_features=None):
        """
        Analyze voice features from audio file or pre-extracted features

        Args:
            audio_file_path (str): Path to audio file
            audio_features (dict): Pre-extracted audio features

        Returns:
            dict: Voice analysis results
        """
        if not self.is_loaded:
            self.load_models()

        try:
            if audio_features:
                # Use pre-extracted features
                features = audio_features
            elif audio_file_path and Path(audio_file_path).exists() and LIBROSA_AVAILABLE:
                # Extract features from audio file
                features = self._extract_audio_features(audio_file_path)
            else:
                # Generate mock features for demonstration
                features = self._generate_mock_features()

            # Analyze clarity
            clarity_score = self._assess_clarity(features)

            # Analyze confidence
            confidence_score = self._assess_confidence(features)

            # Analyze fluency
            fluency_score = self._assess_fluency(features)

            # Calculate overall score
            overall_score = (clarity_score + confidence_score + fluency_score) / 3

            # Generate feedback
            feedback = self._generate_voice_feedback(clarity_score, confidence_score, fluency_score)

            return {
                "overall_score": round(overall_score, 2),
                "clarity_score": round(clarity_score, 2),
                "confidence_score": round(confidence_score, 2),
                "fluency_score": round(fluency_score, 2),
                "detailed_features": features,
                "feedback": feedback
            }

        except Exception as e:
            print(f"Error analyzing voice: {e}")
            # Return default scores on error
            return {
                "overall_score": 75.0,
                "clarity_score": 70.0,
                "confidence_score": 80.0,
                "fluency_score": 75.0,
                "detailed_features": {},
                "feedback": "Voice analyzed with default scoring due to processing error."
            }

    def _extract_audio_features(self, audio_file_path):
        """Extract audio features using librosa"""
        try:
            if not LIBROSA_AVAILABLE:
                return self._generate_mock_features()

            # Load audio file
            y, sr = librosa.load(audio_file_path)

            # Extract MFCCs (Mel-frequency cepstral coefficients)
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            mfccs_mean = np.mean(mfccs.T, axis=0)

            # Extract spectral centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]

            # Extract zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(y)[0]

            # Extract RMS energy
            rms = librosa.feature.rms(y=y)[0]

            # Extract tempo
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)

            return {
                "mfccs_mean": mfccs_mean.tolist(),
                "spectral_centroid_mean": float(np.mean(spectral_centroids)),
                "zero_crossing_rate_mean": float(np.mean(zcr)),
                "rms_mean": float(np.mean(rms)),
                "tempo": float(tempo),
                "duration": len(y) / sr
            }
        except Exception as e:
            print(f"Error extracting audio features: {e}")
            return self._generate_mock_features()

    def _generate_mock_features(self):
        """Generate mock audio features for demonstration"""
        return {
            "mfccs_mean": [0.5] * 13,  # 13 MFCC coefficients
            "spectral_centroid_mean": 5000.0,
            "zero_crossing_rate_mean": 0.1,
            "rms_mean": 0.3,
            "tempo": 120.0,
            "duration": 30.0  # 30 seconds
        }

    def _assess_clarity(self, features):
        """Assess speech clarity based on audio features"""
        try:
            # Clarity is influenced by:
            # 1. Spectral centroid (higher = brighter, clearer voice)
            # 2. MFCCs (stability of formants)
            # 3. Zero crossing rate (not too high or low)

            spectral_centroid = features.get("spectral_centroid_mean", 5000.0)
            zcr = features.get("zero_crossing_rate_mean", 0.1)

            # Normalize spectral centroid (optimal range 3000-7000 Hz)
            clarity_spectral = max(0, min(1, (spectral_centroid - 3000) / 4000))

            # Normalize zero crossing rate (optimal range 0.05-0.2)
            clarity_zcr = max(0, min(1, 1 - abs(zcr - 0.125) / 0.125))

            clarity_score = (clarity_spectral + clarity_zcr) / 2
            return clarity_score * 100  # Scale to 0-100
        except Exception as e:
            print(f"Error assessing clarity: {e}")
            return 70.0  # Default score

    def _assess_confidence(self, features):
        """Assess speaker confidence based on audio features"""
        try:
            # Confidence is influenced by:
            # 1. RMS energy (not too low = not too quiet)
            # 2. Tempo consistency
            # 3. Duration (not too short)

            rms = features.get("rms_mean", 0.3)
            duration = features.get("duration", 30.0)

            # Normalize RMS (optimal range 0.2-0.5)
            confidence_rms = max(0, min(1, (rms - 0.2) / 0.3))

            # Normalize duration (optimal range 20-60 seconds)
            confidence_duration = max(0, min(1, (duration - 20) / 40))

            confidence_score = (confidence_rms + confidence_duration) / 2
            return confidence_score * 100  # Scale to 0-100
        except Exception as e:
            print(f"Error assessing confidence: {e}")
            return 80.0  # Default score

    def _assess_fluency(self, features):
        """Assess speech fluency based on audio features"""
        try:
            # Fluency is influenced by:
            # 1. Tempo (not too fast or slow)
            # 2. Consistency of speech patterns
            # 3. Pauses (appropriate number)

            tempo = features.get("tempo", 120.0)

            # Normalize tempo (optimal range 80-160 BPM)
            fluency_tempo = max(0, min(1, 1 - abs(tempo - 120) / 80))

            fluency_score = fluency_tempo
            return fluency_score * 100  # Scale to 0-100
        except Exception as e:
            print(f"Error assessing fluency: {e}")
            return 75.0  # Default score

    def _generate_voice_feedback(self, clarity_score, confidence_score, fluency_score):
        """Generate feedback based on voice analysis scores"""
        feedback_parts = []

        # Clarity feedback
        if clarity_score >= 80:
            feedback_parts.append("Excellent vocal clarity and articulation.")
        elif clarity_score >= 60:
            feedback_parts.append("Good clarity with minor improvements possible.")
        else:
            feedback_parts.append("Work on clearer pronunciation and vocal projection.")

        # Confidence feedback
        if confidence_score >= 80:
            feedback_parts.append("Confident and assertive delivery.")
        elif confidence_score >= 60:
            feedback_parts.append("Generally confident with some room for improvement.")
        else:
            feedback_parts.append("Practice speaking with more confidence and authority.")

        # Fluency feedback
        if fluency_score >= 80:
            feedback_parts.append("Smooth and fluent delivery.")
        elif fluency_score >= 60:
            feedback_parts.append("Good fluency with minor hesitations.")
        else:
            feedback_parts.append("Work on maintaining a steady pace and reducing filler words.")

        return " ".join(feedback_parts)

def main():
    """Main function for testing"""
    analyzer = VoiceAnalyzer()
    analyzer.load_models()

    # Test with mock features
    result = analyzer.analyze_voice_features()

    print("Voice Analysis Results:")
    print(f"Overall Score: {result['overall_score']}/100")
    print(f"Clarity Score: {result['clarity_score']}/100")
    print(f"Confidence Score: {result['confidence_score']}/100")
    print(f"Fluency Score: {result['fluency_score']}/100")
    print(f"Feedback: {result['feedback']}")

if __name__ == "__main__":
    main()