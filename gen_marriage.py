content = """\
"use client";
import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Landmark, ArrowLeft, FileText, Printer, Copy } from "lucide-react";

export default function MarriageNibedan() {
  const router = useRouter();
  const [lang, setLang] = useState<"en" | "np">("en");
  const [generated, setGenerated] = useState(false);
  const [translating, setTranslating] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    wardNo: "", palikaName: "", district: "", date: "",
    palikaType: "nagarpalika", toDistrict: "",
    groomName: "", brideName: "",
    weddingDate: "", weddingType: "traditional",
    coupleWard: "",
    signName: "", signPost: "Ward Chairperson"
  });
  const [df, setDf] = useState({ ...form });

  useEffect(() => {
    const today = new Date().toISOString().split("T")[0];
    setForm(f => ({ ...f, date: today, weddingDate: today }));
  }, []);

  const set = (k: string, v: string) => setForm(f => ({ ...f, [k]: v }));

  const T = {
    en: {
      secGroom: "🤵 Groom's Information (दुलाहा)",
      secBride: "👰 Bride's Information (दुलही)",
      secWedding: "💍 Marriage Details",
      sec1: "🏛️ Ward Office Information",
      sec4: "✒️ Signatory (Ward Office)",
      lblWardNo: "Ward No.", lblPalika: "Municipality / Gaunpalika Name",
      lblDistrict: "District", lblDate: "Date",
      lblPalikaType: "Office Type", lblToDistrict: "To: District Admin. Office, District",
      lblGroomName: "Groom's Full Name", lblBrideName: "Bride's Full Name",
      lblWedDate: "Date of Marriage", lblWedType: "Type of Marriage",
      lblCoupleWard: "Couple's Residing Ward No.",
      lblSignName: "Chairperson / Secretary Full Name", lblSignPost: "Designation",
      btnGen: "Generate Official Letter",
      formTitle: "Fill in the Details", outTitle: "Official Draft"
    },
    np: {
      secGroom: "🤵 दुलाहाको जानकारी",
      secBride: "👰 दुलहीको जानकारी",
      secWedding: "💍 विवाहको विवरण",
      sec1: "🏛️ वडा कार्यालयको जानकारी",
      sec4: "✒️ हस्ताक्षरकर्ता",
      lblWardNo: "वडा नं.", lblPalika: "नगरपालिका / गाउँपालिकाको नाम",
      lblDistrict: "जिल्ला", lblDate: "मिति",
      lblPalikaType: "कार्यालयको प्रकार", lblToDistrict: "प्रति: जिल्ला प्रशासन कार्यालय, जिल्ला",
      lblGroomName: "दुलाहाको पूरा नाम", lblBrideName: "दुलहीको पूरा नाम",
      lblWedDate: "विवाह मिति", lblWedType: "विवाहको प्रकार",
      lblCoupleWard: "दम्पतीको बसोबास वडा नं.",
      lblSignName: "वडा अध्यक्ष / सचिवको पूरा नाम", lblSignPost: "पद",
      btnGen: "आधिकारिक पत्र तयार गर्नुहोस्",
      formTitle: "विवरण भर्नुहोस्", outTitle: "आधिकारिक मस्यौदा"
    }
  };

  const t = T[lang];

  const palikaTypeMap: Record<string, { en: string; np: string }> = {
    nagarpalika: { en: "Municipality (Nagarpalika)", np: "नगरपालिका" },
    gaupalika: { en: "Rural Municipality (Gaunpalika)", np: "गाउँपालिका" },
    mahanagarpalika: { en: "Metropolitan City", np: "महानगरपालिका" },
    upamahanagarpalika: { en: "Sub-Metropolitan City", np: "उपमहानगरपालिका" }
  };

  const weddingTypeMap: Record<string, { en: string; np: string }> = {
    traditional: { en: "traditional customs", np: "परम्पराअनुसार" },
    legal: { en: "legal/civil procedure", np: "कानुनी रूपमा" }
  };

  const signPostMap: Record<string, { en: string; np: string }> = {
    "Ward Chairperson": { en: "Ward Chairperson", np: "वडा अध्यक्ष" },
    "Ward Secretary": { en: "Ward Secretary", np: "वडा सचिव" }
  };

  const nepMonths = ["बैशाख","जेठ","असार","श्रावण","भाद्र","आश्विन","कार्तिक","मंसिर","पुष","माघ","फाल्गुन","चैत्र"];
  const toNep = (n: number) => String(n).split("").map(c => "०१२३४५६७८९"[parseInt(c)] ?? c).join("");

  function adToBS(d: Date) {
    const data: Record<number, number[]> = {
      2077:[31,31,32,31,31,31,30,29,30,29,30,30],2078:[31,31,32,32,31,30,30,29,30,29,30,30],
      2079:[31,32,31,32,31,30,30,30,29,29,30,31],2080:[31,31,31,32,31,31,30,29,30,29,30,30],
      2081:[31,31,32,31,31,31,30,29,30,29,30,30],2082:[31,31,32,32,31,30,30,29,30,29,30,30],
      2083:[31,32,31,32,31,30,30,30,29,29,30,31],
    };
    const ref = new Date(1943, 3, 14);
    let days = Math.floor((d.getTime() - ref.getTime()) / 86400000);
    for (let yr = 2000; yr <= 2083; yr++) {
      const months = data[yr] || [31,31,32,31,31,31,30,29,30,29,30,30];
      const total = months.reduce((a, b) => a + b, 0);
      if (days < total) {
        for (let m = 0; m < 12; m++) {
          if (days < months[m]) return { year: yr, month: m + 1, day: days + 1 };
          days -= months[m];
        }
      }
      days -= total;
    }
    return { year: 2081, month: 1, day: 1 };
  }

  function formatDate(dateStr: string) {
    if (!dateStr) return "______";
    const d = new Date(dateStr + "T00:00:00");
    if (lang === "np") {
      const bs = adToBS(d);
      return toNep(bs.day) + " " + nepMonths[bs.month - 1] + " " + toNep(bs.year) + " (वि.सं.)";
    }
    return d.toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" }) + " (A.D.)";
  }

  async function generate() {
    const required = ["wardNo","palikaName","district","toDistrict","groomName","brideName","coupleWard","signName"];
    for (const k of required) {
      if (!form[k as keyof typeof form]) {
        setError(lang === "np" ? "⚠️ कृपया सबै अनिवार्य फिल्ड भर्नुहोस्।" : "⚠️ Please fill in all required fields.");
        return;
      }
    }
    setError("");

    let resolved = { ...form };

    if (lang === "np") {
      setTranslating(true);
      try {
        const res = await fetch("http://localhost:8000/translate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            fields: {
              palikaName: form.palikaName,
              district: form.district,
              toDistrict: form.toDistrict,
              groomName: form.groomName,
              brideName: form.brideName,
              signName: form.signName
            }
          })
        });
        const data = await res.json();
        resolved = { ...form, ...data.fields };
      } catch (e) {
        resolved = { ...form };
      }
      setTranslating(false);
    }

    setDf(resolved);
    setGenerated(true);
  }

  function copyLetter() {
    const el = document.getElementById("letter-content");
    if (el) navigator.clipboard.writeText(el.innerText);
  }

  const isNp = lang === "np";
  const pTypeVal = palikaTypeMap[form.palikaType];
  const wTypeVal = weddingTypeMap[form.weddingType];
  const officeName = isNp
    ? "वडा नं. " + (isNp ? toNep(parseInt(form.wardNo) || 0) : form.wardNo) + ", " + df.palikaName + " " + (pTypeVal?.np || "")
    : "Ward No. " + form.wardNo + ", " + df.palikaName + " " + (pTypeVal?.en || "");
  const coupleWardDisplay = isNp ? toNep(parseInt(form.coupleWard) || 0) : form.coupleWard;

  const inputCls = "w-full px-3 py-2 border border-[#CEC4A0] rounded text-sm focus:border-[#B5121B] focus:outline-none text-slate-900 bg-white";
  const labelCls = "text-[11px] font-bold text-slate-500 uppercase tracking-wide block mb-1";
  const sectionCls = "text-[11px] font-black text-[#B5121B] uppercase tracking-widest border-b border-[#CEC4A0] pb-2 pt-3";

  return (
    <div className="min-h-screen bg-[#F5F0E6] text-slate-900">
      <div className="h-1.5 w-full bg-gradient-to-r from-[#003893] via-[#DC143C] to-[#003893] fixed top-0 z-50" />
      <header className="bg-[#0B1C35] sticky top-1.5 z-40 border-b-2 border-[#C8962A]">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => router.push("/")}>
            <div className="bg-[#DC143C] rounded-xl p-2"><Landmark className="w-5 h-5 text-white" /></div>
            <span className="text-white font-black text-lg">Sarkari Sathi</span>
          </div>
          <div className="flex items-center gap-4">
            <button onClick={() => router.push("/")} className="flex items-center gap-2 text-white/70 hover:text-white text-sm font-bold transition-colors">
              <ArrowLeft className="w-4 h-4" /> Back
            </button>
            <div className="flex border border-white/20 rounded overflow-hidden">
              <button onClick={() => setLang("en")} className={"px-4 py-1.5 text-sm font-bold transition-all " + (lang === "en" ? "bg-[#B5121B] text-white" : "text-white/60 hover:text-white")}>English</button>
              <button onClick={() => setLang("np")} className={"px-4 py-1.5 text-sm font-bold transition-all " + (lang === "np" ? "bg-[#B5121B] text-white" : "text-white/60 hover:text-white")}>नेपाली</button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-6 py-10 grid lg:grid-cols-2 gap-8 items-start">

        {/* FORM PANEL */}
        <div className="bg-white rounded-lg border border-[#CEC4A0] shadow-lg overflow-hidden sticky top-20">
          <div className="bg-[#0B1C35] px-6 py-4 border-b-2 border-[#C8962A] flex items-center gap-3">
            <FileText className="w-5 h-5 text-[#C8962A]" />
            <h2 className="text-white font-bold">{t.formTitle}</h2>
          </div>
          <div className="p-6 space-y-3 max-h-[78vh] overflow-y-auto">
            {error && <div className="bg-red-50 border border-red-200 text-red-700 text-sm p-3 rounded">{error}</div>}

            {/* Section 1 - Ward Office */}
            <p className={sectionCls}>{t.sec1}</p>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className={labelCls}>{t.lblWardNo}</label>
                <input type="number" min="1" max="35" value={form.wardNo} onChange={e => set("wardNo", e.target.value)} className={inputCls} placeholder="e.g. 5" />
              </div>
              <div className="col-span-2">
                <label className={labelCls}>{t.lblPalika}</label>
                <input type="text" value={form.palikaName} onChange={e => set("palikaName", e.target.value)} className={inputCls} placeholder="e.g. Kathmandu Metropolitan City" />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className={labelCls}>{t.lblDistrict}</label>
                <input type="text" value={form.district} onChange={e => set("district", e.target.value)} className={inputCls} placeholder="e.g. Kathmandu" />
              </div>
              <div>
                <label className={labelCls}>{t.lblDate}</label>
                <input type="date" value={form.date} onChange={e => set("date", e.target.value)} className={inputCls} />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className={labelCls}>{t.lblPalikaType}</label>
                <select value={form.palikaType} onChange={e => set("palikaType", e.target.value)} className={inputCls}>
                  <option value="nagarpalika">{isNp ? "नगरपालिका" : "Municipality (Nagarpalika)"}</option>
                  <option value="gaupalika">{isNp ? "गाउँपालिका" : "Rural Municipality (Gaunpalika)"}</option>
                  <option value="mahanagarpalika">{isNp ? "महानगरपालिका" : "Metropolitan City"}</option>
                  <option value="upamahanagarpalika">{isNp ? "उपमहानगरपालिका" : "Sub-Metropolitan City"}</option>
                </select>
              </div>
              <div>
                <label className={labelCls}>{t.lblToDistrict}</label>
                <input type="text" value={form.toDistrict} onChange={e => set("toDistrict", e.target.value)} className={inputCls} placeholder="e.g. Kathmandu" />
              </div>
            </div>

            {/* Section - Groom */}
            <p className={sectionCls}>{t.secGroom}</p>
            <div>
              <label className={labelCls}>{t.lblGroomName}</label>
              <input type="text" value={form.groomName} onChange={e => set("groomName", e.target.value)} className={inputCls} placeholder="e.g. Hari Bahadur Thapa" />
            </div>

            {/* Section - Bride */}
            <p className={sectionCls}>{t.secBride}</p>
            <div>
              <label className={labelCls}>{t.lblBrideName}</label>
              <input type="text" value={form.brideName} onChange={e => set("brideName", e.target.value)} className={inputCls} placeholder="e.g. Sita Kumari Shrestha" />
            </div>

            {/* Section - Wedding Details */}
            <p className={sectionCls}>{t.secWedding}</p>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className={labelCls}>{t.lblWedDate}</label>
                <input type="date" value={form.weddingDate} onChange={e => set("weddingDate", e.target.value)} className={inputCls} />
              </div>
              <div>
                <label className={labelCls}>{t.lblWedType}</label>
                <select value={form.weddingType} onChange={e => set("weddingType", e.target.value)} className={inputCls}>
                  <option value="traditional">{isNp ? "परम्पराअनुसार" : "Traditional (परम्परागत)"}</option>
                  <option value="legal">{isNp ? "कानुनी रूपमा" : "Legal / Civil (कानुनी)"}</option>
                </select>
              </div>
            </div>
            <div>
              <label className={labelCls}>{t.lblCoupleWard}</label>
              <input type="number" min="1" max="35" value={form.coupleWard} onChange={e => set("coupleWard", e.target.value)} className={inputCls} placeholder="e.g. 5" />
            </div>

            {/* Section - Signatory */}
            <p className={sectionCls}>{t.sec4}</p>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className={labelCls}>{t.lblSignName}</label>
                <input type="text" value={form.signName} onChange={e => set("signName", e.target.value)} className={inputCls} placeholder="e.g. Ganesh Prasad Sharma" />
              </div>
              <div>
                <label className={labelCls}>{t.lblSignPost}</label>
                <select value={form.signPost} onChange={e => set("signPost", e.target.value)} className={inputCls}>
                  <option value="Ward Chairperson">{isNp ? "वडा अध्यक्ष" : "Ward Chairperson"}</option>
                  <option value="Ward Secretary">{isNp ? "वडा सचिव" : "Ward Secretary"}</option>
                </select>
              </div>
            </div>

            <button onClick={generate} disabled={translating}
              className="w-full bg-[#B5121B] hover:bg-[#8E0D14] disabled:opacity-60 text-white py-3 rounded font-bold text-sm mt-3 transition-all hover:-translate-y-0.5 hover:shadow-lg flex items-center justify-center gap-2">
              <span>📄</span> {translating ? (isNp ? "अनुवाद गर्दै..." : "Translating...") : t.btnGen}
            </button>
          </div>
        </div>

        {/* OUTPUT PANEL */}
        <div className="bg-white rounded-lg border border-[#CEC4A0] shadow-lg overflow-hidden">
          {generated && (
            <div className="bg-[#F5F0E6] border-b border-[#CEC4A0] px-6 py-3 flex items-center justify-between">
              <h3 className="font-bold text-[#0B1C35]">📄 {t.outTitle}</h3>
              <div className="flex gap-2">
                <button onClick={copyLetter} className="flex items-center gap-1.5 px-3 py-1.5 border border-[#CEC4A0] rounded text-xs font-bold text-[#0B1C35] bg-white hover:border-[#0B1C35] transition-all">
                  <Copy className="w-3 h-3" /> {isNp ? "📋 प्रतिलिपि" : "📋 Copy Text"}
                </button>
                <button onClick={() => window.print()} className="flex items-center gap-1.5 px-3 py-1.5 bg-[#C8962A] hover:bg-[#a87820] text-white rounded text-xs font-bold transition-all">
                  <Printer className="w-3 h-3" /> {isNp ? "🖨️ प्रिन्ट" : "🖨️ Print / PDF"}
                </button>
              </div>
            </div>
          )}

          {!generated ? (
            <div className="p-16 text-center text-slate-400 min-h-[400px] flex flex-col items-center justify-center border border-dashed border-[#CEC4A0] m-6 rounded">
              <div className="text-5xl mb-4 opacity-40">📜</div>
              <h4 className="font-bold text-lg text-[#0B1C35] opacity-60">{isNp ? "तपाईंको पत्र यहाँ देखिनेछ" : "Your letter will appear here"}</h4>
              <p className="text-sm mt-2 max-w-xs opacity-70">{isNp ? "फारम भर्नुहोस् र बटन थिच्नुहोस्।" : 'Fill in the form and click "Generate Official Letter"'}</p>
            </div>
          ) : (
            <div className="p-14 text-sm text-slate-900 relative overflow-hidden" id="letter-content"
              style={{ lineHeight: "1.9", fontFamily: isNp ? "'Noto Sans Devanagari', sans-serif" : "'Libre Baskerville', serif" }}>
              <div className="absolute inset-0 flex items-center justify-center pointer-events-none select-none" style={{ zIndex: 0 }}>
                <span style={{ fontSize: "9rem", color: "rgba(181,18,27,0.04)", transform: "rotate(-30deg)", fontWeight: 700, fontFamily: "'Noto Sans Devanagari',sans-serif", whiteSpace: "nowrap" }}>नेपाल</span>
              </div>
              <div style={{ position: "relative", zIndex: 1 }}>
                {/* Header */}
                <div className="text-center border-b-2 border-[#0B1C35] pb-3 mb-5">
                  <p className="font-bold text-base text-[#0B1C35]">{isNp ? "नेपाल सरकार" : "Government of Nepal"}</p>
                  <p className="font-semibold text-[#0B1C35]">{officeName}</p>
                  <p className="text-xs text-[#6B6045] mt-1">{isNp ? "जिल्ला: " + df.district : "District: " + df.district}</p>
                </div>
                {/* Meta */}
                <div className="flex justify-between text-sm mb-5 text-slate-800">
                  <span>{isNp ? "चलानी नं.: ______/______" : "Letter No.: ______/______"}</span>
                  <span>{isNp ? "मिति: " : "Date: "}<strong>{formatDate(form.date)}</strong></span>
                </div>
                {/* To */}
                <div className="mb-4 text-sm text-slate-800" style={{ lineHeight: "1.8" }}>
                  {isNp
                    ? (<><p>श्री जिल्ला प्रशासन कार्यालय,</p><p>जिल्ला: <strong>{df.toDistrict}</strong></p></>)
                    : (<><p>To,</p><p>The District Administration Office,</p><p>District: <strong>{df.toDistrict}</strong></p></>)}
                </div>
                {/* Subject */}
                <p className="font-bold text-sm mb-4 text-center underline underline-offset-4 text-slate-900">
                  {isNp ? "विषय: विवाह दर्ता सिफारिस सम्बन्धमा।" : "Subject: Regarding Marriage Registration Recommendation."}
                </p>
                {/* Salutation */}
                <p className="text-sm mb-4 text-slate-900">{isNp ? "महोदय," : "Sir/Madam,"}</p>
                {/* Body */}
                <div className="text-sm space-y-4 mb-8 text-slate-900" style={{ textAlign: "justify" }}>
                  {isNp ? (
                    <>
                      <p style={{ textIndent: "40px" }}>यस वडा कार्यालयको अभिलेख तथा स्थानीय जानकारी अनुसार श्री <strong>{df.groomName}</strong> (दुलाहा) र श्रीमती <strong>{df.brideName}</strong> (दुलही) बीच मिति <strong>{formatDate(form.weddingDate)}</strong> मा <strong>{wTypeVal?.np || ""}</strong> विवाह सम्पन्न भएको व्यहोरा प्रमाणित गरिन्छ।</p>
                      <p style={{ textIndent: "40px" }}>उक्त दम्पती यस वडा नं. <strong>{coupleWardDisplay}</strong> अन्तर्गत बसोबास गर्दै आएका छन्। निजहरूको विवाह हालसम्म दर्ता नभएको हुँदा विवाह दर्ता गरिदिन सम्बन्धित निकायमा सिफारिस गरिन्छ।</p>
                      <p>धन्यवाद।</p>
                    </>
                  ) : (
                    <>
                      <p style={{ textIndent: "40px" }}>As per the records and local knowledge of this ward office, it is hereby certified that Mr. <strong>{df.groomName}</strong> (Groom) and Mrs. <strong>{df.brideName}</strong> (Bride) were duly married on <strong>{formatDate(form.weddingDate)}</strong> in accordance with <strong>{wTypeVal?.en || ""}</strong>.</p>
                      <p style={{ textIndent: "40px" }}>The said couple has been residing within Ward No. <strong>{form.coupleWard}</strong> of this ward office. As their marriage has not yet been officially registered, it is hereby recommended to the concerned authority to proceed with the registration of their marriage accordingly.</p>
                      <p>Thank you.</p>
                    </>
                  )}
                </div>
                {/* Signatory */}
                <div className="flex justify-end mt-12">
                  <div className="text-center text-sm" style={{ minWidth: "220px" }}>
                    <div className="border-b border-slate-400 h-16 w-full mb-2" />
                    <p className="font-bold text-slate-900">{df.signName}</p>
                    <p className="text-slate-600">{isNp ? (signPostMap[form.signPost]?.np || form.signPost) : form.signPost}</p>
                    <p className="text-slate-500 text-xs mt-1">{officeName}</p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
"""

with open("/home/batsal/Chat_bot/frontend/src/app/nibedan/marriage/page.tsx", "w", encoding="utf-8") as f:
    f.write(content)
print("Marriage page written!")
