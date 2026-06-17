import React, { useState, useRef, useEffect } from 'react';
import { Send, Terminal, BarChart2, Lightbulb, MessageSquare, ShieldAlert, Sparkles, HelpCircle } from 'lucide-react';
import ChartRenderer from './ChartRenderer';

const QUICK_PROMPTS = [
  "Show top 5 products by revenue.",
  "Which regions generated the highest sales?",
  "What campaigns delivered the highest ROI?",
  "Show me products at risk of stockout.",
  "Which promotion types increased sales the most?"
];

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: "Hello! I'm your AI Sales & Inventory Copilot. Ask me any business intelligence questions about products, sales performance, store regions, marketing campaign ROIs, or inventory status. How can I help you today?",
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [showSql, setShowSql] = useState({}); // Track expanded SQL reasoning for each message
  
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const toggleSql = (index) => {
    setShowSql(prev => ({ ...prev, [index]: !prev[index] }));
  };

  const handleSend = async (textToSend) => {
    const queryText = textToSend || input;
    if (!queryText.trim()) return;

    if (!textToSend) {
      setInput('');
    }

    // Add user message
    const userMessage = { role: 'user', content: queryText };
    setMessages(prev => [...prev, userMessage]);
    setLoading(true);

    // Prepare history payload for FastAPI
    // Map role 'user' and 'assistant' to list
    const historyPayload = messages.map(msg => ({
      role: msg.role,
      content: typeof msg.content === 'string' ? msg.content : (msg.executive_summary || "")
    }));

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: queryText,
          history: historyPayload
        })
      });

      const data = await response.json();

      if (data.success) {
        setMessages(prev => [...prev, {
          role: 'assistant',
          sql_query: data.sql_query,
          explanation: data.explanation,
          raw_results: data.raw_results,
          chart_config: data.chart_config,
          insights: data.insights,
          executive_summary: data.executive_summary
        }]);
      } else {
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: `Sorry, I encountered an error while processing your request.`,
          error: data.error,
          sql_query: data.sql_query
        }]);
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: "I couldn't reach the backend server. Please verify the backend API is running locally or deployed properly."
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSend();
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-100px)] lg:h-[calc(100vh-80px)]">
      {/* Header */}
      <div className="flex justify-between items-center px-6 py-4 border-b border-darkBorder bg-darkCard/50">
        <div className="flex items-center space-x-3">
          <div className="bg-indigoPrimary/10 p-2 rounded-lg text-indigoPrimary">
            <MessageSquare className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-1.5">
              Chat Copilot <Sparkles className="w-4 h-4 text-cyanSecondary animate-pulse" />
            </h2>
            <p className="text-xs text-slate-400">Conversational Business Intelligence Engine</p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, index) => (
          <div 
            key={index} 
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`max-w-[85%] lg:max-w-[70%] rounded-xl p-4 ${
              msg.role === 'user' 
                ? 'chat-bubble-user text-slate-50 shadow-lg' 
                : 'chat-bubble-assistant text-slate-300 shadow-xl'
            }`}>
              
              {/* Text content */}
              {msg.content && <p className="text-sm leading-relaxed whitespace-pre-line">{msg.content}</p>}

              {/* Executive Summary */}
              {msg.executive_summary && (
                <div className="space-y-1 mb-3">
                  <span className="text-xs font-semibold tracking-wider text-indigoPrimary flex items-center gap-1">
                    <Sparkles className="w-3 h-3 text-cyanSecondary" /> EXECUTIVE SUMMARY
                  </span>
                  <p className="text-sm font-medium text-slate-100 bg-indigoPrimary/5 border-l-2 border-indigoPrimary p-2.5 rounded-r-lg">
                    {msg.executive_summary}
                  </p>
                </div>
              )}

              {/* SQL Collapsible */}
              {msg.sql_query && (
                <div className="mt-3 border border-darkBorder/60 bg-darkBg/50 rounded-lg overflow-hidden">
                  <button 
                    onClick={() => toggleSql(index)}
                    className="w-full px-3 py-2 flex justify-between items-center text-xs text-slate-400 hover:bg-darkBorder/40 transition-colors"
                  >
                    <span className="flex items-center gap-1.5 font-mono">
                      <Terminal className="w-3.5 h-3.5 text-cyanSecondary" /> 
                      {showSql[index] ? 'Hide generated SQL' : 'View execution query'}
                    </span>
                    <span className="text-[10px] bg-darkBorder px-1.5 py-0.5 rounded text-slate-300">
                      {msg.raw_results ? `${msg.raw_results.length} rows` : '0 rows'}
                    </span>
                  </button>
                  {showSql[index] && (
                    <div className="p-3 border-t border-darkBorder/40 space-y-2 bg-darkBg">
                      <p className="text-xs text-slate-400 italic font-medium">💡 {msg.explanation}</p>
                      <pre className="text-xs p-2.5 rounded bg-black/40 text-cyanSecondary overflow-x-auto font-mono whitespace-pre-wrap select-all">
                        {msg.sql_query}
                      </pre>
                    </div>
                  )}
                </div>
              )}

              {/* Chart Renderer */}
              {msg.chart_config && msg.raw_results && (
                <div className="mt-4">
                  <ChartRenderer config={msg.chart_config} data={msg.raw_results} />
                </div>
              )}

              {/* Insights bullet points */}
              {msg.insights && msg.insights.length > 0 && (
                <div className="mt-4 space-y-2">
                  <span className="text-xs font-semibold tracking-wider text-cyanSecondary flex items-center gap-1">
                    <Lightbulb className="w-3.5 h-3.5 text-cyanSecondary" /> KEY FINDINGS & STRATEGY
                  </span>
                  <ul className="space-y-1.5">
                    {msg.insights.map((insight, idx) => (
                      <li key={idx} className="text-xs text-slate-300 flex items-start gap-2 bg-slate-900/30 p-2 rounded border border-darkBorder/40">
                        <span className="w-1.5 h-1.5 bg-cyanSecondary rounded-full mt-1.5 shrink-0" />
                        <span>{insight}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Database Error Handling */}
              {msg.error && (
                <div className="mt-3 p-3 bg-rose-500/10 border border-rose-500/20 text-rose-400 rounded-lg space-y-1">
                  <div className="flex items-center gap-1.5 text-xs font-bold">
                    <ShieldAlert className="w-4 h-4 text-rose-500" /> DATABASE ERROR
                  </div>
                  <p className="text-xs font-mono">{msg.error}</p>
                </div>
              )}

            </div>
          </div>
        ))}

        {/* Loading Indicator */}
        {loading && (
          <div className="flex justify-start">
            <div className="chat-bubble-assistant rounded-xl p-4 shadow-xl flex items-center space-x-2">
              <span className="text-xs text-slate-400 font-mono flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-indigoPrimary animate-spin" />
                Synthesizing SQL & insights...
              </span>
              <div className="flex space-x-1">
                <div className="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <div className="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <div className="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Quick Prompts (only show when not loading) */}
      {!loading && messages.length === 1 && (
        <div className="px-6 pb-2">
          <div className="flex items-center gap-1.5 text-xs text-slate-400 mb-2">
            <HelpCircle className="w-3.5 h-3.5 text-indigoPrimary" /> Quick suggestions:
          </div>
          <div className="flex flex-wrap gap-2">
            {QUICK_PROMPTS.map((prompt, idx) => (
              <button
                key={idx}
                onClick={() => handleSend(prompt)}
                className="text-xs px-3 py-1.5 rounded-full border border-darkBorder bg-darkCard/40 hover:bg-indigoPrimary/10 hover:border-indigoPrimary hover:text-slate-100 transition-all duration-200"
              >
                {prompt}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input box */}
      <div className="p-4 border-t border-darkBorder bg-darkCard/30 flex space-x-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="Ask a question (e.g. 'Compare carbonated drinks sales in North and South')"
          disabled={loading}
          className="flex-1 bg-darkBg text-slate-100 placeholder-slate-500 text-sm rounded-lg border border-darkBorder px-4 py-3 focus:outline-none focus:border-indigoPrimary transition-colors disabled:opacity-50"
        />
        <button
          onClick={() => handleSend()}
          disabled={loading || !input.trim()}
          className="bg-indigoPrimary hover:bg-indigoPrimary/90 disabled:opacity-40 disabled:hover:bg-indigoPrimary text-slate-50 px-4 py-3 rounded-lg flex items-center justify-center transition-colors"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};

export default ChatInterface;
