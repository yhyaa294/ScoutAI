'use client';

import React, { useState } from 'react';
import Image from 'next/image';

interface ScrapeResponse {
  status: string;
  data?: any;
  raw_ai_response?: string;
  error?: string;
}

export default function Home() {
  const [url, setUrl] = useState('');
  const [instruction, setInstruction] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<ScrapeResponse | null>(null);
  const [isExpanded, setIsExpanded] = useState(false);

  const handleScrape = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url || !instruction) return;

    setIsLoading(true);
    setResult(null);
    setIsExpanded(false);

    let targetUrl = url;
    if (!targetUrl.startsWith('http://') && !targetUrl.startsWith('https://')) {
      targetUrl = 'https://' + targetUrl;
    }

    try {
      const response = await fetch('http://127.0.0.1:8000/api/v1/scrape', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: targetUrl, instruction }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setResult(data);
      if (JSON.stringify(data).length < 500) setIsExpanded(true);

    } catch (error: any) {
      console.error('Error scraping:', error);
      setResult({
        status: 'error',
        error: error.message || 'Failed to connect to backend.',
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleCopy = () => {
    if (!result) return;
    const text = JSON.stringify(result.data || result.raw_ai_response, null, 2);
    navigator.clipboard.writeText(text).then(() => alert('Data Copied!'));
  };

  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-4 md:p-8 gap-8 relative overflow-hidden">
      
      {/* Background Ambient Glow */}
      <div className="absolute top-[-10%] left-1/2 -translate-x-1/2 w-[500px] h-[500px] bg-red-900/20 rounded-full blur-[100px] pointer-events-none"></div>

      {/* HEADER SECTION */}
      <header className="flex flex-col items-center text-center z-10 space-y-4">
        <div className="relative w-24 h-24 transition-transform hover:scale-105 duration-500">
            <Image 
                src="/scoutai-logo.png" 
                alt="ScoutAI Logo" 
                fill
                className="object-contain drop-shadow-[0_0_15px_rgba(220,38,38,0.6)]"
            />
        </div>
        <div>
          <h1 className="text-4xl md:text-5xl font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-r from-white via-gray-200 to-gray-500">
            Scout<span className="text-red-500">AI</span>
          </h1>
          <p className="text-red-500/80 font-mono text-sm tracking-[0.2em] uppercase mt-1">
            Operational Intelligence
          </p>
        </div>
      </header>

      {/* MAIN INTERFACE CARD */}
      <div className="w-full max-w-md md:max-w-xl glass-panel rounded-2xl p-6 md:p-8 z-10 animate-in fade-in slide-in-from-bottom-8 duration-700">
        <form onSubmit={handleScrape} className="flex flex-col gap-6">
          
          {/* URL Field */}
          <div className="space-y-2">
            <label htmlFor="url" className="text-xs font-bold text-gray-400 uppercase tracking-wider ml-1">
              Target Endpoint
            </label>
            <div className="relative group">
              <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <svg className="h-5 w-5 text-gray-500 group-focus-within:text-red-500 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"/></svg>
              </div>
              <input
                id="url"
                type="text"
                required
                placeholder="https://example.com"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                className="w-full bg-black/60 border border-white/10 rounded-xl py-4 pl-11 pr-4 text-gray-100 placeholder-gray-600 focus:outline-none focus:ring-2 focus:ring-red-500/50 focus:border-transparent transition-all"
              />
            </div>
          </div>

          {/* Instruction Field */}
          <div className="space-y-2">
            <label htmlFor="instruction" className="text-xs font-bold text-gray-400 uppercase tracking-wider ml-1">
              Extraction Directive
            </label>
            <div className="relative group">
              <div className="absolute top-4 left-0 pl-4 flex items-start pointer-events-none">
                 <svg className="h-5 w-5 text-gray-500 group-focus-within:text-red-500 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01"/></svg>
              </div>
              <textarea
                id="instruction"
                required
                rows={3}
                placeholder="Describe the data to extract..."
                value={instruction}
                onChange={(e) => setInstruction(e.target.value)}
                className="w-full bg-black/60 border border-white/10 rounded-xl py-4 pl-11 pr-4 text-gray-100 placeholder-gray-600 focus:outline-none focus:ring-2 focus:ring-red-500/50 focus:border-transparent transition-all resize-none"
              />
            </div>
          </div>

          {/* START BUTTON */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full mt-2 py-4 px-6 rounded-xl bg-gradient-to-r from-red-700 to-orange-600 text-white font-bold text-lg tracking-widest uppercase shadow-lg shadow-red-900/20 hover:shadow-[0_0_30px_rgba(220,38,38,0.4)] hover:scale-[1.01] active:scale-[0.98] transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-3"
          >
            {isLoading ? (
                <>
                 <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                 </svg>
                 Executing...
                </>
            ) : (
                'Initialize Scan'
            )}
          </button>

        </form>
      </div>

      {/* RESULT SECTION */}
      {result && (
        <div className="w-full max-w-md md:max-w-2xl glass-panel rounded-2xl overflow-hidden animate-in slide-in-from-bottom-4 fade-in duration-500 z-10">
            
            {/* Result Header */}
            <div className="bg-white/5 px-6 py-4 flex items-center justify-between border-b border-white/10">
                <div className="flex items-center gap-3">
                    <span className={`flex h-3 w-3 rounded-full ${result.status === 'success' ? 'bg-green-500 shadow-[0_0_8px_#22c55e]' : 'bg-red-500'}`}></span>
                    <h3 className="font-mono text-sm text-gray-300 uppercase tracking-wider">
                        Status: <span className={result.status === 'success' ? 'text-green-400' : 'text-red-400'}>{result.status}</span>
                    </h3>
                </div>
                <button 
                    onClick={handleCopy}
                    className="text-xs font-bold text-red-400 hover:text-white uppercase tracking-widest transition-colors"
                >
                    [ Copy JSON ]
                </button>
            </div>

            {/* Error Message */}
            {result.error && (
                <div className="p-6 bg-red-950/30 border-b border-red-500/20">
                    <p className="text-red-400 font-mono text-sm break-words">Error: {result.error}</p>
                </div>
            )}

            {/* Data Viewer */}
            <div className="bg-[#050505] relative">
                <div className={`overflow-hidden transition-all duration-500 ${isExpanded ? 'max-h-full' : 'max-h-[350px]'}`}>
                    <pre className="p-6 font-mono text-xs md:text-sm leading-loose">
                        {/* Custom syntax highlighting simulation via CSS variables in globals */}
                        <code className="text-green-400/90">
                            {JSON.stringify(result.data || result.raw_ai_response, null, 2)}
                        </code>
                    </pre>
                    {!isExpanded && (
                        <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-[#050505] to-transparent pointer-events-none"></div>
                    )}
                </div>
                
                <button 
                    onClick={() => setIsExpanded(!isExpanded)}
                    className="w-full py-3 bg-white/5 hover:bg-white/10 border-t border-white/10 text-gray-400 text-xs uppercase tracking-widest transition-colors"
                >
                    {isExpanded ? 'Collapse Data' : 'Expand Data View'}
                </button>
            </div>
        </div>
      )}

      {/* Footer */}
      <footer className="text-gray-600 text-xs font-mono mt-auto pt-8 pb-4 z-10">
        SCOUT_AI_SYSTEM // V.1.0.0
      </footer>

    </main>
  );
}
