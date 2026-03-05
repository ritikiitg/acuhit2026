
import React, { useState } from 'react';
import { X, Sparkles, Send, Loader2, FileText } from 'lucide-react';
import { generateExecutiveSummary, askMedicalAssistant } from '../../services/geminiService';

interface AIAssistantModalProps {
  isOpen: boolean;
  onClose: () => void;
  dashboardData: any;
}

const AIAssistantModal: React.FC<AIAssistantModalProps> = ({ isOpen, onClose, dashboardData }) => {
  const [activeTab, setActiveTab] = useState<'summary' | 'chat'>('summary');
  const [summary, setSummary] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [chatInput, setChatInput] = useState('');
  const [chatHistory, setChatHistory] = useState<{role: 'user' | 'ai', text: string}[]>([]);

  const handleGenerateSummary = async () => {
    setLoading(true);
    const result = await generateExecutiveSummary(dashboardData.stats, dashboardData.patients);
    setSummary(result);
    setLoading(false);
  };

  const handleSendMessage = async () => {
    if (!chatInput.trim()) return;
    const userMsg = chatInput;
    setChatInput('');
    setChatHistory(prev => [...prev, { role: 'user', text: userMsg }]);
    
    // Simulate thinking or actually call API
    const aiMsg = await askMedicalAssistant(userMsg, JSON.stringify(dashboardData.stats));
    
    setChatHistory(prev => [...prev, { role: 'ai', text: aiMsg }]);
  };

  // Helper function to format text with bold markdown (**text**)
  const renderFormattedText = (text: string) => {
    if (!text) return null;
    return text.split('**').map((part, index) => 
      index % 2 === 1 ? (
        <strong key={index} className="font-bold text-slate-900 dark:text-white">
          {part}
        </strong>
      ) : (
        <span key={index}>{part}</span>
      )
    );
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div className="bg-white dark:bg-slate-900 rounded-2xl shadow-2xl w-full max-w-2xl overflow-hidden flex flex-col max-h-[85vh] transition-colors duration-300">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-6 flex justify-between items-center text-white">
          <div className="flex items-center gap-3">
            <div className="bg-white/20 p-2 rounded-lg">
              <Sparkles size={24} className="text-yellow-300" />
            </div>
            <div>
              <h2 className="text-xl font-bold">Meri Sewa AI Assistant</h2>
              <p className="text-blue-100 text-xs opacity-90">Powered by Gemini 2.5 Flash</p>
            </div>
          </div>
          <button onClick={onClose} className="hover:bg-white/20 p-2 rounded-full transition-colors">
            <X size={20} />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-slate-100 dark:border-slate-800">
          <button 
            onClick={() => setActiveTab('summary')}
            className={`flex-1 py-4 text-sm font-medium transition-colors ${activeTab === 'summary' ? 'text-blue-600 border-b-2 border-blue-600 dark:text-blue-400 dark:border-blue-400' : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800'}`}
          >
            Executive Summary
          </button>
          <button 
            onClick={() => setActiveTab('chat')}
            className={`flex-1 py-4 text-sm font-medium transition-colors ${activeTab === 'chat' ? 'text-blue-600 border-b-2 border-blue-600 dark:text-blue-400 dark:border-blue-400' : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800'}`}
          >
            Ask Assistant
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6 bg-slate-50 dark:bg-slate-950 min-h-[300px]">
          {activeTab === 'summary' ? (
            <div className="space-y-6">
              {!summary ? (
                <div className="text-center py-10">
                   <div className="bg-blue-100 dark:bg-blue-900/30 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                     <FileText size={32} className="text-blue-600 dark:text-blue-400" />
                   </div>
                   <h3 className="text-slate-800 dark:text-white font-bold mb-2">Generate Daily Report</h3>
                   <p className="text-slate-500 dark:text-slate-400 text-sm mb-6 max-w-xs mx-auto">
                     Let AI analyze your patient flow, bed occupancy, and revenue trends to provide a quick morning brief.
                   </p>
                   <button 
                    onClick={handleGenerateSummary}
                    disabled={loading}
                    className="bg-blue-600 text-white px-6 py-3 rounded-xl font-medium shadow-lg shadow-blue-200 dark:shadow-none hover:bg-blue-700 transition-all flex items-center gap-2 mx-auto disabled:opacity-70"
                   >
                     {loading ? <Loader2 className="animate-spin" size={20} /> : <Sparkles size={20} />}
                     {loading ? 'Analyzing Data...' : 'Generate Insights'}
                   </button>
                </div>
              ) : (
                <div className="prose prose-slate dark:prose-invert max-w-none">
                  <div className="bg-white dark:bg-slate-900 p-6 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
                    <h3 className="text-lg font-bold text-slate-800 dark:text-white mb-4 flex items-center gap-2">
                      <Sparkles size={18} className="text-blue-600 dark:text-blue-400" />
                      AI Analysis Report
                    </h3>
                    <div className="whitespace-pre-line text-slate-600 dark:text-slate-300 leading-relaxed text-sm">
                      {renderFormattedText(summary)}
                    </div>
                    <div className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-800 flex justify-end">
                      <button 
                        onClick={() => setSummary('')}
                        className="text-sm text-blue-600 hover:text-blue-800 dark:text-blue-400 dark:hover:text-blue-300 font-medium"
                      >
                        Generate New Report
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="flex flex-col h-full h-[300px]">
              <div className="flex-1 overflow-y-auto space-y-4 pr-2">
                {chatHistory.length === 0 && (
                   <div className="text-center text-slate-400 text-sm py-10">
                     Ask questions like "Which department is busiest?" or "How many surgeries today?"
                   </div>
                )}
                {chatHistory.map((msg, idx) => (
                  <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                      msg.role === 'user' 
                        ? 'bg-blue-600 text-white rounded-br-none' 
                        : 'bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-200 rounded-bl-none shadow-sm'
                    }`}>
                      {renderFormattedText(msg.text)}
                    </div>
                  </div>
                ))}
              </div>
              <div className="mt-4 flex gap-2">
                <input
                  type="text"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
                  placeholder="Ask about your dashboard..."
                  className="flex-1 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-slate-800 dark:text-white placeholder:text-slate-400"
                />
                <button 
                  onClick={handleSendMessage}
                  className="bg-blue-600 text-white p-2 rounded-xl hover:bg-blue-700 transition-colors"
                >
                  <Send size={20} />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AIAssistantModal;
