'use client';

import React from 'react';

interface ScrapeJob {
  id: string;
  url: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  result_data?: any;
  created_at: string;
}

interface HistoryTableProps {
  jobs: ScrapeJob[];
  onViewData: (job: ScrapeJob) => void;
}

const HistoryTable: React.FC<HistoryTableProps> = ({ jobs, onViewData }) => {
  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'completed':
        return <span className="px-2 py-1 text-xs font-semibold rounded-full bg-green-500/20 text-green-400 border border-green-500/30">Completed</span>;
      case 'failed':
        return <span className="px-2 py-1 text-xs font-semibold rounded-full bg-red-500/20 text-red-400 border border-red-500/30">Failed</span>;
      case 'processing':
        return <span className="px-2 py-1 text-xs font-semibold rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30 animate-pulse">Processing</span>;
      default:
        return <span className="px-2 py-1 text-xs font-semibold rounded-full bg-yellow-500/20 text-yellow-400 border border-yellow-500/30">Pending</span>;
    }
  };

  return (
    <div className="w-full overflow-hidden rounded-xl border border-slate-700 bg-slate-800/50 backdrop-blur-sm shadow-xl">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm text-slate-400">
          <thead className="bg-slate-900/50 text-slate-200 uppercase text-xs font-medium">
            <tr>
              <th className="px-6 py-4">Job ID</th>
              <th className="px-6 py-4">Target URL</th>
              <th className="px-6 py-4">Status</th>
              <th className="px-6 py-4">Date</th>
              <th className="px-6 py-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700">
            {jobs.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-6 py-8 text-center text-slate-500">
                  No history found. Start your first scout!
                </td>
              </tr>
            ) : (
              jobs.map((job) => (
                <tr key={job.id} className="hover:bg-slate-700/30 transition-colors">
                  <td className="px-6 py-4 font-mono text-xs text-slate-500 truncate max-w-[100px]" title={job.id}>
                    {job.id.slice(0, 8)}...
                  </td>
                  <td className="px-6 py-4 truncate max-w-[250px] text-slate-300" title={job.url}>
                    {job.url}
                  </td>
                  <td className="px-6 py-4">{getStatusBadge(job.status)}</td>
                  <td className="px-6 py-4 text-xs">
                    {new Date(job.created_at).toLocaleDateString()} {new Date(job.created_at).toLocaleTimeString()}
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button
                      onClick={() => onViewData(job)}
                      className="text-indigo-400 hover:text-indigo-300 hover:underline text-xs font-medium transition-colors"
                    >
                      View Data
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default HistoryTable;
