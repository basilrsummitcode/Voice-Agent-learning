import React, { useState, useRef } from 'react';
import { Mic, Square, Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';

interface VoiceRecorderProps {
    onRecordingComplete: (audioBlob: Blob) => void;
    isProcessing: boolean;
}

export const VoiceRecorder: React.FC<VoiceRecorderProps> = ({ onRecordingComplete, isProcessing }) => {
    const [isRecording, setIsRecording] = useState(false);
    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const chunksRef = useRef<Blob[]>([]);

    const startRecording = async () => {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

            // Prefer audio/webm;codecs=opus, fallback to audio/webm
            let mimeType = 'audio/webm;codecs=opus';
            if (!MediaRecorder.isTypeSupported(mimeType)) {
                mimeType = 'audio/webm';
                if (!MediaRecorder.isTypeSupported(mimeType)) {
                    alert("Your browser does not support audio/webm recording. Please use Chrome or Edge.");
                    return;
                }
            }

            console.log("Using MIME type:", mimeType);
            const mediaRecorder = new MediaRecorder(stream, { mimeType });
            mediaRecorderRef.current = mediaRecorder;
            chunksRef.current = [];

            mediaRecorder.ondataavailable = (e) => {
                if (e.data.size > 0) {
                    chunksRef.current.push(e.data);
                }
            };

            mediaRecorder.onstop = () => {
                const blob = new Blob(chunksRef.current, { type: mimeType });
                console.log("Audio recording complete. Blob size:", blob.size, "Type:", blob.type);
                onRecordingComplete(blob);
                stream.getTracks().forEach(track => track.stop());
            };

            mediaRecorder.start();
            setIsRecording(true);
        } catch (err) {
            console.error("Error accessing microphone:", err);
            alert("Could not access microphone. Please enable permissions.");
        }
    };

    const stopRecording = () => {
        if (mediaRecorderRef.current && isRecording) {
            mediaRecorderRef.current.stop();
            setIsRecording(false);
        }
    };

    return (
        <div className="flex justify-center items-center py-8">
            <button
                onClick={isRecording ? stopRecording : startRecording}
                disabled={isProcessing}
                className={`
                    relative group flex items-center justify-center w-20 h-20 rounded-full transition-all duration-300
                    ${isProcessing
                        ? 'bg-slate-700 cursor-not-allowed'
                        : isRecording
                            ? 'bg-red-500 hover:bg-red-600 shadow-[0_0_30px_rgba(239,68,68,0.5)]'
                            : 'bg-indigo-500 hover:bg-indigo-600 shadow-[0_0_30px_rgba(99,102,241,0.5)]'
                    }
                `}
            >
                {/* Ripple Effect when recording */}
                {isRecording && (
                    <span className="absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75 animate-ping"></span>
                )}

                <div className="relative z-10 text-white">
                    {isProcessing ? (
                        <Loader2 size={32} className="animate-spin" />
                    ) : isRecording ? (
                        <Square size={28} fill="currentColor" />
                    ) : (
                        <Mic size={32} />
                    )}
                </div>
            </button>

            {isRecording && (
                <div className="absolute mt-32 text-red-400 font-medium animate-pulse">
                    Recording...
                </div>
            )}
        </div>
    );
};
