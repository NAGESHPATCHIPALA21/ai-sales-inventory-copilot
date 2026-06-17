import React, { useState, useEffect } from 'react';
import { MessageSquare, LayoutDashboard, ShieldAlert, Sparkles, Database, Wifi, WifiOff } from 'lucide-react';
import ChatInterface from './components/ChatInterface';
import Dashboard from './components/Dashboard';
import InventoryAlerts from './components/InventoryAlerts';

function App() {
  const [activeTab, setActiveTab] = useState('chat');
  const [dbHealthy, setDbHealthy] = useState(false);
  const [checkingHealth, setCheckingHealth] = useState(true);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/health`);
        const data = await response.json();
        if (data.status === 'healthy') {
          setDbHealthy(true);
        } else {
          setDbHealthy(false);
        }
      } catch (err) {
        setDbHealthy(false);
      } finally {
        setCheckingHealth(false);
      }
    };

    checkHealth();
    // Re-check health every 30 seconds
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex h-screen bg-darkBg text-slate-100 overflow-hidden font-sans">
      
      {/* Sidebar */}
      <div className="w-64 bg-darkCard border-r border-darkBorder flex flex-col justify-between shrink-0">
        <div>
          {/* Brand Logo */}
          <div className="p-6 border-b border-darkBorder flex items-center space-x-3 bg-darkBg/20">
            <div className="bg-indigoPrimary p-2 rounded-xl text-white shadow-lg shadow-indigoPrimary/30">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-extrabold text-sm tracking-tight text-slate-50 uppercase">Copilot</h1>
              <p className="text-[10px] text-cyanSecondary font-semibold tracking-wider font-mono">BEVERAGE BI</p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="p-4 space-y-1">
            <button
              onClick={() => setActiveTab('chat')}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 ${
                activeTab === 'chat'
                  ? 'bg-indigoPrimary text-slate-50 shadow-md shadow-indigoPrimary/10'
                  : 'text-slate-400 hover:bg-slate-900/40 hover:text-slate-100'
              }`}
            >
              <MessageSquare className="w-4 h-4" />
              <span>Chat Copilot</span>
            </button>

            <button
              onClick={() => setActiveTab('dashboard')}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 ${
                activeTab === 'dashboard'
                  ? 'bg-indigoPrimary text-slate-50 shadow-md shadow-indigoPrimary/10'
                  : 'text-slate-400 hover:bg-slate-900/40 hover:text-slate-100'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>Executive Dashboard</span>
            </button>

            <button
              onClick={() => setActiveTab('alerts')}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 ${
                activeTab === 'alerts'
                  ? 'bg-indigoPrimary text-slate-50 shadow-md shadow-indigoPrimary/10'
                  : 'text-slate-400 hover:bg-slate-900/40 hover:text-slate-100'
              }`}
            >
              <ShieldAlert className="w-4 h-4" />
              <span>Inventory Risks</span>
            </button>
          </nav>
        </div>

        {/* System Diagnostics Status */}
        <div className="p-4 border-t border-darkBorder bg-darkBg/10 space-y-2.5">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500 font-medium font-mono">API GATEWAY</span>
            <span className="flex items-center gap-1 font-semibold">
              {checkingHealth ? (
                <span className="text-slate-500">Checking...</span>
              ) : dbHealthy ? (
                <span className="text-emerald-500 flex items-center gap-1">
                  <Wifi className="w-3.5 h-3.5" /> ONLINE
                </span>
              ) : (
                <span className="text-rose-500 flex items-center gap-1">
                  <WifiOff className="w-3.5 h-3.5" /> OFFLINE
                </span>
              )}
            </span>
          </div>
          <div className="text-[10px] text-slate-500 leading-normal">
            AI Sales & Inventory Copilot v1.0.0. Operating with Gemini NL interface.
          </div>
        </div>

      </div>

      {/* Main View Area */}
      <div className="flex-1 flex flex-col overflow-hidden bg-gradient-radial from-darkCard/10 to-darkBg">
        {/* Top Navbar */}
        <header className="h-16 border-b border-darkBorder bg-darkCard/40 flex items-center justify-between px-6 shrink-0">
          <div className="flex items-center space-x-2">
            <h2 className="text-lg font-bold text-slate-200">AI Sales & Inventory Copilot</h2>
            <span className="h-4 w-px bg-darkBorder" />
            <span className="text-xs text-slate-400 font-medium">FMCG Beverage Analytics</span>
          </div>

          <div className="flex items-center space-x-3">
            <span className="text-xs font-mono bg-darkBg border border-darkBorder px-2.5 py-1 rounded-md text-slate-400">
              Region Filter: All
            </span>
          </div>
        </header>

        {/* Content Portal */}
        <main className="flex-1 overflow-y-auto">
          {activeTab === 'chat' && <ChatInterface />}
          {activeTab === 'dashboard' && <Dashboard />}
          {activeTab === 'alerts' && <InventoryAlerts />}
        </main>
      </div>

    </div>
  );
}

export default App;
