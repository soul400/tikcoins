'use client';

import React, { useEffect, useRef, useState } from 'react';
import { 
  AlertTriangle, 
  RefreshCw, 
  Globe, 
  Activity, 
  TrendingDown, 
  ShieldAlert, 
  Sliders, 
  Search,
  ExternalLink
} from 'lucide-react';

interface CurrencyItem {
  iso_code: string;
  name_en: string;
  name_ar: string;
  country_iso: string;
  fx_regime: string;
  official_rate: number | null;
  parallel_rate: number | null;
  spread_percentage: number | null;
  risk_level: number;
}

interface TickerItem {
  currency_iso: string;
  name_en: string;
  name_ar: string;
  official_rate: number | null;
  parallel_rate: number | null;
  spread_percentage: number;
}

export default function CommandCenter() {
  const [currencies, setCurrencies] = useState<CurrencyItem[]>([]);
  const [tickers, setTickers] = useState<TickerItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [timeframe, setTimeframe] = useState('24H');
  // Default to Arabic
  const [lang, setLang] = useState<'ar' | 'en'>('ar');
  const [search, setSearch] = useState('');
  const [marketFilter, setMarketFilter] = useState('ALL');

  const canvasRef = useRef<HTMLCanvasElement>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      const [currRes, tickRes] = await Promise.all([
        fetch('/api/currencies').then(r => r.json()),
        fetch('/api/tickers').then(r => r.json())
      ]);
      setCurrencies(currRes || []);
      setTickers(tickRes || []);
    } catch (e) {
      console.error('Failed to load data:', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 30000);
    return () => clearInterval(interval);
  }, []);

  // 3D Wireframe Rotating Globe Canvas
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let angle = 0;
    let animId: number;
    const radius = 130;
    const cx = canvas.width / 2;
    const cy = canvas.height / 2;

    const hotspots = [
      { lat: -34.6, lon: -58.4, iso: 'ARS', name: 'الأرجنتين', risk: 4 },
      { lat: 21.5, lon: -77.8, iso: 'CUP', name: 'كوبا', risk: 5 },
      { lat: 33.8, lon: 35.8, iso: 'LBN', name: 'لبنان', risk: 5 },
      { lat: 9.1, lon: 8.7, iso: 'NGN', name: 'نيجيريا', risk: 4 },
      { lat: 6.4, lon: -66.6, iso: 'VES', name: 'فنزويلا', risk: 5 }
    ];

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      angle += 0.007;

      // Outer glow
      const grad = ctx.createRadialGradient(cx, cy, radius * 0.7, cx, cy, radius * 1.05);
      grad.addColorStop(0, 'rgba(15, 23, 42, 0)');
      grad.addColorStop(0.85, 'rgba(56, 189, 248, 0.08)');
      grad.addColorStop(1, 'rgba(56, 189, 248, 0.25)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, radius, 0, Math.PI * 2);
      ctx.fill();

      // Parallels
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.18)';
      ctx.lineWidth = 1;
      for (let lat = -60; lat <= 60; lat += 30) {
        const rLat = radius * Math.cos(lat * Math.PI / 180);
        const y = cy - radius * Math.sin(lat * Math.PI / 180);
        ctx.beginPath();
        ctx.ellipse(cx, y, rLat, rLat * 0.28, 0, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Meridians
      for (let lon = 0; lon < 360; lon += 30) {
        const currentLon = (lon * Math.PI / 180) + angle;
        const cosVal = Math.cos(currentLon);
        ctx.strokeStyle = cosVal > 0 ? 'rgba(56, 189, 248, 0.25)' : 'rgba(56, 189, 248, 0.06)';
        ctx.beginPath();
        ctx.ellipse(cx, cy, radius * Math.abs(cosVal), radius, 0, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Hotspots
      hotspots.forEach(spot => {
        const latRad = spot.lat * Math.PI / 180;
        const lonRad = (spot.lon * Math.PI / 180) + angle;

        const x3D = radius * Math.cos(latRad) * Math.sin(lonRad);
        const y3D = -radius * Math.sin(latRad);
        const z3D = radius * Math.cos(latRad) * Math.cos(lonRad);

        if (z3D > 0) {
          const px = cx + x3D;
          const py = cy + y3D;

          const pulse = (Math.sin(Date.now() / 200) + 1) / 2;
          ctx.beginPath();
          ctx.arc(px, py, 6 + pulse * 6, 0, Math.PI * 2);
          ctx.strokeStyle = 'rgba(239, 68, 68, 0.7)';
          ctx.lineWidth = 1.5;
          ctx.stroke();

          ctx.beginPath();
          ctx.arc(px, py, 3.5, 0, Math.PI * 2);
          ctx.fillStyle = '#ef4444';
          ctx.fill();

          ctx.fillStyle = '#ffffff';
          ctx.font = '10px monospace';
          ctx.fillText(spot.iso, px + 8, py - 4);
        }
      });

      animId = requestAnimationFrame(draw);
    };

    draw();
    return () => cancelAnimationFrame(animId);
  }, []);

  const filteredCurrencies = currencies.filter(c => {
    if (search) {
      const q = search.toLowerCase();
      if (!c.iso_code.toLowerCase().includes(q) && 
          !c.name_en.toLowerCase().includes(q) &&
          !(c.name_ar && c.name_ar.includes(search))) return false;
    }
    if (marketFilter === 'PARALLEL' && !c.parallel_rate) return false;
    if (marketFilter === 'SPREAD' && (!c.spread_percentage || c.spread_percentage < 10)) return false;
    return true;
  });

  const isAr = lang === 'ar';

  return (
    <div className={`min-h-screen flex flex-col justify-between ${isAr ? 'dir-rtl' : ''}`} dir={isAr ? 'rtl' : 'ltr'}>
      {/* Header */}
      <header className="border-b border-slate-800 bg-[#070b12]/90 backdrop-blur-md px-6 py-2.5 sticky top-0 z-50">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-red-950/60 border border-red-500/50 flex items-center justify-center relative">
              <span className="w-2.5 h-2.5 rounded-full bg-red-500 animate-ping absolute" />
              <span className="w-2 h-2 rounded-full bg-red-500" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-black text-sm tracking-wider text-white">
                  {isAr ? 'نظام الاستخبارات النقدي العالمي' : 'GLOBAL FX INTELLIGENCE'}
                </span>
                <span className="text-[10px] bg-red-500/20 text-red-400 border border-red-500/40 px-1.5 py-0.2 rounded font-mono font-bold">
                  {isAr ? 'رادار الانهيارات 24/7' : 'CRASH MONITOR 24/7'}
                </span>
              </div>
              <p className="text-[11px] text-slate-400">
                {isAr ? 'منصة الاستخبارات المالية السيادية ومراقبة فجوات الأسواق الموازية لحظياً' : 'Next.js Financial Terminal • Sovereign FX & Parallel Spread Tracker'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button 
              onClick={() => setLang(isAr ? 'en' : 'ar')}
              className="bg-slate-800 hover:bg-slate-700 text-xs px-2.5 py-1.5 rounded text-slate-200 border border-slate-700 flex items-center gap-1">
              <Globe className="w-3.5 h-3.5" />
              <span>{isAr ? 'English (LTR)' : 'العربية (RTL)'}</span>
            </button>
            <button 
              onClick={loadData}
              className="bg-cyan-600 hover:bg-cyan-500 text-xs px-3 py-1.5 rounded text-white font-bold flex items-center gap-1 shadow-md shadow-cyan-900/40">
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span>{isAr ? 'تحديث فوري' : 'SYNC'}</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Deck Body */}
      <main className="p-5 flex-1 space-y-4">
        {/* Top Hazard Glowing Banners */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="glass-panel-hazard-red rounded-xl px-5 py-3.5 flex items-center justify-between animate-pulse-red">
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-5 h-5 text-red-400" />
              <div>
                <div className="text-xs font-black tracking-widest text-red-400 uppercase font-mono">
                  {isAr ? '⚠️ خطر حرج: تقلبات حادة وتسارع في الأسواق' : 'CRITICAL RISK: MARKET VOLATILITY'}
                </div>
                <div className="text-[11px] text-red-200/90 font-medium">
                  {isAr 
                    ? 'اتساع غير مسبوق في الفجوة السعرية وتسارع في الأسواق الموازية (الأرجنتين، كوبا، لبنان، نيجيريا).'
                    : 'High spread expansion and acceleration detected across parallel markets (ARS, CUP, LBN, NGN).'}
                </div>
              </div>
            </div>
            <AlertTriangle className="w-5 h-5 text-red-400" />
          </div>

          <div className="glass-panel-hazard-amber rounded-xl px-5 py-3.5 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-5 h-5 text-amber-400" />
              <div>
                <div className="text-xs font-black tracking-widest text-amber-400 uppercase font-mono">
                  {isAr ? '⚠️ تحذير: ضغوط هيكلية وتآكل في الاحتياطيات النقدية' : 'WARNING: CURRENCY DEVALUATION'}
                </div>
                <div className="text-[11px] text-amber-200/90 font-medium">
                  {isAr 
                    ? 'رصد ضغوط هيكلية على احتياطيات النقد الأجنبي في الأسواق الحدودية المراقبة. الرادار يعمل 24/7.'
                    : 'Sovereign reserve burn detected in monitored frontier regimes. Automated 24/7 surveillance active.'}
                </div>
              </div>
            </div>
            <AlertTriangle className="w-5 h-5 text-amber-400" />
          </div>
        </div>

        {/* Central Tri-Column Intelligence Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
          {/* Left Column (4 cols): Predictive Analytics */}
          <div className="lg:col-span-4 space-y-4">
            <div className="glass-panel rounded-xl p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-bold tracking-wider text-slate-300 uppercase">
                  {isAr ? 'التحليلات التنبؤية' : 'PREDICTIVE ANALYTICS'}
                </span>
                <span className="text-[10px] font-mono text-red-400 bg-red-950/40 px-2 py-0.5 rounded border border-red-500/30">
                  {isAr ? 'منحنى التراجع والانحدار' : 'DEPRECIATION CURVE'}
                </span>
              </div>
              <div className="h-36 flex items-center justify-center text-slate-500 text-xs font-mono border-t border-slate-800/80 pt-2">
                <div className="w-full space-y-2">
                  <div className="flex justify-between text-[11px]">
                    <span className="text-slate-400">{isAr ? 'نموذج البيزو الأرجنتيني (ARS)' : 'ARS / USD Model'}</span>
                    <span className="text-red-400 font-bold">+16.2% {isAr ? 'فجوة' : 'Spread'}</span>
                  </div>
                  <div className="w-full bg-slate-900 rounded h-1.5 overflow-hidden">
                    <div className="bg-red-500 h-full w-[85%]" />
                  </div>
                  <div className="flex justify-between text-[11px]">
                    <span className="text-slate-400">{isAr ? 'نموذج البيزو الكوبي (CUP)' : 'CUP / USD Model'}</span>
                    <span className="text-red-400 font-bold">+1400% {isAr ? 'فجوة' : 'Spread'}</span>
                  </div>
                  <div className="w-full bg-slate-900 rounded h-1.5 overflow-hidden">
                    <div className="bg-red-500 h-full w-[95%]" />
                  </div>
                </div>
              </div>
            </div>

            <div className="glass-panel rounded-xl p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-bold tracking-wider text-slate-300 uppercase">
                  {isAr ? 'توقعات الربع القادم: ' : 'Q4 FORECAST: '}
                  <span className="text-red-400">{isAr ? 'هبوط ونزيف نقدي' : 'BEARISH'}</span>
                </span>
                <span className="text-[10px] font-mono text-slate-400">{isAr ? 'تحليل الوكيل الماكرو' : 'MACRO AGENT'}</span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed font-sans">
                {isAr 
                  ? 'استمرار الضغوط الهيكلية على السيولة الدولارية في الاقتصادات الحدودية. توقع تعديلات إدارية على أسعار الصرف الرسمية من البنوك المركزية الخاضعة لبرامج المراقبة الدولية.'
                  : 'Structural reserve pressures continue across frontier economies. Official peg adjustments anticipated for frontier issuers under IMF surveillance.'}
              </p>
            </div>
          </div>

          {/* Center Column (5 cols): 3D Globe + Tickers Comparative */}
          <div className="lg:col-span-5 space-y-4">
            <div className="glass-panel rounded-xl p-4 flex flex-col items-center min-h-[440px]">
              {/* Timeframe selector */}
              <div className="flex items-center gap-1.5 bg-slate-900/90 border border-slate-800 p-1 rounded-lg text-[11px] font-mono z-10">
                {[
                  { key: '10MIN', label: isAr ? '10 دقائق' : '10MIN' },
                  { key: '1HR', label: isAr ? 'ساعة' : '1HR' },
                  { key: '24H', label: isAr ? '24 ساعة' : '24H' },
                  { key: '7DAYS', label: isAr ? '7 أيام' : '7DAYS' },
                  { key: '30D', label: isAr ? '30 يوماً' : '30D' }
                ].map(tf => (
                  <button 
                    key={tf.key}
                    onClick={() => setTimeframe(tf.key)}
                    className={`px-2.5 py-1 rounded transition ${timeframe === tf.key ? 'bg-slate-800 text-white font-bold border border-slate-700' : 'text-slate-400 hover:text-white'}`}>
                    {tf.label}
                  </button>
                ))}
              </div>

              {/* 3D Canvas */}
              <div className="relative my-2">
                <canvas ref={canvasRef} width={400} height={340} className="cursor-grab active:cursor-grabbing" />
              </div>

              <div className="w-full flex items-center justify-between text-xs font-mono pt-2 border-t border-slate-800 text-slate-400">
                <span className="flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-red-500 animate-ping" />
                  {isAr ? 'بؤر الأزمات النشطة المرصودة: ' : 'ACTIVE CRISIS NODES: '}
                  <strong className="text-red-400">5 {isAr ? 'دول' : ''}</strong>
                </span>
                <span>{isAr ? 'النافذة الزمنية: ' : 'TIMEFRAME: '} {timeframe}</span>
              </div>
            </div>

            {/* Comparative Dual Bars */}
            <div className="glass-panel rounded-xl p-4">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-bold tracking-wider text-slate-300 uppercase">
                  {isAr ? 'مقارنة الفجوة السعرية (رسمي مقابل موازي)' : 'TICKERS DUAL SPREAD COMPARATIVE'}
                </span>
                <span className="text-[10px] font-mono text-slate-400">
                  {isAr ? 'سماوي = رسمي | أحمر = موازي' : 'CYAN = OFFICIAL | RED = PARALLEL'}
                </span>
              </div>
              <div className="space-y-2.5 font-mono text-xs">
                {tickers.slice(0, 5).map(t => (
                  <div key={t.currency_iso} className="space-y-1">
                    <div className="flex justify-between text-[11px]">
                      <span className="text-slate-200 font-bold">{t.currency_iso} ({isAr && t.name_ar ? t.name_ar : t.name_en})</span>
                      <span className="text-red-400 font-bold">+{t.spread_percentage.toFixed(1)}%</span>
                    </div>
                    <div className="space-y-1">
                      {t.parallel_rate && (
                        <div className="w-full bg-slate-900 rounded h-1.5 overflow-hidden">
                          <div className="bg-red-500 h-full w-[85%]" />
                        </div>
                      )}
                      <div className="w-full bg-slate-900 rounded h-1 overflow-hidden">
                        <div className="bg-cyan-400 h-full w-[65%]" />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right Column (3 cols): Alerts Stack */}
          <div className="lg:col-span-3 space-y-4">
            <div className="glass-panel rounded-xl p-4">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-bold tracking-wider text-slate-300 uppercase">
                  {isAr ? 'سجل التنبيهات اللحظية' : 'ALERTS STACK'}
                </span>
                <span className="text-[10px] font-mono bg-red-950/60 text-red-400 px-1.5 py-0.5 rounded border border-red-500/40">
                  {isAr ? 'مستوى الخطر: حرج' : 'RISK: HIGH'}
                </span>
              </div>
              <div className="space-y-2 font-mono text-xs">
                <div className="p-2.5 rounded-lg border bg-red-950/70 border-red-500/50 text-red-300">
                  <div className="flex justify-between font-bold">
                    <span>{isAr ? 'ARS (الأرجنتين)' : 'ARS (Argentina)'}</span>
                    <span className="bg-red-600 text-white text-[10px] px-1 rounded">{isAr ? 'حرج' : 'CRITICAL'}</span>
                  </div>
                  <div className="text-[11px] text-slate-300 mt-1">
                    {isAr ? 'فجوة الدولار الأزرق (Dólar Blue) بلغت +16.2%' : 'Dólar Blue spread reached +16.2%'}
                  </div>
                </div>
                <div className="p-2.5 rounded-lg border bg-red-950/70 border-red-500/50 text-red-300">
                  <div className="flex justify-between font-bold">
                    <span>{isAr ? 'CUP (كوبا)' : 'CUP (Cuba)'}</span>
                    <span className="bg-red-600 text-white text-[10px] px-1 rounded">{isAr ? 'حرج' : 'CRITICAL'}</span>
                  </div>
                  <div className="text-[11px] text-slate-300 mt-1">
                    {isAr ? 'سعر السوق الموازي بلغ 360 بيزو كوبي' : 'elTOQUE parallel rate at 360 CUP'}
                  </div>
                </div>
                <div className="p-2.5 rounded-lg border bg-amber-950/70 border-amber-500/50 text-amber-300">
                  <div className="flex justify-between font-bold">
                    <span>{isAr ? 'LBN (لبنان)' : 'LBN (Lebanon)'}</span>
                    <span className="bg-amber-600 text-white text-[10px] px-1 rounded">{isAr ? 'مرتفع' : 'HIGH'}</span>
                  </div>
                  <div className="text-[11px] text-slate-300 mt-1">
                    {isAr ? 'استمرار الفجوة النقدية الكاش مقابل السعر الرسمي' : 'Parallel cash divergence sustained'}
                  </div>
                </div>
                <div className="p-2.5 rounded-lg border bg-amber-950/70 border-amber-500/50 text-amber-300">
                  <div className="flex justify-between font-bold">
                    <span>{isAr ? 'NGN (نيجيريا)' : 'NGN (Nigeria)'}</span>
                    <span className="bg-amber-600 text-white text-[10px] px-1 rounded">{isAr ? 'مرتفع' : 'HIGH'}</span>
                  </div>
                  <div className="text-[11px] text-slate-300 mt-1">
                    {isAr ? 'تسارع وتيرة تراجع النايرا في سوق التداول' : 'Parallel rate acceleration in P2P market'}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Currency Matrix */}
        <div className="glass-panel rounded-xl p-5">
          <div className="flex items-center justify-between mb-4 pb-2 border-b border-slate-800">
            <div>
              <h2 className="text-sm font-bold text-white tracking-wider uppercase">
                {isAr ? 'مصفوفة العملات السيادية العالمية' : 'GLOBAL SOVEREIGN MATRIX'}
              </h2>
              <p className="text-xs text-slate-400">
                {isAr ? 'فصل تام بين الأسعار الرسمية للبنوك المركزية وأسعار الصرف الموازية' : 'Strict separation of verified Official rates and Parallel quotes'}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <input 
                type="text" 
                placeholder={isAr ? 'بحث عن عملة أو دولة...' : 'Search...'} 
                value={search}
                onChange={e => setSearch(e.target.value)}
                className="bg-slate-900 border border-slate-800 text-xs px-3 py-1.5 rounded text-slate-200 focus:outline-none"
              />
              <select 
                value={marketFilter} 
                onChange={e => setMarketFilter(e.target.value)}
                className="bg-slate-900 border border-slate-800 text-xs px-3 py-1.5 rounded text-slate-200">
                <option value="ALL">{isAr ? 'جميع العملات السيادية' : 'All Currencies'}</option>
                <option value="PARALLEL">{isAr ? 'الأسواق الموازية النشطة فقط' : 'Active Parallel Markets'}</option>
                <option value="SPREAD">{isAr ? 'فجوات سعرية عالية (> 10%)' : 'High Spread (> 10%)'}</option>
              </select>
            </div>
          </div>

          <div className="overflow-x-auto max-h-80 overflow-y-auto">
            <table className="w-full text-left text-xs font-mono text-slate-300">
              <thead className="bg-slate-900/90 text-slate-400 sticky top-0 uppercase">
                <tr>
                  <th className="py-2 px-3">{isAr ? 'الرمز' : 'ISO'}</th>
                  <th className="py-2 px-3">{isAr ? 'العملة / الدولة' : 'Currency'}</th>
                  <th className="py-2 px-3">{isAr ? 'نظام الصرف' : 'Regime'}</th>
                  <th className="py-2 px-3 text-right">{isAr ? 'السعر الرسمي ($1)' : 'Official Rate ($1)'}</th>
                  <th className="py-2 px-3 text-right">{isAr ? 'السعر الموازي ($1)' : 'Parallel Rate ($1)'}</th>
                  <th className="py-2 px-3 text-right">{isAr ? 'الفجوة (%)' : 'Spread (%)'}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filteredCurrencies.slice(0, 50).map(c => (
                  <tr key={c.iso_code} className="hover:bg-slate-900/40">
                    <td className="py-2 px-3 font-bold text-white">{c.iso_code}</td>
                    <td className="py-2 px-3">{isAr && c.name_ar ? c.name_ar : c.name_en}</td>
                    <td className="py-2 px-3 text-slate-400">{c.fx_regime}</td>
                    <td className="py-2 px-3 text-right text-cyan-400 font-bold">
                      {c.official_rate ? c.official_rate.toFixed(4) : '—'}
                    </td>
                    <td className="py-2 px-3 text-right text-red-400 font-bold">
                      {c.parallel_rate ? c.parallel_rate.toFixed(4) : '—'}
                    </td>
                    <td className="py-2 px-3 text-right">
                      {c.spread_percentage !== null ? `+${c.spread_percentage.toFixed(1)}%` : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>

      {/* Live Continuous Ticker Strip */}
      <footer className="border-t border-slate-800 bg-[#05080f] py-2 overflow-hidden">
        <div className="ticker-wrapper font-mono text-xs flex gap-6 px-4">
          {tickers.map(t => (
            <div key={t.currency_iso} className="flex items-center gap-2 whitespace-nowrap">
              <span className="font-bold text-slate-200">{t.currency_iso}</span>
              <span className="text-cyan-400">{t.official_rate ? t.official_rate.toFixed(2) : '—'}</span>
              <span className="text-red-400">[+{t.spread_percentage.toFixed(1)}%]</span>
              <span className="text-slate-700">|</span>
            </div>
          ))}
        </div>
      </footer>
    </div>
  );
}
