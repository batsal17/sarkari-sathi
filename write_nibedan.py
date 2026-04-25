import os

# ── CITIZENSHIP PAGE ──
citizenship = '''\
"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { Landmark, ArrowLeft, FileText, Printer } from "lucide-react";

export default function CitizenshipNibedan() {
  const router = useRouter();
  const [lang, setLang] = useState("np");
  const [generated, setGenerated] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    appName: "", fatherName: "", motherName: "", relation: "son",
    appWard: "", wardNo: "", palika: "", palikaType: "Municipality",
    district: "", toDistrict: "", signName: "", signPost: "", date: ""
  });

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const nepMonths = ["बैशाख","जेठ","असार","श्रावण","भाद्र","आश्विन","कार्तिक","मंसिर","पुष","माघ","फाल्गुन","चैत्र"];
  const toNep = (n) => String(n).split("").map(c => "०१२३४५६७८९"[parseInt(c)] ?? c).join("");

  function adToBS(d) {
    const data = {
      2077:[31,31,32,32,31,30,30,29,30,29,30,30],2078:[31,31,32,32,31,30,30,29,30,29,30,30],
      2079:[31,32,31,32,31,30,30,30,29,29,30,31],2080:[31,31,31,32,31,31,30,29,30,29,30,30],
      2081:[31,31,32,31,31,31,30,29,30,29,30,30],2082:[31,31,32,32,31,30,30,29,30,29,30,30],
      2083:[31,32,31,32,31,30,30,30,29,29,30,31],
    };
    const ref = new Date(1943, 3, 14);
    let days = Math.floor((d - ref) / 86400000);
    for (let yr = 2000; yr <= 2083; yr++) {
      const months = data[yr] || [31,31,32,31,31,31,30,29,30,29,30,30];
      const total = months.reduce((a,b) => a+b, 0);
      if (days < total) {
        for (let m = 0; m < 12; m++) {
          if (days < months[m]) return { year: yr, month: m+1, day: days+1 };
          days -= months[m];
        }
      }
      days -= total;
    }
    return { year: 2081, month: 1, day: 1 };
  }

  function formatDate(dateStr) {
    if (!dateStr) return "____";
    const d = new Date(dateStr + "T00:00:00");
    if (lang === "np") {
      const bs = adToBS(d);
      return toNep(bs.day) + " " + nepMonths[bs.month-1] + " " + toNep(bs.year) + " (वि.सं.)";
    }
    return d.toLocaleDateString("en-US", { year:"numeric", month:"long", day:"numeric" }) + " (A.D.)";
  }

  function generate() {
    const required = ["appName","fatherName","motherName","wardNo","palika","district","toDistrict","signName","signPost","date"];
    for (const k of required) {
      if (!form[k]) { setError("Please fill all required fields."); return; }
    }
    setError("");
    setGenerated(true);
  }

  const gPrefix = lang === "np" ? (form.relation === "son" ? "श्री" : "सुश्री") : (form.relation === "son" ? "Mr." : "Ms.");
  const childPhrase = lang === "np" ? (form.relation === "son" ? "का छोरा" : "की छोरी") : (form.relation === "son" ? "son of" : "daughter of");
  const officeName = lang === "np"
    ? "वडा नं. " + form.wardNo + ", " + form.palika + " " + form.palikaType
    : "Ward No. " + form.wardNo + ", " + form.palika + " " + form.palikaType;

  return (
    <div className="min-h-screen bg-[#F5F0E6]">
      <div className="h-1.5 w-full bg-gradient-to-r from-[#003893] via-[#DC143C] to-[#003893] fixed top-0 z-50" />
      <header className="bg-[#0B1C35] sticky top-1.5 z-40 border-b-2 border-[#C8962A]">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => router.push("/")}>
            <div className="bg-[#DC143C] rounded-xl p-2"><Landmark className="w-5 h-5 text-white" /></div>
            <span className="text-white font-black text-lg">Sarkari Sathi</span>
          </div>
          <div className="flex items-center gap-4">
            <button onClick={() => router.push("/")} className="flex items-center gap-2 text-white/70 hover:text-white text-sm font-bold">
              <ArrowLeft className="w-4 h-4" /> Back
            </button>
            <div className="flex border border-white/20 rounded overflow-hidden">
              <button onClick={() => setLang("np")} className={"px-4 py-1.5 text-sm font-bold " + (lang === "np" ? "bg-[#B5121B] text-white" : "text-white/60")}>नेपाली</button>
              <button onClick={() => setLang("en")} className={"px-4 py-1.5 text-sm font-bold " + (lang === "en" ? "bg-[#B5121B] text-white" : "text-white/60")}>English</button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-6 py-10 grid lg:grid-cols-2 gap-8 items-start">
        {/* Form */}
        <div className="bg-white rounded-lg border border-[#CEC4A0] shadow-lg overflow-hidden sticky top-20">
          <div className="bg-[#0B1C35] px-6 py-4 border-b-2 border-[#C8962A] flex items-center gap-3">
            <FileText className="w-5 h-5 text-[#C8962A]" />
            <h2 className="text-white font-bold">{lang === "np" ? "नागरिकता सिफारिस फाराम" : "Citizenship Recommendation Form"}</h2>
          </div>
          <div className="p-6 space-y-4 max-h-[75vh] overflow-y-auto">
            {error && <div className="bg-red-50 border border-red-200 text-red-700 text-sm p-3 rounded">{error}</div>}

            <p className="text-[10px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2">{lang === "np" ? "आवेदकको विवरण" : "Applicant Details"}</p>

            <div>
              <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पूरा नाम *" : "Full Name *"}</label>
              <input value={form.appName} onChange={e => set("appName", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder={lang === "np" ? "राम बहादुर थापा" : "Ram Bahadur Thapa"} />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "बुवाको नाम *" : "Father Name *"}</label>
                <input value={form.fatherName} onChange={e => set("fatherName", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "आमाको नाम *" : "Mother Name *"}</label>
                <input value={form.motherName} onChange={e => set("motherName", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
            </div>
            <div>
              <label className="text-[11px] font-bold text-slate-500 uppercase block mb-2">{lang === "np" ? "लिङ्ग" : "Gender"}</label>
              <div className="flex gap-2">
                {["son","daughter"].map(r => (
                  <button key={r} onClick={() => set("relation", r)}
                    className={"px-4 py-2 border rounded text-sm font-bold " + (form.relation === r ? "border-[#B5121B] bg-red-50 text-[#B5121B]" : "border-[#CEC4A0] text-slate-600")}>
                    {r === "son" ? (lang === "np" ? "छोरा / पुरुष" : "Son / Male") : (lang === "np" ? "छोरी / महिला" : "Daughter / Female")}
                  </button>
                ))}
              </div>
            </div>
            <div>
              <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "हालको वडा नं." : "Current Ward No."}</label>
              <input value={form.appWard} onChange={e => set("appWard", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder="5" />
            </div>

            <p className="text-[10px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2 pt-2">{lang === "np" ? "वडा कार्यालयको विवरण" : "Ward Office Details"}</p>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "वडा नं. *" : "Ward No. *"}</label>
                <input value={form.wardNo} onChange={e => set("wardNo", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder="7" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पालिकाको नाम *" : "Palika Name *"}</label>
                <input value={form.palika} onChange={e => set("palika", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पालिका प्रकार" : "Palika Type"}</label>
                <select value={form.palikaType} onChange={e => set("palikaType", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none bg-white">
                  <option>Municipality</option><option>Sub-Metropolitan</option><option>Metropolitan</option><option>Rural Municipality</option>
                </select>
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "जिल्ला *" : "District *"}</label>
                <input value={form.district} onChange={e => set("district", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
            </div>
            <div>
              <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पठाउने जिल्ला (DAO) *" : "Destination District (DAO) *"}</label>
              <input value={form.toDistrict} onChange={e => set("toDistrict", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
            </div>

            <p className="text-[10px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2 pt-2">{lang === "np" ? "हस्ताक्षरकर्ता" : "Signatory"}</p>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "नाम *" : "Name *"}</label>
                <input value={form.signName} onChange={e => set("signName", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पद *" : "Post *"}</label>
                <input value={form.signPost} onChange={e => set("signPost", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder={lang === "np" ? "वडा अध्यक्ष" : "Ward Chairperson"} />
              </div>
              <div className="col-span-2">
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "मिति *" : "Date *"}</label>
                <input type="date" value={form.date} onChange={e => set("date", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
            </div>
            <button onClick={generate} className="w-full bg-[#B5121B] hover:bg-[#8E0D14] text-white py-3 rounded font-bold text-sm mt-2 transition-all">
              {lang === "np" ? "📄 सिफारिस पत्र बनाउनुहोस्" : "📄 Generate Recommendation Letter"}
            </button>
          </div>
        </div>

        {/* Output */}
        <div className="bg-white rounded-lg border border-[#CEC4A0] shadow-lg overflow-hidden">
          <div className="bg-[#0B1C35] px-6 py-4 border-b-2 border-[#C8962A] flex items-center justify-between">
            <h2 className="text-white font-bold">{lang === "np" ? "सिफारिस पत्र" : "Recommendation Letter"}</h2>
            {generated && (
              <button onClick={() => window.print()} className="flex items-center gap-2 bg-[#C8962A] text-white px-4 py-1.5 rounded text-sm font-bold">
                <Printer className="w-4 h-4" /> {lang === "np" ? "प्रिन्ट" : "Print"}
              </button>
            )}
          </div>
          {!generated ? (
            <div className="p-16 text-center text-slate-400">
              <FileText className="w-16 h-16 mx-auto mb-4 opacity-20" />
              <p className="font-bold">{lang === "np" ? "फाराम भर्नुहोस् र पत्र बनाउनुहोस्" : "Fill the form and generate the letter"}</p>
            </div>
          ) : (
            <div className="p-8" id="letter-content">
              <div className="text-center border-b-2 border-slate-300 pb-4 mb-6">
                <p className="font-black text-lg">{lang === "np" ? "नेपाल सरकार" : "Government of Nepal"}</p>
                <p className="font-bold">{officeName}</p>
                <p className="text-sm text-slate-600">{lang === "np" ? "जिल्ला: " + form.district : "District: " + form.district}</p>
              </div>
              <div className="flex justify-between text-sm mb-6">
                <span>{lang === "np" ? "पत्र सं.: ______/______" : "Letter No.: ______/______"}</span>
                <span>{lang === "np" ? "मिति: " + formatDate(form.date) : "Date: " + formatDate(form.date)}</span>
              </div>
              <div className="mb-4 text-sm">
                {lang === "np" ? (<><p>श्री जिल्ला प्रशासन कार्यालय</p><p>जिल्ला: <strong>{form.toDistrict}</strong></p></>) : (<><p>To,</p><p>The District Administration Office,</p><p>District: <strong>{form.toDistrict}</strong></p></>)}
              </div>
              <p className="font-bold text-sm mb-4 underline">{lang === "np" ? "विषय: नागरिकता सिफारिस सम्बन्धमा।" : "Subject: Regarding Citizenship Recommendation."}</p>
              <p className="text-sm mb-4">{lang === "np" ? "महोदय," : "Sir/Madam,"}</p>
              <div className="text-sm space-y-3 mb-8 leading-relaxed">
                {lang === "np" ? (<>
                  <p>यस वडामा स्थायी बसोबास गर्ने श्री <strong>{form.fatherName}</strong> र श्रीमती <strong>{form.motherName}</strong> {childPhrase} <strong>{gPrefix} {form.appName}</strong> हाल यस वडा नं. <strong>{form.appWard || "___"}</strong> मा बसोबास गर्दै आइरहनु भएको छ।</p>
                  <p>उहाँ नेपाली नागरिक भएको र नागरिकता प्रमाणपत्र बनाउन योग्य भएकोले आवश्यक छानबिन गरी नागरिकता प्रदान गरिदिनुहुन सिफारिस गरिन्छ।</p>
                  <p>धन्यवाद।</p>
                </>) : (<>
                  <p><strong>{gPrefix} {form.appName}</strong>, {childPhrase} Mr. <strong>{form.fatherName}</strong> and Mrs. <strong>{form.motherName}</strong>, is currently residing in Ward No. <strong>{form.appWard || "___"}</strong> of this ward.</p>
                  <p>As he/she is a Nepali citizen and eligible for a citizenship certificate, it is hereby recommended that necessary verification be carried out and citizenship be granted.</p>
                  <p>Thank you.</p>
                </>)}
              </div>
              <div className="text-right mt-12">
                <div className="inline-block text-sm">
                  <div className="border-b border-slate-400 w-48 mb-1" />
                  <p className="font-bold">{form.signName}</p>
                  <p className="text-slate-600">{form.signPost}</p>
                  <p className="text-slate-600">{officeName}</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
'''

