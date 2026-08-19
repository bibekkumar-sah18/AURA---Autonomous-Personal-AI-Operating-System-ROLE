import React, { useState, useEffect } from 'react';
import { Mic, MicOff, Volume2, VolumeX, Sparkles } from 'lucide-react';

interface VoiceWidgetProps {
  onTranscript: (text: string) => void;
  isListening: boolean;
  setIsListening: (val: boolean) => void;
  speakText?: string;
}

export const VoiceWidget: React.FC<VoiceWidgetProps> = ({
  onTranscript,
  isListening,
  setIsListening,
  speakText
}) => {
  const [speechEnabled, setSpeechEnabled] = useState(true);

  // Web Speech API Synthesis
  useEffect(() => {
    if (speakText && speechEnabled && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(speakText);
      utterance.rate = 1.0;
      utterance.pitch = 1.0;
      window.speechSynthesis.speak(utterance);
    }
  }, [speakText, speechEnabled]);

  // Speech Recognition setup
  useEffect(() => {
    if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      if (transcript) {
        onTranscript(transcript);
      }
      setIsListening(false);
    };

    recognition.onerror = () => {
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    if (isListening) {
      try {
        recognition.start();
      } catch (e) {
        // already started
      }
    } else {
      try {
        recognition.stop();
      } catch (e) {}
    }

    return () => {
      try {
        recognition.stop();
      } catch (e) {}
    };
  }, [isListening, onTranscript, setIsListening]);

  return (
    <div className="flex items-center space-x-2 bg-slate-900/80 border border-slate-800 rounded-full px-3 py-1.5 backdrop-blur-md shadow-lg">
      
      {/* Mic toggle button */}
      <button
        onClick={() => setIsListening(!isListening)}
        className={`p-2 rounded-full transition-all flex items-center justify-center ${
          isListening 
            ? 'bg-rose-500 text-white animate-pulse shadow-lg shadow-rose-500/40 scale-105' 
            : 'bg-slate-800 text-slate-300 hover:bg-slate-700 hover:text-white'
        }`}
        title={isListening ? 'Listening... Click to stop' : 'Activate Voice Input'}
      >
        {isListening ? <Mic className="w-4 h-4" /> : <MicOff className="w-4 h-4" />}
      </button>

      {/* Voice status text / visualizer */}
      <div className="flex items-center space-x-1.5 px-2">
        {isListening ? (
          <div className="flex items-center space-x-1">
            <span className="w-1.5 h-4 bg-cyan-400 rounded-full animate-bounce"></span>
            <span className="w-1.5 h-6 bg-cyan-400 rounded-full animate-bounce [animation-delay:0.2s]"></span>
            <span className="w-1.5 h-3 bg-cyan-400 rounded-full animate-bounce [animation-delay:0.4s]"></span>
            <span className="text-xs font-semibold text-cyan-400 font-mono ml-1.5">AURA Listening...</span>
          </div>
        ) : (
          <span className="text-xs font-medium text-slate-400 font-mono flex items-center space-x-1">
            <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
            <span>Voice Pipeline Ready</span>
          </span>
        )}
      </div>

      {/* Audio synthesis toggle */}
      <button
        onClick={() => setSpeechEnabled(!speechEnabled)}
        className={`p-2 rounded-full transition-all ${
          speechEnabled 
            ? 'text-cyan-400 bg-cyan-500/10 hover:bg-cyan-500/20' 
            : 'text-slate-500 hover:text-slate-300'
        }`}
        title={speechEnabled ? 'Text-to-Speech Muted' : 'Text-to-Speech Active'}
      >
        {speechEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
      </button>

    </div>
  );
};
