import React, { useEffect, useState } from 'react';
import { API_BASE_URL } from '../services/api';
import { Bot, ChevronDown } from 'lucide-react';

interface AgentSelectorProps {
    selectedAgent: string;
    onSelectAgent: (agent: string) => void;
}

export const AgentSelector: React.FC<AgentSelectorProps> = ({ selectedAgent, onSelectAgent }) => {
    const [agents, setAgents] = useState<string[]>([]);
    const [isOpen, setIsOpen] = useState(false);

    useEffect(() => {
        fetch(`${API_BASE_URL}/agents`)
            .then(res => res.json())
            .then(data => setAgents(data.agents))
            .catch(err => console.error("Failed to fetch agents", err));
    }, []);

    return (
        <div className="relative z-50">
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="glass-card flex items-center gap-3 px-6 py-3 min-w-[240px] text-left hover:bg-slate-800/50 transition-colors"
            >
                <div className="p-2 rounded-full bg-indigo-500/20 text-indigo-400">
                    <Bot size={20} />
                </div>
                <div className="flex-1">
                    <p className="text-xs text-slate-400 font-medium uppercase tracking-wider">Active Agent</p>
                    <p className="font-semibold text-white capitalize">{selectedAgent.replace('_', ' ')}</p>
                </div>
                <ChevronDown size={18} className={`text-slate-400 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
            </button>

            {isOpen && (
                <div className="absolute top-full left-0 right-0 mt-2 glass-card overflow-hidden animate-in fade-in zoom-in-95 duration-200">
                    {agents.map(agent => (
                        <button
                            key={agent}
                            onClick={() => {
                                onSelectAgent(agent);
                                setIsOpen(false);
                            }}
                            className="w-full text-left px-4 py-3 hover:bg-white/5 transition-colors text-sm text-slate-200 capitalize border-b border-slate-700/50 last:border-0"
                        >
                            {agent.replace('_', ' ')}
                        </button>
                    ))}
                </div>
            )}
        </div>
    );
};
