import React, { useState, useEffect } from 'react';
import { Database, TrendingUp, DollarSign, RefreshCw, Award } from 'lucide-react';

const Dashboard = () => {
  const [dbStatus, setDbStatus] = useState(null);
  const [campaigns, setCampaigns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const apiBase = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      
      const [dbRes, campRes] = await Promise.all([
        fetch(`${apiBase}/api/database-status`),
        fetch(`${apiBase}/api/campaign-roi`)
      ]);
      
      const dbData = await dbRes.json();
      const campData = await campRes.json();
      
      setDbStatus(dbData);
      setCampaigns(campData);
    } catch (err) {
      console.error(err);
      setError("Failed to sync dashboard analytics. Please ensure the FastAPI backend is running.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const totalSpend = campaigns.reduce((acc, c) => acc + c.spend, 0);
  const totalSales = campaigns.reduce((acc, c) => acc + c.attributed_sales, 0);
  const overallRoi = totalSpend > 0 ? (totalSales / totalSpend).toFixed(2) : '0.00';

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Executive Dashboard & Campaigns</h2>
          <p className="text-sm text-slate-400">Marketing attribution analytics, database metrics, and campaign performance indicators</p>
        </div>
        <button
          onClick={fetchData}
          disabled={loading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-darkBorder hover:border-indigoPrimary text-slate-300 text-xs bg-darkCard/40 transition-all duration-200"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </button>
      </div>

      {error && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/20 text-rose-400 rounded-lg text-sm">
          {error}
        </div>
      )}

      {/* Database Diagnostic Status */}
      {dbStatus && (
        <div className="glass-panel p-5 rounded-xl border border-darkBorder/60 space-y-4">
          <div className="flex items-center justify-between border-b border-darkBorder/40 pb-3">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
              <Database className="w-4 h-4 text-cyanSecondary" /> DATABASE DIAGNOSTIC PORTAL
            </h3>
            <span className="text-[10px] uppercase font-bold font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-500 border border-emerald-500/20">
              Active Connection ({dbStatus.db_type})
            </span>
          </div>
          
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            {Object.entries(dbStatus.table_counts).map(([table, count]) => (
              <div key={table} className="bg-darkBg/60 p-3 rounded-lg border border-darkBorder/40 text-center">
                <div className="text-[10px] text-slate-400 uppercase tracking-wider font-mono">{table}</div>
                <div className="text-lg font-bold text-indigoPrimary font-mono mt-1">
                  {count === -1 ? 'Error' : count.toLocaleString()}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Campaign Statistics Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-panel p-4 rounded-xl flex items-center space-x-4">
          <div className="bg-indigoPrimary/10 text-indigoPrimary p-3 rounded-lg">
            <DollarSign className="w-6 h-6" />
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-100">
              {loading ? '...' : `$${totalSpend.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`}
            </div>
            <div className="text-xs text-slate-400">Total Campaign Investment</div>
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl flex items-center space-x-4">
          <div className="bg-cyanSecondary/10 text-cyanSecondary p-3 rounded-lg">
            <TrendingUp className="w-6 h-6" />
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-100">
              {loading ? '...' : `$${totalSales.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`}
            </div>
            <div className="text-xs text-slate-400">Attributed Marketing Revenue</div>
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl flex items-center space-x-4">
          <div className="bg-emerald-500/10 text-emerald-500 p-3 rounded-lg">
            <Award className="w-6 h-6" />
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-100">
              {loading ? '...' : `${overallRoi}x`}
            </div>
            <div className="text-xs text-slate-400">Total Marketing ROI</div>
          </div>
        </div>
      </div>

      {/* Campaigns Data Table */}
      {!loading && campaigns.length > 0 && (
        <div className="glass-panel rounded-xl overflow-hidden shadow-2xl">
          <div className="p-4 border-b border-darkBorder/40 bg-darkCard/40">
            <h3 className="text-sm font-bold text-slate-200">Attribution ROI Leaderboard</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-darkBg/60 text-xs text-slate-400 uppercase border-b border-darkBorder font-mono">
                <tr>
                  <th className="px-6 py-4">Campaign Name</th>
                  <th className="px-6 py-4">Target Product</th>
                  <th className="px-6 py-4 text-right">Spend</th>
                  <th className="px-6 py-4 text-right">Impressions</th>
                  <th className="px-6 py-4 text-right">Clicks</th>
                  <th className="px-6 py-4 text-center">CTR %</th>
                  <th className="px-6 py-4 text-center">CVR %</th>
                  <th className="px-6 py-4 text-right">Attributed Revenue</th>
                  <th className="px-6 py-4 text-center">ROI</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-darkBorder/40">
                {campaigns.map((camp, index) => (
                  <tr key={index} className="hover:bg-slate-900/20 transition-colors">
                    <td className="px-6 py-4">
                      <div className="font-semibold text-slate-200">{camp.campaign_name}</div>
                      <div className="text-[10px] text-slate-500 font-mono">ID: {camp.campaign_id}</div>
                    </td>
                    <td className="px-6 py-4 text-slate-300 font-medium">{camp.product_name}</td>
                    <td className="px-6 py-4 text-right font-mono">${camp.spend.toLocaleString()}</td>
                    <td className="px-6 py-4 text-right font-mono text-slate-400">{camp.impressions.toLocaleString()}</td>
                    <td className="px-6 py-4 text-right font-mono text-slate-400">{camp.clicks.toLocaleString()}</td>
                    <td className="px-6 py-4 text-center font-mono text-slate-400">{camp.ctr_pct}%</td>
                    <td className="px-6 py-4 text-center font-mono text-slate-400">{camp.cvr_pct}%</td>
                    <td className="px-6 py-4 text-right font-mono text-slate-200 font-semibold">${camp.attributed_sales.toLocaleString()}</td>
                    <td className="px-6 py-4 text-center">
                      <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${
                        camp.roi >= 2.5 
                          ? 'bg-emerald-500/10 text-emerald-500 border border-emerald-500/20' 
                          : camp.roi >= 1.5 
                          ? 'bg-indigoPrimary/10 text-indigoPrimary border border-indigoPrimary/20' 
                          : 'bg-rose-500/10 text-rose-500 border border-rose-500/20'
                      }`}>
                        {camp.roi}x
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
