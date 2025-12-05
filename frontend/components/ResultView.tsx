'use client';

import React from 'react';

interface ResultViewProps {
  jobId: string;
  data: any;
  onClose: () => void;
}

const ResultView: React.FC<ResultViewProps> = ({ jobId, data, onClose }) => {
  // Determine view type based on data structure
  const isArray = Array.isArray(data);
  const isObject = typeof data === 'object' && data !== null && !isArray;
  
  // Helper to flatten object for CSV
  const flattenObject = (obj: any, prefix = ''): any => {
    return Object.keys(obj).reduce((acc: any, k: string) => {
      const pre = prefix.length ? prefix + '.' : '';
      if (typeof obj[k] === 'object' && obj[k] !== null && !Array.isArray(obj[k])) {
        Object.assign(acc, flattenObject(obj[k], pre + k));
      } else {
        acc[pre + k] = obj[k];
      }
      return acc;
    }, {});
  };

  const handleExportCSV = () => {
    if (!data) return;

    let csvContent = "data:text/csv;charset=utf-8,";
    let items: any[] = [];

    if (isArray) {
      if (data.length > 0 && (typeof data[0] !== 'object' || data[0] === null)) {
          // Handle array of primitives
          items = data.map((val: any) => ({ "Value": val }));
      } else {
          items = data.map((item: any) => flattenObject(item));
      }
    } else if (isObject) {
      items = [flattenObject(data)];
    } else {
        alert("Cannot export simple text to CSV");
        return;
    }

    if (items.length === 0) return;

    // Headers
    const headers = Object.keys(items[0]);
    csvContent += headers.join(",") + "\r\n";

    // Rows
    items.forEach(item => {
        const row = headers.map(header => {
            const val = item[header] !== undefined ? item[header] : "";
            return `"${String(val).replace(/"/g, '""')}"`; // Escape quotes
        }).join(",");
        csvContent += row + "\r\n";
    });

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `scout_result_${jobId.slice(0,8)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const renderContent = () => {
    if (!data) return <div className="text-slate-500">No data available</div>;

    if (isArray && data.length > 0) {
      // Check if array contains primitives
      const firstItem = data[0];
      const isPrimitive = typeof firstItem !== 'object' || firstItem === null;

      if (isPrimitive) {
         return (
            <div className="overflow-x-auto">
                <table className="w-full text-left text-xs text-slate-300">
                    <thead className="bg-slate-900/80 text-slate-400 uppercase font-medium sticky top-0">
                        <tr><th className="px-4 py-3 border-b border-slate-700">Value</th></tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800">
                        {data.map((item: any, i: number) => (
                            <tr key={i} className="hover:bg-slate-800/50">
                                <td className="px-4 py-3 whitespace-pre-wrap">{String(item)}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
         );
      }

      const headers = Object.keys(data[0]);
      return (
        <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-900/80 text-slate-400 uppercase font-medium sticky top-0">
                <tr>
                  {headers.map(h => <th key={h} className="px-4 py-3 border-b border-slate-700">{h}</th>)}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {data.map((row: any, i: number) => (
                  <tr key={i} className="hover:bg-slate-800/50">
                    {headers.map(h => (
                      <td key={h} className="px-4 py-3 whitespace-pre-wrap max-w-[200px] truncate">
                         {typeof row[h] === 'object' ? JSON.stringify(row[h]) : String(row[h])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
        </div>
      );
    }

    if (isObject) {
      return (
         <div className="space-y-2">
            {Object.entries(data).map(([key, value]) => (
                <div key={key} className="flex flex-col sm:flex-row border-b border-slate-800 pb-2 last:border-0">
                    <span className="text-indigo-400 font-mono text-xs font-bold uppercase sm:w-1/3">{key}</span>
                    <span className="text-slate-300 text-sm sm:w-2/3 break-words">
                        {typeof value === 'object' ? (
                           <pre className="text-xs bg-slate-900 p-2 rounded mt-1">{JSON.stringify(value, null, 2)}</pre>
                        ) : String(value)}
                    </span>
                </div>
            ))}
         </div>
      );
    }

    // Fallback for string/number
    return <pre className="text-sm text-slate-300 whitespace-pre-wrap">{JSON.stringify(data, null, 2)}</pre>;
  };

  return (
    <div className="rounded-2xl border border-slate-700 bg-slate-800/50 shadow-2xl backdrop-blur-sm overflow-hidden flex flex-col h-[600px]">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-slate-700 bg-slate-900/50">
        <div>
             <h3 className="font-bold text-slate-200">Mission Result</h3>
             <p className="font-mono text-indigo-400 text-xs opacity-75">{jobId}</p>
        </div>
        
        <div className="flex gap-2">
             <button 
                onClick={handleExportCSV}
                className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold rounded-md transition-colors flex items-center gap-1"
                title="Export to CSV"
             >
                <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path></svg>
                Export CSV
             </button>
             <button 
                onClick={onClose}
                className="px-3 py-1.5 text-slate-400 hover:text-white hover:bg-slate-700/50 rounded-md text-xs transition-colors"
             >
                Close
             </button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-4 bg-slate-950/50">
         {renderContent()}
      </div>
    </div>
  );
};

export default ResultView;
