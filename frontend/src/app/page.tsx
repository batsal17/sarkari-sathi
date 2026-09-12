"use client";
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { 
  FileText, 
  MessageSquare, 
  Shield, 
  Globe, 
  ArrowRight, 
  Sparkles, 
  Landmark,
  ChevronRight,
  CheckCircle,
  HelpCircle,
  ScrollText,
  Heart
} from 'lucide-react';

export default function Homepage() {
  const router = useRouter();

  const documents = [
    { name: "Passport", nameNp: "राहदानी", icon: "🛂", available: true, color: "hover:border-[#003893]/30", glow: "group-hover:shadow-blue-100" },
    { name: "Citizenship", nameNp: "नागरिकता", icon: "🏛️", available: true, color: "hover:border-[#DC143C]/30", glow: "group-hover:shadow-red-100" },
    { name: "National ID", nameNp: "राष्ट्रिय परिचयपत्र", icon: "🪪", available: false, color: "hover:border-[#003893]/30", glow: "group-hover:shadow-blue-100" },
    { name: "Birth Certificate", nameNp: "जन्मदर्ता", icon: "📜", available: false, color: "hover:border-[#DC143C]/30", glow: "group-hover:shadow-red-100" }
  ];

  const faqs = [
    { 
      en: "What documents are required for passport application?", 
      np: "राहदानी (Passport) बनाउन के के कागजात चाहिन्छ?",
      tag: "Passport",
      color: "text-blue-600 bg-blue-50"
    },
    { 
      en: "How to correct a spelling mistake in citizenship?", 
      np: "नागरिकतामा नाम वा जन्ममिति सच्याउने प्रक्रिया के हो?",
      tag: "Citizenship",
      color: "text-red-600 bg-red-50"
    },
    { 
      en: "What is the fee for a 66-page passport?", 
      np: "६६ पृष्ठको राहदानी बनाउन कति दस्तुर लाग्छ?",
      tag: "Fee",
      color: "text-amber-600 bg-amber-50"
    }
  ];

  const handleQuestionClick = (question: string) => {
    sessionStorage.setItem('initialQuestion', question);
    router.push('/chat');
  };

  return (
    <div className="min-h-screen bg-[#FDFCFB] text-slate-900 selection:bg-red-100 selection:text-red-900 overflow-x-hidden font-sans">
      
      {/* 🇳🇵 Flag Top Border */}
      <div className="h-1.5 w-full bg-gradient-to-r from-[#003893] via-[#DC143C] to-[#003893] fixed top-0 z-[60]" />

      {/* Navigation */}
      <nav className="bg-white/70 backdrop-blur-xl border-b border-slate-200/50 sticky top-1.5 z-50">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4 cursor-pointer" onClick={() => router.push('/')}>
            <div className="bg-[#DC143C] rounded-2xl p-2.5 shadow-lg shadow-red-200/50">
              <Landmark className="w-6 h-6 text-white" />
            </div>
            <div className="text-left">
              <h1 className="text-2xl font-black text-[#003893] tracking-tighter flex items-center gap-2 leading-none">
                Sarkari Sathi
                <span className="text-xl">🇳🇵</span>
              </h1>
              <p className="text-[10px] font-bold text-[#DC143C] uppercase tracking-[0.25em] mt-1">Your Digital Government Companion</p>
            </div>
          </div>
          <button 
            onClick={() => router.push('/chat')}
            className="bg-[#003893] hover:bg-[#DC143C] text-white px-7 py-2.5 rounded-full font-bold transition-all duration-300 shadow-lg text-xs uppercase tracking-widest hidden sm:block"
          >
            Start Chatting
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="max-w-6xl mx-auto px-6 pt-20 pb-24 grid lg:grid-cols-2 gap-16 items-center">
        <div className="space-y-8 text-center lg:text-left">
          <div className="inline-flex items-center gap-2.5 bg-white border border-slate-200 px-4 py-2 rounded-full text-[11px] font-bold text-[#003893] uppercase tracking-widest shadow-sm mx-auto lg:mx-0">
            <Sparkles className="w-4 h-4 text-amber-500" />
            <span>AI-Powered • Bilingual Support</span>
          </div>
          
          <h2 className="text-5xl lg:text-7xl font-black text-slate-900 leading-[1.1] tracking-tight">
            सरकारी सेवा <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#DC143C] to-[#003893]">
              अब सहज र सरल
            </span>
          </h2>
          
          <p className="text-xl text-slate-500 leading-relaxed max-w-lg mx-auto lg:mx-0 font-medium">
            Get instant answers about Government procedures. झन्झट बिना सरकारी जानकारी पाउनुहोस्।
          </p>
          
          <div className="flex flex-wrap gap-4 justify-center lg:justify-start">
            <button 
              onClick={() => router.push('/chat')}
              className="bg-[#DC143C] hover:bg-[#b81032] text-white px-8 py-4 rounded-2xl font-bold transition-all shadow-xl shadow-red-200 hover:-translate-y-1 flex items-center gap-3 text-lg group"
            >
              Start Chatting
              <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </button>
          </div>

          <div className="flex items-center justify-center lg:justify-start gap-10 pt-6">
            <div>
              <div className="text-3xl font-black text-slate-900">2</div>
              <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest text-center">Languages</div>
            </div>
            <div className="h-10 w-px bg-slate-200" />
            <div>
              <div className="text-3xl font-black text-slate-900">Official</div>
              <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest text-center">Gov Sources</div>
            </div>
            <div className="h-10 w-px bg-slate-200" />
            <div>
              <div className="text-3xl font-black text-slate-900">Free</div>
              <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest text-center">To Use</div>
            </div>
          </div>
        </div>

        {/* Chat Preview UI */}
        <div className="relative group">
          <div className="absolute -inset-4 bg-gradient-to-tr from-red-50 to-blue-50 rounded-[3rem] blur-2xl opacity-50 group-hover:opacity-100 transition-opacity" />
          <div className="bg-white rounded-[2.5rem] shadow-2xl border border-slate-200 overflow-hidden relative z-10">
            <div className="bg-gradient-to-r from-[#003893] to-[#0052d4] p-4 flex items-center justify-between">
              <div className="flex items-center gap-2 text-white">
                <MessageSquare className="w-4 h-4" />
                <span className="font-bold text-sm tracking-tight">Sarkari Sathi Chat</span>
              </div>
              <div className="flex items-center gap-1.5 bg-white/20 px-3 py-1 rounded-full text-white text-[10px] font-bold uppercase tracking-wider">
                <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                Online
              </div>
            </div>

            <div className="p-6 space-y-4 h-80 overflow-y-auto bg-[#FDFCFB]">
              <div className="flex gap-3">
                <div className="w-8 h-8 rounded-xl bg-blue-50 flex items-center justify-center shrink-0">
                  <Landmark className="w-4 h-4 text-[#003893]" />
                </div>
                <div className="bg-white rounded-2xl p-3.5 shadow-sm border border-slate-100 max-w-[80%] text-sm text-slate-700 font-medium">
                  नमस्ते! म तपाईंलाई सरकारी कागजातहरूको बारेमा मद्दत गर्न सक्छु।
                </div>
              </div>

              <div className="flex gap-3 justify-end">
                <div className="bg-[#DC143C] rounded-2xl p-3.5 shadow-md max-w-[80%] text-sm text-white font-medium">
                  राहदानीका लागि के कागजात चाहिन्छ?
                </div>
              </div>

              <div className="flex gap-3">
                <div className="w-8 h-8 rounded-xl bg-blue-50 flex items-center justify-center shrink-0">
                  <Landmark className="w-4 h-4 text-[#003893]" />
                </div>
                <div className="bg-white rounded-2xl p-3.5 shadow-sm border border-slate-100 max-w-[85%]">
                  <p className="text-sm text-slate-800 font-bold mb-2">आवश्यक कागजातहरू:</p>
                  <ul className="text-xs text-slate-600 space-y-1 list-disc list-inside font-medium">
                    <li>नागरिकताको सक्कल</li>
                    <li>राष्ट्रिय परिचयपत्र नम्बर</li>
                  </ul>
                </div>
              </div>
            </div>

            <div className="p-4 bg-slate-50 border-t border-slate-100">
              <div className="flex gap-2">
                <input type="text" placeholder="आफ्नो प्रश्न लेख्नुहोस्..." className="flex-1 px-4 py-2 rounded-xl border border-slate-200 text-sm bg-white" disabled />
                <button className="bg-[#003893] text-white p-2 rounded-xl"><ArrowRight className="w-4 h-4" /></button>
              </div>
            </div>
          </div>

          <div className="absolute -top-4 -right-4 bg-white rounded-2xl shadow-xl px-4 py-2 border border-blue-50 z-20">
            <div className="flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-green-500" />
              <span className="text-xs font-black text-[#003893]">Cited Sources</span>
            </div>
          </div>
        </div>
      </section>

      {/* Supported Documents Section - Enhanced with Mandala Watermark */}
      <section className="relative max-w-6xl mx-auto px-6 py-24 mb-12">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-[url('https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Mandala_12.svg/1024px-Mandala_12.svg.png')] bg-contain bg-no-repeat opacity-[0.03] pointer-events-none" />
        
        <div className="text-center mb-16 relative z-10">
          <p className="text-[11px] font-black text-[#DC143C] uppercase tracking-[0.5em] mb-4">Official Coverage</p>
          <h3 className="text-4xl lg:text-5xl font-black text-slate-900 mb-4 tracking-tight">हाम्रा प्रमुख सेवाहरू</h3>
          <div className="h-1.5 w-20 bg-[#003893] mx-auto rounded-full" />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8 relative z-10">
          {documents.map((doc, idx) => (
            <div
              key={idx}
              className={`bg-white/80 backdrop-blur-sm rounded-[2.5rem] p-10 text-center border border-slate-100 ${doc.color} transition-all duration-500 cursor-pointer group shadow-sm hover:shadow-2xl hover:-translate-y-3 ${doc.glow}`}
            >
              <div className="text-7xl mb-8 transform group-hover:scale-110 transition-transform duration-500 ease-out inline-block">
                {doc.icon}
              </div>
              <h5 className="font-black text-slate-900 text-2xl mb-1 tracking-tight">{doc.nameNp}</h5>
              <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-6">{doc.name}</p>
              
              {doc.available ? (
                <div className="inline-flex items-center gap-2 bg-slate-50 border border-slate-100 px-4 py-2 rounded-full group-hover:bg-white group-hover:border-slate-200 transition-all">
                  <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
                  <span className="text-[10px] font-black text-slate-600 uppercase tracking-wider">Available</span>
                </div>
              ) : (
                <div className="inline-flex items-center gap-2 bg-slate-50 border border-slate-100 px-4 py-2 rounded-full">
                  <div className="w-1.5 h-1.5 rounded-full bg-slate-300" />
                  <span className="text-[10px] font-black text-slate-400 uppercase tracking-wider">Coming Soon</span>
                </div>
              )}
            </div>
          ))}
        </div>
      </section>


      {/* Nibedan Section */}
      <section className="max-w-6xl mx-auto px-6 py-24">
        <div className="text-center mb-16">
          <p className="text-[11px] font-black text-[#DC143C] uppercase tracking-[0.5em] mb-4">Ward Office Services</p>
          <h3 className="text-4xl lg:text-5xl font-black text-slate-900 mb-4 tracking-tight">निवेदन सेवाहरू</h3>
          <p className="text-slate-500 font-medium">Generate official ward office recommendation letters instantly</p>
          <div className="h-1.5 w-20 bg-[#DC143C] mx-auto rounded-full mt-4" />
        </div>
        <div className="bg-white rounded-[2.5rem] border border-slate-100 shadow-xl overflow-hidden">
          <div className="bg-gradient-to-r from-[#0B1C35] to-[#1E3050] px-10 py-8 flex items-center gap-6">
            <div className="bg-[#C8962A] p-4 rounded-2xl">
              <ScrollText className="w-8 h-8 text-white" />
            </div>
            <div>
              <h4 className="text-white font-black text-2xl">वडा सिफारिस पत्र</h4>
              <p className="text-white/60 text-sm font-medium mt-1">Ward Office Recommendation Letter Generator</p>
            </div>
          </div>
          <div className="p-10 grid sm:grid-cols-2 gap-6">
            <button
              onClick={() => router.push("/nibedan/citizenship")}
              className="group flex items-center gap-5 p-6 rounded-2xl border-2 border-slate-100 hover:border-[#003893]/30 hover:shadow-xl transition-all text-left hover:-translate-y-1"
            >
              <div className="w-14 h-14 rounded-2xl bg-blue-50 flex items-center justify-center group-hover:bg-[#003893] transition-all shrink-0">
                <span className="text-2xl">🏛️</span>
              </div>
              <div className="flex-1">
                <h5 className="font-black text-slate-900 text-lg">नागरिकता सिफारिस</h5>
                <p className="text-slate-500 text-sm font-medium mt-1">Citizenship Recommendation Letter</p>
                <p className="text-[10px] text-[#003893] font-black uppercase tracking-widest mt-2">Generate Now →</p>
              </div>
            </button>
            <button
              onClick={() => router.push("/nibedan/marriage")}
              className="group flex items-center gap-5 p-6 rounded-2xl border-2 border-slate-100 hover:border-[#DC143C]/30 hover:shadow-xl transition-all text-left hover:-translate-y-1"
            >
              <div className="w-14 h-14 rounded-2xl bg-red-50 flex items-center justify-center group-hover:bg-[#DC143C] transition-all shrink-0">
                <Heart className="w-6 h-6 text-[#DC143C] group-hover:text-white transition-all" />
              </div>
              <div className="flex-1">
                <h5 className="font-black text-slate-900 text-lg">विवाह दर्ता सिफारिस</h5>
                <p className="text-slate-500 text-sm font-medium mt-1">Marriage Registration Recommendation Letter</p>
                <p className="text-[10px] text-[#DC143C] font-black uppercase tracking-widest mt-2">Generate Now →</p>
              </div>
            </button>
          </div>
        </div>
      </section>

      {/* FAQ Section - Enhanced as a "Digital Charter" */}
      <section className="bg-[#F8FAFC] py-32 border-y border-slate-100 relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-blue-50 rounded-full blur-[100px] opacity-50" />
        <div className="absolute bottom-0 left-0 w-64 h-64 bg-red-50 rounded-full blur-[100px] opacity-50" />
        
        <div className="max-w-4xl mx-auto px-6 relative z-10">
          <div className="flex items-center justify-center gap-3 mb-6">
            <HelpCircle className="text-[#DC143C] w-6 h-6" />
            <p className="text-[11px] font-black text-[#003893] uppercase tracking-[0.4em]">Frequently Asked Questions</p>
          </div>
          <h3 className="text-4xl lg:text-5xl font-black text-slate-900 mb-16 text-center tracking-tight">तपाईंका जिज्ञासाहरू, हाम्रा जवाफ</h3>
          
          <div className="grid gap-6">
            {faqs.map((q, idx) => (
              <button
                key={idx}
                onClick={() => handleQuestionClick(q.np)}
                className="group w-full bg-white p-8 rounded-[2.5rem] border border-slate-200 hover:border-[#003893]/20 transition-all text-left flex items-center justify-between shadow-sm hover:shadow-xl hover:shadow-blue-900/5 overflow-hidden relative"
              >
                <div className="absolute top-0 left-0 h-full w-1.5 bg-[#DC143C] transform -translate-x-full group-hover:translate-x-0 transition-transform duration-300" />
                
                <div className="space-y-4">
                  <span className={`text-[10px] font-black uppercase tracking-widest px-4 py-1.5 rounded-full ${q.color}`}>
                    {q.tag}
                  </span>
                  <h4 className="text-xl lg:text-2xl font-bold text-slate-800 leading-tight group-hover:text-[#003893] transition-colors">
                    {q.np}
                  </h4>
                  <p className="text-sm text-slate-400 font-medium italic group-hover:text-slate-500">
                    {q.en}
                  </p>
                </div>
                
                <div className="w-14 h-14 rounded-2xl bg-slate-50 border border-slate-100 flex items-center justify-center group-hover:bg-[#003893] group-hover:border-[#003893] transition-all shrink-0 ml-4">
                  <ChevronRight className="w-6 h-6 text-slate-300 group-hover:text-white group-hover:translate-x-1 transition-all" />
                </div>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-slate-900 text-white pt-24 pb-12">
        <div className="max-w-6xl mx-auto px-6 grid lg:grid-cols-4 gap-16 border-b border-white/5 pb-20 mb-10">
          <div className="lg:col-span-2 space-y-8">
            <div className="flex items-center gap-4">
               <div className="bg-[#DC143C] p-2.5 rounded-xl shadow-lg shadow-red-900/20"><Landmark size={24} /></div>
               <span className="text-3xl font-black tracking-tighter">Sarkari Sathi</span>
            </div>
            <p className="text-slate-400 text-lg leading-relaxed max-w-md font-medium">
              Simplifying the bridge between citizens and government through intelligent, bilingual digital assistance.
            </p>
          </div>
          <div className="space-y-6">
            <h5 className="text-xs font-black uppercase tracking-[0.3em] text-red-500">Service Links</h5>
            <ul className="text-sm space-y-4 text-slate-400 font-bold">
               <li className="hover:text-white transition-colors cursor-pointer flex items-center gap-2 group">
                 <div className="w-1 h-1 bg-red-500 rounded-full opacity-0 group-hover:opacity-100 transition-opacity" />
                 Nagarik App Support
               </li>
               <li className="hover:text-white transition-colors cursor-pointer flex items-center gap-2 group">
                 <div className="w-1 h-1 bg-red-500 rounded-full opacity-0 group-hover:opacity-100 transition-opacity" />
                 Passport Department
               </li>
               <li className="hover:text-white transition-colors cursor-pointer flex items-center gap-2 group">
                 <div className="w-1 h-1 bg-red-500 rounded-full opacity-0 group-hover:opacity-100 transition-opacity" />
                 DAO Procedures
               </li>
            </ul>
          </div>
          <div className="space-y-6">
            <h5 className="text-xs font-black uppercase tracking-[0.3em] text-blue-500">Contact</h5>
            <ul className="text-sm space-y-4 text-slate-400 font-bold">
               <li className="hover:text-white transition-colors cursor-pointer">About the Project</li>
               <li className="hover:text-white transition-colors cursor-pointer font-black text-[#DC143C]">Support Helpdesk</li>
            </ul>
          </div>
        </div>
        <div className="max-w-6xl mx-auto px-6 flex flex-col md:flex-row justify-between items-center gap-6 text-[11px] font-black uppercase tracking-[0.4em] text-slate-600">
          <p>© 2026 Sarkari Sathi</p>
          <div className="flex items-center gap-6">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-red-500" />
              <p>Made in Nepal 🇳🇵</p>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}