# ── MARRIAGE PAGE ──
marriage = '''\
"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { Landmark, ArrowLeft, FileText, Printer } from "lucide-react";

export default function MarriageNibedan() {
  const router = useRouter();
  const [lang, setLang] = useState("np");
  const [generated, setGenerated] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    groomName: "", brideName: "", groomFather: "", brideFather: "",
    groomWard: "", brideWard: "", wardNo: "", palika: "", palikaType: "Municipality",
    district: "", toOffice: "", signName: "", signPost: "", date: ""
  });

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const nepMonths = ["बैशाख","जेठ","असार","श्रावण","भाद्र","आश्विन","कार्तिक","मंसिर","पुष","माघ","फाल्गुन","चैत्र"];
  const toNep = (n) => String(n).split("").map(c => "०१२३४५६७८९"[parseInt(c)] ?? c).join("");

  function adToBS(d) {
    const data = {
      2077:[31,31,32,32,31,30,30,29,30,29,30,30],2078:[31,31,32,32,31,30,30,29,30,29,30,30],
      2079:[31,32,31,32,31,30,30,30,29,29,30,31],2080:[31,31,31,32,31,31,30,29,30,29,30,30],
      2081:[31,31,32,31,31,31,30,29,30,29,30,30],2082:[31,31,32,32,31,30,30,29,30,29,30,30],
    };
    const ref = new Date(1943, 3, 14);
    let days = Math.floor((d - ref) / 86400000);
    for (let yr = 2000; yr <= 2083; yr++) {
      const months = data[yr] || [31,31,32,31,31,31,30,29,30,29,30,30];
      const total = months.reduce((a,b) => a+b, 0);
      if (days < total) {
        for (let m = 0; m < 12; m++) {
          if (days < months[m]) return { year: yr, month: m+1, day: days+1 };
          days -= months[m];
        }
      }
      days -= total;
    }
    return { year: 2081, month: 1, day: 1 };
  }

  function formatDate(dateStr) {
    if (!dateStr) return "____";
    const d = new Date(dateStr + "T00:00:00");
    if (lang === "np") {
      const bs = adToBS(d);
      return toNep(bs.day) + " " + nepMonths[bs.month-1] + " " + toNep(bs.year) + " (वि.सं.)";
    }
    return d.toLocaleDateString("en-US", { year:"numeric", month:"long", day:"numeric" }) + " (A.D.)";
  }

  function generate() {
    const required = ["groomName","brideName","groomFather","brideFather","wardNo","palika","district","toOffice","signName","signPost","date"];
    for (const k of required) {
      if (!form[k]) { setError("Please fill all required fields."); return; }
    }
    setError("");
    setGenerated(true);
  }

  const officeName = lang === "np"
    ? "वडा नं. " + form.wardNo + ", " + form.palika + " " + form.palikaType
    : "Ward No. " + form.wardNo + ", " + form.palika + " " + form.palikaType;

  return (
    <div className="min-h-screen bg-[#F5F0E6]">
      <div className="h-1.5 w-full bg-gradient-to-r from-[#003893] via-[#DC143C] to-[#003893] fixed top-0 z-50" />
      <header className="bg-[#0B1C35] sticky top-1.5 z-40 border-b-2 border-[#C8962A]">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => router.push("/")}>
            <div className="bg-[#DC143C] rounded-xl p-2"><Landmark className="w-5 h-5 text-white" /></div>
            <span className="text-white font-black text-lg">Sarkari Sathi</span>
          </div>
          <div className="flex items-center gap-4">
            <button onClick={() => router.push("/")} className="flex items-center gap-2 text-white/70 hover:text-white text-sm font-bold">
              <ArrowLeft className="w-4 h-4" /> Back
            </button>
            <div className="flex border border-white/20 rounded overflow-hidden">
              <button onClick={() => setLang("np")} className={"px-4 py-1.5 text-sm font-bold " + (lang === "np" ? "bg-[#B5121B] text-white" : "text-white/60")}>नेपाली</button>
              <button onClick={() => setLang("en")} className={"px-4 py-1.5 text-sm font-bold " + (lang === "en" ? "bg-[#B5121B] text-white" : "text-white/60")}>English</button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-6 py-10 grid lg:grid-cols-2 gap-8 items-start">
        {/* Form */}
        <div className="bg-white rounded-lg border border-[#CEC4A0] shadow-lg overflow-hidden sticky top-20">
          <div className="bg-[#0B1C35] px-6 py-4 border-b-2 border-[#C8962A] flex items-center gap-3">
            <FileText className="w-5 h-5 text-[#C8962A]" />
            <h2 className="text-white font-bold">{lang === "np" ? "विवाह दर्ता सिफारिस फाराम" : "Marriage Registration Recommendation Form"}</h2>
          </div>
          <div className="p-6 space-y-4 max-h-[75vh] overflow-y-auto">
            {error && <div className="bg-red-50 border border-red-200 text-red-700 text-sm p-3 rounded">{error}</div>}

            <p className="text-[10px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2">{lang === "np" ? "वर (दुलहा) को विवरण" : "Groom Details"}</p>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "वरको नाम *" : "Groom Name *"}</label>
                <input value={form.groomName} onChange={e => set("groomName", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "बुवाको नाम *" : "Father Name *"}</label>
                <input value={form.groomFather} onChange={e => set("groomFather", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "वडा नं." : "Ward No."}</label>
                <input value={form.groomWard} onChange={e => set("groomWard", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder="5" />
              </div>
            </div>

            <p className="text-[10px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2 pt-2">{lang === "np" ? "वधू (दुलही) को विवरण" : "Bride Details"}</p>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "वधूको नाम *" : "Bride Name *"}</label>
                <input value={form.brideName} onChange={e => set("brideName", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "बुवाको नाम *" : "Father Name *"}</label>
                <input value={form.brideFather} onChange={e => set("brideFather", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "वडा नं." : "Ward No."}</label>
                <input value={form.brideWard} onChange={e => set("brideWard", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder="3" />
              </div>
            </div>

            <p className="text-[10px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2 pt-2">{lang === "np" ? "वडा कार्यालयको विवरण" : "Ward Office Details"}</p>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "वडा नं. *" : "Ward No. *"}</label>
                <input value={form.wardNo} onChange={e => set("wardNo", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पालिकाको नाम *" : "Palika Name *"}</label>
                <input value={form.palika} onChange={e => set("palika", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पालिका प्रकार" : "Palika Type"}</label>
                <select value={form.palikaType} onChange={e => set("palikaType", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none bg-white">
                  <option>Municipality</option><option>Sub-Metropolitan</option><option>Metropolitan</option><option>Rural Municipality</option>
                </select>
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "जिल्ला *" : "District *"}</label>
                <input value={form.district} onChange={e => set("district", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
            </div>
            <div>
              <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पठाउने कार्यालय *" : "Destination Office *"}</label>
              <input value={form.toOffice} onChange={e => set("toOffice", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder={lang === "np" ? "स्थानीय पञ्जिकाधिकारी" : "Local Registrar Office"} />
            </div>

            <p className="text-[10px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2 pt-2">{lang === "np" ? "हस्ताक्षरकर्ता" : "Signatory"}</p>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "नाम *" : "Name *"}</label>
                <input value={form.signName} onChange={e => set("signName", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "पद *" : "Post *"}</label>
                <input value={form.signPost} onChange={e => set("signPost", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" placeholder={lang === "np" ? "वडा अध्यक्ष" : "Ward Chairperson"} />
              </div>
              <div className="col-span-2">
                <label className="text-[11px] font-bold text-slate-500 uppercase block mb-1">{lang === "np" ? "मिति *" : "Date *"}</label>
                <input type="date" value={form.date} onChange={e => set("date", e.target.value)} className="w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none" />
              </div>
            </div>
            <button onClick={generate} className="w-full bg-[#B5121B] hover:bg-[#8E0D14] text-white py-3 rounded font-bold text-sm mt-2 transition-all">
              {lang === "np" ? "📄 सिफारिस पत्र बनाउनुहोस्" : "📄 Generate Recommendation Letter"}
            </button>
          </div>
        </div>

        {/* Output */}
        <div className="bg-white rounded-lg border border-[#CEC4A0] shadow-lg overflow-hidden">
          <div className="bg-[#0B1C35] px-6 py-4 border-b-2 border-[#C8962A] flex items-center justify-between">
            <h2 className="text-white font-bold">{lang === "np" ? "सिफारिस पत्र" : "Recommendation Letter"}</h2>
            {generated && (
              <button onClick={() => window.print()} className="flex items-center gap-2 bg-[#C8962A] text-white px-4 py-1.5 rounded text-sm font-bold">
                <Printer className="w-4 h-4" /> {lang === "np" ? "प्रिन्ट" : "Print"}
              </button>
            )}
          </div>
          {!generated ? (
            <div className="p-16 text-center text-slate-400">
              <FileText className="w-16 h-16 mx-auto mb-4 opacity-20" />
              <p className="font-bold">{lang === "np" ? "फाराम भर्नुहोस् र पत्र बनाउनुहोस्" : "Fill the form and generate the letter"}</p>
            </div>
          ) : (
            <div className="p-8" id="letter-content">
              <div className="text-center border-b-2 border-slate-300 pb-4 mb-6">
                <p className="font-black text-lg">{lang === "np" ? "नेपाल सरकार" : "Government of Nepal"}</p>
                <p className="font-bold">{officeName}</p>
                <p className="text-sm text-slate-600">{lang === "np" ? "जिल्ला: " + form.district : "District: " + form.district}</p>
              </div>
              <div className="flex justify-between text-sm mb-6">
                <span>{lang === "np" ? "पत्र सं.: ______/______" : "Letter No.: ______/______"}</span>
                <span>{lang === "np" ? "मिति: " + formatDate(form.date) : "Date: " + formatDate(form.date)}</span>
              </div>
              <div className="mb-4 text-sm">
                {lang === "np" ? (<><p>श्री {form.toOffice}</p><p>जिल्ला: <strong>{form.district}</strong></p></>) : (<><p>To,</p><p>{form.toOffice},</p><p>District: <strong>{form.district}</strong></p></>)}
              </div>
              <p className="font-bold text-sm mb-4 underline">{lang === "np" ? "विषय: विवाह दर्ता सिफारिस सम्बन्धमा।" : "Subject: Regarding Marriage Registration Recommendation."}</p>
              <p className="text-sm mb-4">{lang === "np" ? "महोदय," : "Sir/Madam,"}</p>
              <div className="text-sm space-y-3 mb-8 leading-relaxed">
                {lang === "np" ? (<>
                  <p>यस वडामा बसोबास गर्ने श्री <strong>{form.groomFather}</strong> का छोरा <strong>श्री {form.groomName}</strong> (वडा नं. <strong>{form.groomWard || "___"}</strong>) र श्री <strong>{form.brideFather}</strong> की छोरी <strong>सुश्री {form.brideName}</strong> (वडा नं. <strong>{form.brideWard || "___"}</strong>) बीच विवाह भएको व्यहोरा यस वडा कार्यालयलाई जानकारी गराइएको छ।</p>
                  <p>उक्त विवाह दर्ता गर्नका लागि आवश्यक छानबिन गरी दर्ता गरिदिनुहुन सिफारिस गरिन्छ।</p>
                  <p>धन्यवाद।</p>
                </>) : (<>
                  <p>This is to recommend that <strong>Mr. {form.groomName}</strong>, son of Mr. <strong>{form.groomFather}</strong> (Ward No. <strong>{form.groomWard || "___"}</strong>), and <strong>Ms. {form.brideName}</strong>, daughter of Mr. <strong>{form.brideFather}</strong> (Ward No. <strong>{form.brideWard || "___"}</strong>), residing in this ward have entered into marriage.</p>
                  <p>It is hereby recommended that the necessary verification be carried out and their marriage be duly registered.</p>
                  <p>Thank you.</p>
                </>)}
              </div>
              <div className="text-right mt-12">
                <div className="inline-block text-sm">
                  <div className="border-b border-slate-400 w-48 mb-1" />
                  <p className="font-bold">{form.signName}</p>
                  <p className="text-slate-600">{form.signPost}</p>
                  <p className="text-slate-600">{officeName}</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
'''

# Write files
base = "/home/batsal/Chat_bot/frontend/src/app/nibedan"
os.makedirs(f"{base}/citizenship", exist_ok=True)
os.makedirs(f"{base}/marriage", exist_ok=True)

with open(f"{base}/citizenship/page.tsx", "w") as f:
    f.write(citizenship)
print("citizenship page written!")

with open(f"{base}/marriage/page.tsx", "w") as f:
    f.write(marriage)
print("marriage page written!")
