import React, { useState, useEffect } from 'react';
import { ShieldAlert, AlertTriangle, CheckCircle, RefreshCw, Layers, ShoppingBag } from 'lucide-react';

const InventoryAlerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchAlerts = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/inventory-alerts`);
      const data = await response.json();
      setAlerts(data);
    } catch (err) {
      console.error(err);
      setError("Failed to fetch inventory warnings. Make sure the backend API server is online.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  const stockouts = alerts.filter(a => a.status === 'STOCKOUT');
  const lowStock = alerts.filter(a => a.status === 'CRITICAL_LOW_STOCK');

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Inventory Risk Manager</h2>
          <p className="text-sm text-slate-400">Real-time stockout and critical depletion warnings across all store formats</p>
        </div>
        <button
          onClick={fetchAlerts}
          disabled={loading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-darkBorder hover:border-indigoPrimary text-slate-300 text-xs bg-darkCard/40 transition-all duration-200"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </button>
      </div>

      {/* Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-panel p-4 rounded-xl flex items-center space-x-4">
          <div className="bg-rose-500/10 text-rose-500 p-3 rounded-lg">
            <ShieldAlert className="w-6 h-6" />
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-100">{stockouts.length}</div>
            <div className="text-xs text-slate-400">Active Stockouts</div>
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl flex items-center space-x-4">
          <div className="bg-amber-500/10 text-amber-500 p-3 rounded-lg">
            <AlertTriangle className="w-6 h-6" />
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-100">{lowStock.length}</div>
            <div className="text-xs text-slate-400">Critical Low Stock Items</div>
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl flex items-center space-x-4">
          <div className="bg-emerald-500/10 text-emerald-500 p-3 rounded-lg">
            <CheckCircle className="w-6 h-6" />
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-100">
              {loading ? '...' : alerts.length === 0 ? 'Optimal' : `${40 * 20 - alerts.length} / 800`}
            </div>
            <div className="text-xs text-slate-400">Healthy SKUs (Stores × Products)</div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      {loading ? (
        <div className="flex justify-center py-12">
          <span className="text-slate-400 text-sm font-mono flex items-center gap-1.5">
            <RefreshCw className="w-4 h-4 animate-spin text-indigoPrimary" /> Analyzing database inventory tables...
          </span>
        </div>
      ) : error ? (
        <div className="glass-panel p-6 rounded-xl border-rose-500/20 text-center space-y-3">
          <ShieldAlert className="w-12 h-12 text-rose-500 mx-auto" />
          <p className="text-sm text-slate-300">{error}</p>
          <button 
            onClick={fetchAlerts}
            className="px-4 py-2 bg-indigoPrimary text-slate-50 text-xs rounded-lg hover:bg-indigoPrimary/90 transition-colors"
          >
            Try Again
          </button>
        </div>
      ) : alerts.length === 0 ? (
        <div className="glass-panel p-12 rounded-xl text-center space-y-2">
          <CheckCircle className="w-12 h-12 text-emerald-500 mx-auto" />
          <h3 className="text-slate-200 font-medium">No inventory risks detected!</h3>
          <p className="text-xs text-slate-400">All product counts are within safety parameters for the current week.</p>
        </div>
      ) : (
        <div className="glass-panel rounded-xl overflow-hidden shadow-2xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-darkBg/60 text-xs text-slate-400 uppercase border-b border-darkBorder font-mono">
                <tr>
                  <th className="px-6 py-4">Store Location</th>
                  <th className="px-6 py-4">Product / SKU</th>
                  <th className="px-6 py-4">Category</th>
                  <th className="px-6 py-4 text-center">Closing Stock</th>
                  <th className="px-6 py-4 text-center">Sales/Wk</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4">Logistics Recommendation</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-darkBorder/40">
                {alerts.map((alert, index) => (
                  <tr key={index} className="hover:bg-slate-900/20 transition-colors">
                    <td className="px-6 py-4">
                      <div className="font-semibold text-slate-200">{alert.store_name}</div>
                      <div className="text-[10px] text-slate-500 font-mono">ID: {alert.store_id}</div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="font-semibold text-slate-200">{alert.product_name}</div>
                      <div className="text-[10px] text-slate-500 font-mono">ID: {alert.product_id}</div>
                    </td>
                    <td className="px-6 py-4">
                      <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-400 flex items-center w-max gap-1">
                        <Layers className="w-3 h-3" /> {alert.category}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-center font-semibold text-slate-200 font-mono">
                      {alert.closing_stock}
                    </td>
                    <td className="px-6 py-4 text-center font-mono text-slate-400">
                      {alert.units_sold}
                    </td>
                    <td className="px-6 py-4">
                      <span className={`text-[10px] font-bold px-2 py-1 rounded-full flex items-center gap-1 w-max ${
                        alert.status === 'STOCKOUT' 
                          ? 'bg-rose-500/10 text-rose-500 border border-rose-500/20' 
                          : 'bg-amber-500/10 text-amber-500 border border-amber-500/20'
                      }`}>
                        {alert.status === 'STOCKOUT' ? <ShieldAlert className="w-3 h-3" /> : <AlertTriangle className="w-3 h-3" />}
                        {alert.status === 'STOCKOUT' ? 'STOCKOUT' : 'LOW STOCK'}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-xs text-slate-300 max-w-sm bg-slate-900/40 p-2 rounded border border-darkBorder/40 italic">
                        {alert.recommendation}
                      </p>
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

export default InventoryAlerts;
