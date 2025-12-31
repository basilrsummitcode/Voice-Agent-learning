import React, { useState } from 'react';
import { AgentSelector } from './components/AgentSelector';
import { VoiceRecorder } from './components/VoiceRecorder';
import { Transcript } from './components/Transcript';
import { API_BASE_URL, type VoiceResponse } from './services/api';
import { Bot, Sparkles } from 'lucide-react';

interface Message {
  id: string;
  role: 'user' | 'agent';
  text: string;
  timestamp: string;
}

function App() {
  const [activeAgent, setActiveAgent] = useState('general_assistant');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);

  const handleRecordingComplete = async (audioBlob: Blob) => {
    setIsProcessing(true);

    // Convert blob to base64
    const reader = new FileReader();
    reader.readAsDataURL(audioBlob);
    reader.onloadend = async () => {
      const base64Audio = (reader.result as string).split(',')[1];

      try {
        const response = await fetch(`${API_BASE_URL}/voice/process`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            audio_base64: base64Audio,
            agent_type: activeAgent,
            session_id: sessionId
          })
        });

        if (!response.ok) throw new Error('Failed to process audio');

        const data: VoiceResponse = await response.json();

        // Update Session ID
        setSessionId(data.session_id);

        // Add messages
        const newMessages: Message[] = [
          ...messages,
          {
            id: Date.now().toString() + '-user',
            role: 'user',
            text: data.transcript,
            timestamp: data.timestamp
          },
          {
            id: Date.now().toString() + '-agent',
            role: 'agent',
            text: data.llm_response,
            timestamp: data.timestamp
          }
        ];
        setMessages(newMessages);

        // Play audio
        const audio = new Audio(`data:audio/mp3;base64,${data.audio_base64}`);
        audio.play();

      } catch (error) {
        console.error("Error:", error);
        alert("Failed to process voice request.");
      } finally {
        setIsProcessing(false);
      }
    };
  };

  return (
    <div className="min-h-screen bg-[url('https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?q=80&w=2564&auto=format&fit=crop')] bg-cover bg-center">
      <div className="min-h-screen backdrop-blur-3xl bg-slate-900/80 flex flex-col items-center">

        {/* Header */}
        <header className="w-full max-w-4xl p-6 flex justify-between items-center z-10">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-gradient-to-tr from-indigo-500 to-purple-500 rounded-2xl shadow-lg shadow-indigo-500/20">
              <Sparkles className="text-white" size={24} />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white tracking-tight">Vertex Voice AI</h1>
              <p className="text-slate-400 text-sm">Powered by Gemini 2.0 Flash</p>
            </div>
          </div>

          <AgentSelector selectedAgent={activeAgent} onSelectAgent={setActiveAgent} />
        </header>

        {/* Main Content */}
        <main className="flex-1 w-full max-w-3xl flex flex-col mb-8 relative">

          {/* Messages Area */}
          <div className="flex-1 glass-card my-4 overflow-hidden flex flex-col shadow-2xl shadow-black/20 mx-4">
            {messages.length === 0 ? (
              <div className="flex-1 flex flex-col items-center justify-center text-slate-500 gap-4">
                <div className="w-20 h-20 rounded-full bg-slate-800/50 flex items-center justify-center mb-4">
                  <Bot size={40} className="text-slate-600" />
                </div>
                <p className="text-lg">Select an agent and start speaking</p>
              </div>
            ) : (
              <Transcript messages={messages} isProcessing={isProcessing} />
            )}
          </div>

          {/* Controls */}
          <div className="flex justify-center pb-8 z-10 w-full px-6">
            <div className="glass-card p-2 rounded-full flex items-center shadow-xl shadow-indigo-500/10">
              <VoiceRecorder onRecordingComplete={handleRecordingComplete} isProcessing={isProcessing} />
            </div>
          </div>

        </main>
      </div>
    </div>
  );
}

export default App;
