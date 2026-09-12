"use client";
import { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Send, User, CheckCircle2, ExternalLink, Trash2, Landmark } from 'lucide-react';
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import LoadingDots from '@/components/loadingDots';
import { sendMessage, clearChatHistory } from '@/lib/api';

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
  sources: any[];
}

export default function ChatPage() {
  const router = useRouter();
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const sessionIdRef = useRef<string>('default');

  useEffect(() => {
    // Per-browser chat session id so histories are isolated between users/tabs.
    let sid = sessionStorage.getItem('chatSessionId');
    if (!sid) {
      sid = (typeof crypto !== 'undefined' && crypto.randomUUID)
        ? crypto.randomUUID()
        : `sess-${Date.now()}-${Math.random().toString(36).slice(2)}`;
      sessionStorage.setItem('chatSessionId', sid);
    }
    sessionIdRef.current = sid;

    setMessages([
      {
        id: 'welcome-msg',
        text: "नमस्ते! **Sarkari Sathi** मा स्वागत छ। म तपाईंलाई सरकारी कागजात प्रक्रियाहरूमा मद्दत गर्न यहाँ छु।\n\nWelcome! I'm here to help you with government document procedures. How can I assist you today?",
        sender: 'bot',
        timestamp: new Date(),
        sources: []
      }
    ]);

    const initialQuestion = sessionStorage.getItem('initialQuestion');
    if (initialQuestion) {
      sessionStorage.removeItem('initialQuestion');
      setInputValue(initialQuestion);
      setTimeout(() => {
        handleSendMessage(initialQuestion);
      }, 500);
    }
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const adjustTextareaHeight = () => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = `${Math.min(textarea.scrollHeight, 120)}px`;
    }
  };

  const handleSendMessage = async (messageText?: string) => {
    const textToSend = typeof messageText === 'string' ? messageText : inputValue.trim();
    if (textToSend === '') return;

    const userMessage: Message = {
      id: `user-${Date.now()}`,
      text: textToSend,
      sender: 'user',
      timestamp: new Date(),
      sources: []
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    if (textareaRef.current) {
      textareaRef.current.style.height = '48px';
    }

    try {
      const data = await sendMessage(textToSend, sessionIdRef.current);

      const botMessage: Message = {
        id: `bot-${Date.now()}`,
        text: data.reply || "माफ गर्नुहोला, प्रतिक्रिया प्राप्त हुन सकेन।",
        sender: 'bot',
        timestamp: new Date(),
        sources: data.sources || []
      };
      
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        text: "⚠️ सर्भरसँग जडान हुन सकेन। (Connection Failed)",
        sender: 'bot',
        timestamp: new Date(),
        sources: []
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleClearChat = async () => {
    if (confirm('के तपाईं च्याट ईतिहास मेटाउन चाहनुहुन्छ?')) {
      try {
        await clearChatHistory(sessionIdRef.current);
        window.location.reload();
      } catch (error) {
        console.error("Failed to clear chat history:", error);
      }
    }
  };

  return (
    <div className="flex flex-col h-screen bg-[#FDFCFB] selection:bg-red-50">
      {/* 🇳🇵 Flag Top Border */}
      <div className="h-1.5 w-full bg-gradient-to-r from-[#003893] via-[#DC143C] to-[#003893] shrink-0" />

      {/* Header */}
      <header className="bg-white/80 backdrop-blur-xl border-b border-slate-200/60 px-6 py-4 shrink-0 z-10">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-4 cursor-pointer group" onClick={() => router.push('/')}>
            <div className="bg-[#DC143C] rounded-xl p-2.5 shadow-lg shadow-red-200/50 group-hover:scale-105 transition-transform">
              <Landmark className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-black text-[#003893] tracking-tighter flex items-center gap-2 leading-none">
                Sarkari Sathi
                <span className="text-lg">🇳🇵</span>
              </h1>
              <p className="text-[9px] font-black text-[#DC143C] uppercase tracking-[0.3em] mt-1">Bilingual AI Assistant</p>
            </div>
          </div>
          
          <div className="flex items-center gap-3">
            <button
              onClick={handleClearChat}
              className="flex items-center gap-2 px-4 py-2 text-xs font-bold text-slate-500 hover:text-[#DC143C] hover:bg-red-50 rounded-full transition-all border border-transparent hover:border-red-100"
            >
              <Trash2 className="w-4 h-4" />
              <span className="hidden sm:inline">Clear History</span>
            </button>
            <div className="h-8 w-px bg-slate-200 hidden sm:block" />
            <div className="flex items-center gap-2 text-[#003893] bg-blue-50 px-4 py-2 rounded-full border border-blue-100 shadow-sm">
              <div className="w-1.5 h-1.5 rounded-full bg-[#003893] animate-pulse" />
              <span className="text-[10px] font-black uppercase tracking-widest">Verified Sources</span>
            </div>
          </div>
        </div>
      </header>

      {/* Chat Area */}
      <main className="flex-1 overflow-y-auto px-4 py-10 scroll-smooth relative bg-[url('https://www.transparenttextures.com/patterns/natural-paper.png')]">
        {/* Subtle Background Mandala */}
        <div className="fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-[url('https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Mandala_12.svg/1024px-Mandala_12.svg.png')] bg-contain bg-no-repeat opacity-[0.02] pointer-events-none" />

        <div className="max-w-4xl mx-auto space-y-10 relative z-10">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex items-start gap-4 ${message.sender === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
            >
              {/* Avatar */}
              <div className={`flex-shrink-0 w-10 h-10 rounded-2xl flex items-center justify-center shadow-lg transition-transform hover:scale-105
                ${message.sender === 'bot' 
                  ? 'bg-[#003893] text-white shadow-blue-100' 
                  : 'bg-white border border-slate-200 text-slate-600 shadow-slate-100'}`}>
                {message.sender === 'bot' ? <Landmark size={20} /> : <User size={20} />}
              </div>

              {/* Bubble Container */}
              <div className={`flex flex-col ${message.sender === 'user' ? 'items-end' : 'items-start'} max-w-[85%] sm:max-w-[75%]`}>
                <div className={`rounded-[2.5rem] px-6 py-5 shadow-sm leading-relaxed relative group ${
                    message.sender === 'bot'
                      ? 'bg-white border border-slate-100 text-slate-800 rounded-tl-none shadow-blue-900/5'
                      : 'bg-[#DC143C] text-white rounded-tr-none shadow-red-200/40'
                  }`}
                >
                  {message.sender === 'bot' ? (
                    <div className="prose prose-slate prose-sm max-w-none prose-headings:text-[#003893] prose-strong:text-slate-900 prose-strong:font-black prose-a:text-[#DC143C] prose-li:marker:text-[#003893]">
                      <Markdown remarkPlugins={[remarkGfm]}>
                        {message.text}
                      </Markdown>
                    </div>
                  ) : (
                    <p className="text-sm font-bold whitespace-pre-wrap">{message.text}</p>
                  )}

                  {/* Sources Section - Refined */}
                  {message.sender === 'bot' && message.sources && message.sources.length > 0 && (
                    <div className="mt-6 pt-5 border-t border-slate-100/80">
                      <div className="flex items-center gap-2 mb-3">
                         <div className="w-4 h-4 rounded-full bg-blue-50 flex items-center justify-center">
                            <CheckCircle2 size={10} className="text-[#003893]" />
                         </div>
                         <p className="text-[10px] font-black text-slate-400 uppercase tracking-[0.2em]">आधिकारिक स्रोतहरू (Verified Sources)</p>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {message.sources.map((source, idx) => (
                          <a
                            key={idx}
                            href={source.source_link || '#'}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-2 text-[10px] font-black bg-slate-50 text-[#003893] px-4 py-2 rounded-xl border border-slate-100 hover:bg-[#003893] hover:text-white hover:border-[#003893] transition-all duration-300 transform hover:-translate-y-0.5 shadow-sm"
                          >
                            <ExternalLink size={10} />
                            {source.source_type || 'View Document'}
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
                
                {/* Timestamp */}
                <div className="flex items-center gap-2 mt-2.5 px-3">
                   <div className={`w-1 h-1 rounded-full ${message.sender === 'bot' ? 'bg-blue-300' : 'bg-red-300'}`} />
                   <span className="text-[9px] font-black text-slate-400 uppercase tracking-widest">
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </div>
            </div>
          ))}

          {/* Loading State */}
          {isLoading && (
            <div className="flex items-start gap-4">
               <div className="w-10 h-10 rounded-2xl bg-[#003893] flex items-center justify-center text-white shadow-lg animate-pulse">
                  <Landmark size={20} />
               </div>
               <div className="bg-white border border-slate-100 rounded-[2.5rem] rounded-tl-none px-8 py-5 shadow-sm shadow-blue-900/5">
                  <LoadingDots />
               </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </main>

      {/* Input Area */}
      <footer className="bg-white border-t border-slate-200/60 p-6 sm:p-8 shrink-0 relative z-20">
        <div className="max-w-4xl mx-auto">
          <div className="relative flex items-end gap-3 bg-slate-50 border border-slate-200 rounded-[2.5rem] p-3 focus-within:ring-4 focus-within:ring-[#003893]/5 focus-within:border-[#003893]/20 transition-all shadow-inner">
            <textarea
              ref={textareaRef}
              rows={1}
              value={inputValue}
              onChange={(e) => {
                setInputValue(e.target.value);
                adjustTextareaHeight();
              }}
              onKeyDown={handleKeyPress}
              placeholder="तपाईंको प्रश्न यहाँ लेख्नुहोस्... (Ask your question)"
              className="flex-1 bg-transparent border-none focus:ring-0 resize-none py-3 pl-5 text-sm text-slate-700 max-h-32 placeholder:text-slate-400 font-bold leading-relaxed"
            />
            <button
              onClick={() => handleSendMessage()}
              disabled={!inputValue.trim() || isLoading}
              className="bg-[#DC143C] hover:bg-[#b81032] disabled:bg-slate-300 text-white p-4 rounded-[1.5rem] transition-all shadow-xl shadow-red-200 disabled:shadow-none shrink-0 group hover:scale-105 active:scale-95"
            >
              <Send size={20} className="group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
            </button>
          </div>
          <div className="flex flex-col sm:flex-row items-center justify-between gap-2 mt-5 px-4">
             <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest text-center">
                Sarkari Sathi : Making Government Simple 🇳🇵
             </p>
             <p className="text-[9px] font-bold text-[#DC143C]/60 bg-red-50 px-3 py-1 rounded-full text-center">
                Sarkari Sathi ले त्रुटिहरू गर्न सक्छ। आधिकारिक कामका लागि सरकारी कागजातहरू पुन: जाँच गर्नुहोस्।🇳🇵
             </p>
          </div>
        </div>
      </footer>
    </div>
  );
}