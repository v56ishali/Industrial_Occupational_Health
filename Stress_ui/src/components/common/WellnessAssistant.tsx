import React, { useState } from 'react';
import {
  Bot,
  X,
  Send,
  Sparkles,
  Shield,
  Activity,
  ChevronRight
} from 'lucide-react';
import { useMonitoring } from '../../context/MonitoringContext';

export const WellnessAssistant: React.FC = () => {
  const { stats, cameras, alerts } = useMonitoring();
  const [isOpen, setIsOpen] = useState(false);
  const [inputQuery, setInputQuery] = useState('');
  const [messages, setMessages] = useState<Array<{ sender: 'user' | 'assistant'; text: string }>>([
    {
      sender: 'assistant',
      text: 'Hello. I can assist with queries on live camera monitoring, stress indicators, and active alerts across the facility.'
    }
  ]);

  const quickPrompts = [
    'How many cameras are currently active?',
    'What is the current stress distribution?',
    'Which zone has the most alerts?',
    "Show today's monitoring summary.",
    'Explain person ID-03 reading',
    'Explain alert #1'
  ];

  const handleSend = (queryText?: string) => {
    const query = queryText || inputQuery;
    if (!query.trim()) return;

    const userMsg = query.trim();
    setInputQuery('');
    setMessages((prev) => [...prev, { sender: 'user', text: userMsg }]);

    setTimeout(() => {
      let reply = '';
      const q = userMsg.toLowerCase();

      if (q.includes('camera') || q.includes('active')) {
        reply = `There are currently ${stats.onlineCameras} of ${stats.totalCameras} cameras online and streaming across ${cameras.length} configured zones.`;
      } else if (q.includes('distribution') || q.includes('normal') || q.includes('acute') || q.includes('chronic')) {
        reply = `Current breakdown across ${stats.totalMonitored} monitored subjects: ${stats.normalCount} Normal (< 33), ${stats.acuteCount} Acute (33-65.9), and ${stats.chronicCount} Chronic (≥ 66). Average index: ${stats.avgStressScore}/100.`;
      } else if (q.includes('alert') && (q.includes('zone') || q.includes('most'))) {
        reply = `There are ${stats.activeAlertsCount} active alert notifications. The Open Workspace currently has the highest evaluation count.`;
      } else if (q.includes('id-03') || q.includes('reading')) {
        reply = `Person ID-03 in CAM-01 (Open Workspace) is currently exhibiting a Normal stress indicator (Score 28, HR 72 BPM, HRV 48 ms, Neutral affect).`;
      } else if (q.includes('alert #1') || q.includes('explain alert')) {
        reply = `Alert #1 (Persistent stress-related indicator) was flagged for subject ID-04 in CAM-01 due to sustained elevated physiological tension and lowered HRV over 3 consecutive evaluation intervals.`;
      } else if (q.includes('summary') || q.includes('today')) {
        reply = `Today's Summary: ${stats.totalMonitored} subjects monitored across ${stats.onlineCameras} active cameras. Overall stress indicator distribution is ${Math.round((stats.normalCount / (stats.totalMonitored || 1)) * 100)}% baseline.`;
      } else {
        reply = `Monitoring data indicates ${stats.totalMonitored} subjects active across ${stats.onlineCameras} cameras with ${stats.activeAlertsCount} active alerts. All indicators are non-diagnostic.`;
      }

      setMessages((prev) => [...prev, { sender: 'assistant', text: reply }]);
    }, 350);
  };

  return (
    <div className="fixed bottom-5 right-5 z-40">
      {/* Small Circular Floating Button */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="w-11 h-11 bg-teal-600 hover:bg-teal-700 text-white rounded-full shadow-lg hover:shadow-xl transition-all flex items-center justify-center group focus:outline-hidden"
          title="Open Assistant"
        >
          <Bot className="w-5 h-5 text-white transition-transform group-hover:scale-110" />
        </button>
      )}

      {/* Compact Chat Panel */}
      {isOpen && (
        <div className="w-80 sm:w-96 bg-white rounded-2xl shadow-2xl border border-slate-200 overflow-hidden flex flex-col h-[460px] animate-in slide-in-from-bottom-4 duration-150">
          {/* Header */}
          <div className="px-4 py-3 bg-slate-900 text-white flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="p-1.5 rounded-lg bg-teal-600 text-white">
                <Bot className="w-4 h-4" />
              </div>
              <div>
                <h4 className="text-xs font-bold text-white">Assistant</h4>
                <p className="text-[10px] text-slate-400">Monitoring Copilot</p>
              </div>
            </div>

            <button
              onClick={() => setIsOpen(false)}
              className="p-1 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {/* Chat Messages */}
          <div className="flex-1 p-3.5 overflow-y-auto space-y-2.5 text-xs">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div
                  className={`p-2.5 rounded-xl max-w-[85%] leading-relaxed ${
                    msg.sender === 'user'
                      ? 'bg-teal-600 text-white rounded-br-none shadow-xs'
                      : 'bg-slate-100 text-slate-800 rounded-bl-none border border-slate-200/70'
                  }`}
                >
                  {msg.text}
                </div>
              </div>
            ))}

            {/* Quick Prompts */}
            <div className="pt-2 space-y-1.5">
              <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider block">
                Quick Questions
              </span>
              <div className="flex flex-wrap gap-1.5">
                {quickPrompts.map((prompt) => (
                  <button
                    key={prompt}
                    onClick={() => handleSend(prompt)}
                    className="text-left text-[11px] px-2.5 py-1.5 bg-slate-50 hover:bg-teal-50 hover:text-teal-800 hover:border-teal-200 border border-slate-200 rounded-lg transition-colors text-slate-700"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Input Bar */}
          <div className="p-3 border-t border-slate-100 bg-slate-50/70">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSend();
              }}
              className="flex items-center gap-2"
            >
              <input
                type="text"
                placeholder="Ask about cameras, stress, alerts..."
                value={inputQuery}
                onChange={(e) => setInputQuery(e.target.value)}
                className="flex-1 px-3 py-1.5 text-xs bg-white border border-slate-200 rounded-lg focus:outline-hidden focus:border-teal-600 text-slate-900"
              />
              <button
                type="submit"
                className="p-2 bg-teal-600 hover:bg-teal-700 text-white rounded-lg transition-colors shadow-xs"
              >
                <Send className="w-3.5 h-3.5" />
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
