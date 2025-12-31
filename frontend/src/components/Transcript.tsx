import React, { useRef, useEffect } from 'react';
import { User, Bot } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface Message {
    id: string;
    role: 'user' | 'agent';
    text: string;
    timestamp: string;
}

interface TranscriptProps {
    messages: Message[];
    isProcessing: boolean;
}

export const Transcript: React.FC<TranscriptProps> = ({ messages, isProcessing }) => {
    const bottomRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages, isProcessing]);

    return (
        <div className="flex-1 overflow-y-auto px-4 py-6 space-y-6">
            <AnimatePresence>
                {messages.map((msg) => (
                    <motion.div
                        key={msg.id}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0 }}
                        className={`flex gap-4 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}
                    >
                        <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${msg.role === 'user'
                                ? 'bg-teal-500/20 text-teal-400'
                                : 'bg-indigo-500/20 text-indigo-400'
                            }`}>
                            {msg.role === 'user' ? <User size={20} /> : <Bot size={20} />}
                        </div>

                        <div className={`max-w-[80%] rounded-2xl p-4 glass-card ${msg.role === 'user'
                                ? 'bg-teal-500/10 border-teal-500/20'
                                : 'bg-indigo-500/10 border-indigo-500/20'
                            }`}>
                            <p className="text-slate-200 leading-relaxed">{msg.text}</p>
                            <p className="text-xs text-slate-500 mt-2 text-right">
                                {new Date(Number(msg.timestamp) * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                            </p>
                        </div>
                    </motion.div>
                ))}
            </AnimatePresence>

            {isProcessing && (
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="flex gap-4"
                >
                    <div className="w-10 h-10 rounded-full bg-indigo-500/20 text-indigo-400 flex items-center justify-center">
                        <Bot size={20} />
                    </div>
                    <div className="glass-card px-6 py-4 flex items-center gap-2">
                        <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0s' }} />
                        <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                        <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                    </div>
                </motion.div>
            )}
            <div ref={bottomRef} />
        </div>
    );
};
