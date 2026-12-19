import React, { useState, useEffect, useRef } from 'react';
import { voiceRecordingService } from '../services/voiceRecording';
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

const VoiceAssessment = ({
  question,
  onAnswerSubmit,
  onNext,
  onBack,
  questionIndex,
  totalQuestions
}) => {
  const [isRecording, setIsRecording] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [status, setStatus] = useState('ready'); // ready, recording, processing, completed
  const [error, setError] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [audioData, setAudioData] = useState(null);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  // Check if browser supports required APIs
  const isSupported = () => {
    return (
      (typeof window.SpeechRecognition !== 'undefined' || typeof window.webkitSpeechRecognition !== 'undefined') &&
      typeof navigator.mediaDevices !== 'undefined'
    );
  };

  // Start recording
  const startRecording = async () => {
    if (!isSupported()) {
      setError('Your browser does not support voice recording. Please use Chrome or Edge.');
      return;
    }

    try {
      setStatus('recording');
      setError('');

      // Try to use the existing voice recording service
      const success = voiceRecordingService.startRecording(
        (transcript) => {
          setTranscript(transcript);
          setStatus('processing');
          submitAnswer(transcript);
        },
        (error) => {
          setError(error);
          setStatus('ready');
          setIsRecording(false);
        }
      );

      if (!success) {
        // Fallback: try to use MediaRecorder API directly
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          mediaRecorderRef.current = new MediaRecorder(stream);
          audioChunksRef.current = [];

          mediaRecorderRef.current.ondataavailable = (event) => {
            audioChunksRef.current.push(event.data);
          };

          mediaRecorderRef.current.onstop = async () => {
            const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
            const audioArrayBuffer = await audioBlob.arrayBuffer();

            setAudioData(audioArrayBuffer);

            // Convert to base64 for transmission
            const reader = new FileReader();
            reader.onload = () => {
              const base64Audio = reader.result.split(',')[1]; // Remove data prefix
              submitAnswer('', base64Audio);
            };
            reader.readAsDataURL(audioBlob);

            // Stop all tracks
            stream.getTracks().forEach(track => track.stop());
          };

          mediaRecorderRef.current.start();
          setIsRecording(true);
        } catch (mediaError) {
          setError('Microphone access denied. Please allow microphone access to use voice assessment.');
          setStatus('ready');
        }
      } else {
        setIsRecording(true);
      }
    } catch (err) {
      setError('Failed to start recording: ' + err.message);
      setStatus('ready');
    }
  };

  // Stop recording
  const stopRecording = () => {
    if (voiceRecordingService.getIsRecording()) {
      voiceRecordingService.stopRecording();
    }

    if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
      mediaRecorderRef.current.stop();
    }

    setIsRecording(false);
    setStatus('processing');
  };

  // Submit answer to backend for analysis
  const submitAnswer = async (textTranscript = '', base64Audio = null) => {
    if (!textTranscript && !base64Audio) {
      setError('No audio recorded. Please try again.');
      setStatus('ready');
      return;
    }

    try {
      // Send to backend for voice analysis
      const response = await fetch(`${API_BASE_URL}/voice/evaluate-answer`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          audio_data: base64Audio,
          text_transcript: textTranscript || transcript,
          question_id: question.id || `q${questionIndex}`,
          ideal_answer: question.expected_keywords ? question.expected_keywords.join(' ') : question.question
        })
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const result = await response.json();
      setAnalysis(result);
      setStatus('completed');

      // Call the parent callback with the analysis
      if (onAnswerSubmit) {
        onAnswerSubmit({
          questionId: question.id || `q${questionIndex}`,
          answer: {
            transcript: textTranscript || transcript,
            text: textTranscript || transcript,
            clarity_score: result.voice_analysis?.clarity_score || 0.7,
            confidence_score: result.voice_analysis?.confidence_score || 0.7
          },
          analysis: result,
          audioData: base64Audio
        });
      }
    } catch (err) {
      setError('Failed to analyze voice answer: ' + err.message);
      setStatus('ready');
    }
  };

  // Handle next button click
  const handleNext = () => {
    if (onNext) {
      onNext();
    }
  };

  // Handle back button click
  const handleBack = () => {
    if (onBack) {
      onBack();
    }
  };

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (voiceRecordingService.getIsRecording()) {
        voiceRecordingService.stopRecording();
      }
      if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
        mediaRecorderRef.current.stop();
      }
    };
  }, []);

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold mb-2" style={{ color: '#6C63FF' }}>
          Question {questionIndex + 1} of {totalQuestions}
        </h2>
        <p className="text-lg mb-4">{question.question}</p>
      </div>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      {status === 'ready' && (
        <div className="text-center">
          <div className="mb-6 p-6 rounded-xl" style={{ backgroundColor: '#F8F8F8' }}>
            <h3 className="text-xl font-semibold mb-4">Voice Assessment</h3>
            <p className="mb-4">
              Click the button below to start recording your answer. Speak clearly and at a natural pace.
            </p>
            <div className="flex justify-center">
              <button
                onClick={startRecording}
                className="flex items-center justify-center px-6 py-3 rounded-full font-semibold transition-all duration-300 transform hover:scale-105 shadow-lg"
                style={{
                  background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)',
                  color: '#FFFFFF',
                  minWidth: '200px'
                }}
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
                </svg>
                Start Recording
              </button>
            </div>
          </div>
        </div>
      )}

      {status === 'recording' && (
        <div className="text-center">
          <div className="mb-6 p-6 rounded-xl" style={{ backgroundColor: '#F8F8F8' }}>
            <h3 className="text-xl font-semibold mb-4">Recording...</h3>
            <div className="flex justify-center items-center mb-4">
              <div className="animate-pulse w-16 h-16 rounded-full bg-red-500 flex items-center justify-center">
                <div className="w-8 h-8 rounded-full bg-red-300"></div>
              </div>
            </div>
            <p className="text-lg">Please speak your answer now</p>
            <div className="mt-4">
              <button
                onClick={stopRecording}
                className="px-6 py-3 bg-red-500 text-white rounded-full font-semibold hover:bg-red-600 transition-colors"
              >
                Stop Recording
              </button>
            </div>
          </div>
        </div>
      )}

      {status === 'processing' && (
        <div className="text-center">
          <div className="mb-6 p-6 rounded-xl" style={{ backgroundColor: '#F8F8F8' }}>
            <h3 className="text-xl font-semibold mb-4">Processing...</h3>
            <div className="flex justify-center">
              <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-500"></div>
            </div>
            <p className="mt-4">Analyzing your voice response...</p>
          </div>
        </div>
      )}

      {status === 'completed' && analysis && (
        <div className="mb-6">
          <div className="bg-white rounded-xl shadow-md p-6 mb-6">
            <h3 className="text-xl font-semibold mb-4" style={{ color: '#6C63FF' }}>Your Answer</h3>
            <p className="text-lg mb-4">{transcript || "Audio recorded"}</p>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
              <div className="p-4 rounded-lg" style={{ backgroundColor: '#F0F0FF' }}>
                <h4 className="font-semibold mb-2">Tone</h4>
                <p className="text-2xl font-bold" style={{ color: '#6C63FF' }}>
                  {analysis.voice_analysis.tone}
                </p>
              </div>

              <div className="p-4 rounded-lg" style={{ backgroundColor: '#F0F0FF' }}>
                <h4 className="font-semibold mb-2">Confidence</h4>
                <p className="text-2xl font-bold" style={{ color: '#6C63FF' }}>
                  {(analysis.voice_analysis.confidence_score * 100).toFixed(0)}%
                </p>
              </div>

              <div className="p-4 rounded-lg" style={{ backgroundColor: '#F0F0FF' }}>
                <h4 className="font-semibold mb-2">Fluency</h4>
                <p className="text-2xl font-bold" style={{ color: '#6C63FF' }}>
                  {(analysis.voice_analysis.fluency_score * 100).toFixed(0)}%
                </p>
              </div>
            </div>

            <div className="mt-4">
              <h4 className="font-semibold mb-2">Feedback</h4>
              <p>{analysis.feedback}</p>
            </div>
          </div>

          <div className="flex justify-between">
            <button
              onClick={handleBack}
              className="px-6 py-3 rounded-lg font-semibold transition shadow-lg"
              style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
            >
              ← Previous
            </button>

            <button
              onClick={handleNext}
              className="px-6 py-3 rounded-lg font-semibold transition shadow-lg"
              style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
            >
              Next →
            </button>
          </div>
        </div>
      )}

      {!isSupported() && status === 'ready' && (
        <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded mb-4">
          Voice assessment requires a modern browser with speech recognition support.
          Please use Chrome, Edge, or Firefox for the best experience.
        </div>
      )}
    </div>
  );
};

export default VoiceAssessment;