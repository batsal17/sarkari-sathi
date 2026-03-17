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
  Info
} from 'lucide-react';

export default function Homepage() {
  const router = useRouter();
  const [hoveredFeature, setHoveredFeature] = useState<number | null>(null);

  const features = [
    {
      icon: <MessageSquare className="w-5 h-5" />,
      title: "AI-Powered Chat",
      titleNp: "एआई-आधारित च्याट",
      description: "Advanced AI trained on the latest Nepali Law and Gazette.",
      color: "bg-[#DC143C]/10 text-[#DC143C]"
    },
    {
      icon: <Shield className="w-5 h-5" />,
      title: "Verified Sources",
      titleNp: "प्रमाणित स्रोतहरू",
      description: "Direct references from official government departments.",
      color: "bg-[#003893]/10 text-[#003893]"
    },
    {
      icon: <Globe className="w-5 h-5" />,
      title: "Bilingual Support",
      titleNp: "दुईभाषी समर्थन",
      description: "Seamless transitions between Nepali and English queries.",
      color: "bg-amber-100 text-amber-700"
    }
  ];

  const documents = [
    { name: "Passport", nameNp: "राहदानी", icon: "🛂" },
    { name: "Citizenship", nameNp: "नागरिकता", icon: "🏛️" },
    { name: "National ID", nameNp: "राष्ट्रिय परिचयपत्र", icon: "🪪" },
    { name: "Birth Certificate", nameNp: "जन्मदर्ता", icon: "📜" }
  ];

  const faqs = [
    { 
      en: "What documents are required for passport application?", 
      np: "राहदानी (Passport) बनाउन के के कागजात चाहिन्छ?",
      tag: "Passport" 
    },
    { 
      en: "How to correct a spelling mistake in citizenship?", 
      np: "नागरिकतामा नाम वा जन्ममिति सच्याउने प्रक्रिया के हो?",
      tag: "Citizenship" 
    },
    { 
      en: "What is the fee for a 66-page passport?", 
      np: "६६ पृष्ठको राहदानी बनाउन कति दस्तुर लाग्छ?",
      tag: "Fee" 
    }
  ];

  const handleQuestionClick = (question: string) => {
    sessionStorage.setItem('initialQuestion', question);
    router.push('/chat');
  };

  return (
    <div className="min-h-screen bg-[#FDFCFB] text-slate-900 selection:bg-red-100 selection:text-red-900 overflow-x-hidden font-sans">
      
      {/* 🇳🇵 Flag-inspired Top Border */}
      <div className="h-1.5 w-full bg-gradient-to-r from-[#003893] via-[#DC143C] to-[#003893] fixed top-0 z-[60]" />

      {/* Navigation */}
      <nav className="bg-white/70 backdrop-blur-xl border-b border-slate-200/50 sticky top-1.5 z-50">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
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
            className="bg-[#003893] hover:bg-[#DC143C] text-white px-7 py-2.5 rounded-full font-bold transition-all duration-300 shadow-lg shadow-blue-200 hover:shadow-red-200 text-xs uppercase tracking-widest hidden sm:block"
          >
            Ask a Question
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-24 pb-32">
        {/* Subtle Background Pattern */}
        <div className="absolute top-0 right-0 w-1/2 h-full bg-[radial-gradient(#e5e7eb_1px,transparent_1px)] [background-size:24px_24px] [mask-image:radial-gradient(ellipse_50%_50%_at_50%_50%,#000_70%,transparent_100%)] opacity-40 pointer-events-none" />

        <div className="max-w-6xl mx-auto px-6 grid lg:grid-cols-2 gap-16 items-center relative z-10">
          <div className="space-y-10 text-center lg:text-left">
            <div className="inline-flex items-center gap-2.5 bg-white border border-slate-200 px-4 py-2 rounded-full text-[11px] font-bold text-slate-500 uppercase tracking-widest shadow-sm">
              <Sparkles className="w-4 h-4 text-amber-500" />
              <span>Next-Gen Citizen Charter</span>
            </div>
            
            <h2 className="text-6xl lg:text-8xl font-black text-slate-900 leading-[1] tracking-tight">
              सरकारी सेवा <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#DC143C] to-[#003893]">अब सहज</span>
            </h2>
            
            <p className="text-xl text-slate-500 leading-relaxed max-w-lg mx-auto lg:mx-0">
              Instant guidance on government procedures. Navigate through bureaucracy like never before with <span className="text-[#003893] font-bold">Sarkari Sathi</span>.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-4 justify-center lg:justify-start pt-4">
              <button 
                onClick={() => router.push('/chat')}
                className="bg-[#DC143C] hover:bg-[#b81032] text-white px-10 py-5 rounded-3xl font-bold transition-all shadow-2xl shadow-red-200 hover:-translate-y-1 flex items-center justify-center gap-3 text-lg group"
              >
                सोध्न सुरु गर्नुहोस्
                <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </button>
            </div>
          </div>

          {/* Interactive UI Display */}
          <div className="relative group">
             <div className="absolute -inset-10 bg-gradient-to-tr from-red-100/50 via-transparent to-blue-100/50 rounded-full blur-3xl opacity-60" />
             <div className="relative bg-white/40 backdrop-blur-md border border-white/50 rounded-[3rem] p-4 shadow-2xl">
                <div className="bg-white rounded-[2.5rem] p-8 shadow-inner border border-slate-100">
                   <div className="flex items-center gap-4 mb-10 border-b border-slate-50 pb-6">
                      <div className="w-12 h-12 bg-blue-50 text-[#003893] rounded-2xl flex items-center justify-center"><Info size={24} /></div>
                      <div>
                         <h4 className="font-black text-slate-800 tracking-tight text-xl">जानकारी लिनुहोस्</h4>
                         <p className="text-[10px] text-slate-400 font-bold uppercase tracking-widest">Procedural Intelligence</p>
                      </div>
                   </div>
                   <div className="space-y-6">
                      <div className="flex gap-4">
                        <div className="w-2 h-2 rounded-full bg-red-400 mt-2 shrink-0 animate-pulse" />
                        <p className="text-slate-600 text-sm italic font-medium leading-relaxed">
                          "राहदानी नवीकरणको लागि पुरानो राहदानीको फोटोकपी र नागरिकता आवश्यक पर्दछ।"
                        </p>
                      </div>
                      <div className="flex gap-4">
                        <div className="w-2 h-2 rounded-full bg-blue-400 mt-2 shrink-0" />
                        <p className="text-slate-600 text-sm italic font-medium leading-relaxed">
                          "Passport renewal requires original citizenship and old passport copy."
                        </p>
                      </div>
                   </div>
                </div>
             </div>
          </div>
        </div>
      </section>

      {/* Modern Horizontal Features */}
      <section className="max-w-6xl mx-auto px-6 py-20 border-y border-slate-100 bg-white/50">
        <div className="grid md:grid-cols-3 gap-12">
          {features.map((feature, idx) => (
            <div key={idx} className="flex flex-col items-start gap-4">
              <div className={`p-4 rounded-2xl ${feature.color} shadow-sm`}>
                {feature.icon}
              </div>
              <div>
                <h4 className="text-lg font-black text-slate-900">{feature.titleNp}</h4>
                <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2">{feature.title}</p>
                <p className="text-slate-500 text-sm leading-relaxed">{feature.description}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Documents - Sophisticated Grid */}
      <section className="max-w-6xl mx-auto px-6 py-32">
        <div className="flex flex-col md:flex-row justify-between items-end mb-20 gap-6 text-center md:text-left">
          <div className="space-y-4">
            <p className="text-[11px] font-black text-[#DC143C] uppercase tracking-[0.4em]">Scope of Services</p>
            <h3 className="text-5xl font-black text-slate-900 tracking-tight">हाम्रा सेवाहरू</h3>
          </div>
          <p className="text-slate-400 text-sm max-w-xs uppercase font-bold tracking-widest">Explore various government documentations</p>
        </div>
        
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
          {documents.map((doc, idx) => (
            <div
              key={idx}
              className="bg-white rounded-[2.5rem] p-10 border border-slate-100 hover:border-red-100 transition-all cursor-pointer group shadow-sm hover:shadow-2xl hover:-translate-y-2 text-center"
            >
              <div className="text-6xl mb-6 grayscale group-hover:grayscale-0 transition-all duration-500 group-hover:scale-110">{doc.icon}</div>
              <h5 className="font-black text-slate-900 text-xl mb-1">{doc.nameNp}</h5>
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-[0.2em]">{doc.name}</p>
            </div>
          ))}
        </div>
      </section>

      {/* FAQ - Styled as a Journal */}
      <section className="bg-white py-32 border-t border-slate-100">
        <div className="max-w-3xl mx-auto px-6">
          <div className="text-center mb-16">
             <h3 className="text-4xl font-black text-slate-900 mb-4 tracking-tight">अक्सर सोधिने प्रश्नहरू</h3>
             <p className="text-slate-400 font-bold uppercase tracking-widest text-[10px]">Your concerns, explained clearly</p>
          </div>
          <div className="space-y-6">
             {faqs.map((q, idx) => (
               <button
                 key={idx}
                 onClick={() => handleQuestionClick(q.np)}
                 className="w-full bg-[#FDFCFB] hover:bg-white p-8 rounded-[2rem] border border-slate-100 hover:border-[#DC143C]/30 transition-all text-left flex items-center justify-between group shadow-sm hover:shadow-xl"
               >
                 <div className="space-y-3">
                   <span className="text-[10px] font-black text-[#003893] uppercase tracking-wider bg-blue-50 px-3 py-1 rounded-full">{q.tag}</span>
                   <h4 className="text-xl font-bold text-slate-800 leading-tight">{q.np}</h4>
                   <p className="text-sm text-slate-400 italic font-medium">{q.en}</p>
                 </div>
                 <div className="w-12 h-12 rounded-full border border-slate-100 flex items-center justify-center group-hover:bg-[#DC143C] group-hover:border-[#DC143C] transition-all">
                    <ChevronRight className="w-5 h-5 text-slate-300 group-hover:text-white transition-all" />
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
               <div className="bg-[#DC143C] p-2.5 rounded-xl"><Landmark size={24} /></div>
               <span className="text-3xl font-black tracking-tighter">Sarkari Sathi</span>
            </div>
            <p className="text-slate-400 text-lg leading-relaxed max-w-md font-medium">
              Simplifying the bridge between citizens and government through intelligent, bilingual digital assistance.
            </p>
          </div>
          <div className="space-y-6">
            <h5 className="text-xs font-black uppercase tracking-[0.3em] text-red-500">Service Links</h5>
            <ul className="text-sm space-y-4 text-slate-400 font-bold">
               <li className="hover:text-white transition-colors cursor-pointer">Nagarik App Support</li>
               <li className="hover:text-white transition-colors cursor-pointer">Passport Department</li>
               <li className="hover:text-white transition-colors cursor-pointer">DAO Procedures</li>
            </ul>
          </div>
          <div className="space-y-6">
            <h5 className="text-xs font-black uppercase tracking-[0.3em] text-blue-500">Contact</h5>
            <ul className="text-sm space-y-4 text-slate-400 font-bold">
               <li className="hover:text-white transition-colors cursor-pointer">About the Project</li>
               <li className="hover:text-white transition-colors cursor-pointer">Support Helpdesk</li>
            </ul>
          </div>
        </div>
        <div className="max-w-6xl mx-auto px-6 flex flex-col md:flex-row justify-between items-center gap-6 text-[11px] font-black uppercase tracking-[0.4em] text-slate-600">
          <p>© 2026 Sarkari Sathi</p>
          <div className="flex items-center gap-4">
            <span className="w-2 h-2 rounded-full bg-red-500" />
            <p>Made in Nepal 🇳🇵</p>
            <span className="w-2 h-2 rounded-full bg-blue-500" />
          </div>
        </div>
      </footer>
    </div>
  );
}