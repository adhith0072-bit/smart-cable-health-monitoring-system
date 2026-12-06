import { useState, useEffect } from 'react';
import toast from 'react-hot-toast';
import {
  fetchRecords,
  fetchStats,
  fetchSensorData,
  fetchLatestRecord,
} from '../api/api';
import LiveStatusSection from '../components/LiveStatusSection';
import LiveThermalImage from '../components/LiveThermalImage';
import SensorDataPanel from '../components/SensorDataPanel';
import FaultHistoryTable from '../components/FaultHistoryTable';
import TrendChart from '../components/TrendChart';
import ImageGalleryModal from '../components/ImageGalleryModal';
import SystemInfoSection from '../components/SystemInfoSection';
import ManualAnalysis from '../components/ManualAnalysis';
import { Activity, Camera, Layers, Settings, Bell, Search } from 'lucide-react';

function DashboardProfessional() {
  const [activeTab, setActiveTab] = useState('live');
  const [records, setRecords] = useState([]);
  const [latestRecord, setLatestRecord] = useState(null);
  const [stats, setStats] = useState({
    total: 0,
    byStatus: { normal: 0, warning: 0, fault: 0 },
    averageConfidence: 0,
  });
  const [sensorData, setSensorData] = useState({});
  const [lastFaultTimestamp, setLastFaultTimestamp] = useState(null);
  const [galleryOpen, setGalleryOpen] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);
  const [error, setError] = useState(null);

  const loadData = async () => {
    try {
      setError(null);
      const [recordsData, statsData, sensorsData, latestData] = await Promise.all([
        fetchRecords(50),
        fetchStats(),
        fetchSensorData(),
        fetchLatestRecord(),
      ]);

      const newRecords = recordsData.data || [];

      // Check for new fault from real-time stream
      if (latestData?.label === 'FAULT' && latestData.timestamp !== lastFaultTimestamp) {
        setLastFaultTimestamp(latestData.timestamp);
        toast.error('🚨 FAULT DETECTED: Immediate attention required!', {
          duration: 10000,
          position: 'top-center',
          style: {
            background: '#991B1B',
            color: '#fff',
            border: '1px solid #EF4444',
            fontSize: '14px',
            fontWeight: 'bold'
          }
        });
      }

      setRecords(newRecords);
      setLatestRecord(latestData);
      setStats(statsData);
      setSensorData(sensorsData);
    } catch (error) {
      console.error('Error loading data:', error);
      // Don't show toast every 2s for errors to avoid spam, just show in UI
      setError('Connection to AI Node lost. Retrying...');
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 3000);
    return () => clearInterval(interval);
  }, [lastFaultTimestamp]);

  return (
    <div className="min-h-screen bg-mesh bg-slate-950 text-slate-100 p-4 font-sans selection:bg-blue-500/30">
      <div className="max-w-7xl mx-auto">
        {/* Navigation / Header */}
        <header className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-8 mt-2 px-2">
          <div>
            <div className="flex items-center gap-2 mb-1">
               <Activity className="w-5 h-5 text-blue-500" />
               <span className="text-xs font-black tracking-[0.3em] uppercase text-blue-500/80">AI INFRASTRUCTURE MONITOR</span>
            </div>
            <h1 className="text-4xl font-extrabold tracking-tight text-white flex items-center gap-3">
              Cable Health <span className="text-gradient">Diagnostics</span>
            </h1>
          </div>
          
          <div className="flex items-center gap-3">
             <div className="hidden lg:flex items-center gap-2 bg-slate-900/50 border border-slate-800 rounded-full px-4 py-2">
                <Search className="w-4 h-4 text-slate-500" />
                <input type="text" placeholder="Search logs..." className="bg-transparent border-none outline-none text-xs w-32" />
             </div>
             <button className="p-2.5 bg-slate-900 border border-slate-800 rounded-xl hover:bg-slate-800 transition-colors">
                <Bell className="w-5 h-5 text-slate-400" />
             </button>
             <button
               onClick={() => setGalleryOpen(true)}
               className="flex items-center gap-2 bg-gradient-to-br from-blue-600 to-indigo-700 hover:from-blue-500 hover:to-indigo-600 text-white px-6 py-2.5 rounded-xl font-bold shadow-lg shadow-blue-500/20 transition-all active:scale-95"
             >
               <Camera className="w-4 h-4" />
               Thermal Gallery
             </button>
          </div>
        </header>

        {/* Global Connection Alert */}
        {error && (
          <div className="mb-6 animate-pulse p-4 bg-red-950/30 border border-red-500/30 rounded-2xl flex items-center justify-center gap-3">
            <div className="w-2 h-2 bg-red-500 rounded-full" />
            <p className="text-xs font-medium text-red-300 uppercase tracking-widest">{error}</p>
          </div>
        )}

        {/* Tab Selection */}
        <div className="flex items-center gap-2 mb-8 bg-slate-900/50 p-1.5 rounded-2xl w-fit border border-slate-800">
           <button 
             onClick={() => setActiveTab('live')}
             className={`px-6 py-2 rounded-xl text-xs font-bold transition-all ${
               activeTab === 'live' ? 'bg-slate-800 text-white shadow-inner' : 'text-slate-500 hover:text-slate-300'
             }`}
           >
             Live Monitoring
           </button>
           <button 
             onClick={() => setActiveTab('manual')}
             className={`px-6 py-2 rounded-xl text-xs font-bold transition-all ${
               activeTab === 'manual' ? 'bg-slate-800 text-white shadow-inner' : 'text-slate-500 hover:text-slate-300'
             }`}
           >
             Local Analysis Lab
           </button>
           <button 
             className="px-6 py-2 rounded-xl text-xs font-bold text-slate-700 cursor-not-allowed hidden md:block"
           >
             Predictive Trends
           </button>
        </div>

        {activeTab === 'live' ? (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-1">
                <LiveStatusSection latestRecord={latestRecord} />
              </div>
              <div className="lg:col-span-2">
                <SystemInfoSection
                  stats={stats}
                  lastUpdate={latestRecord?.timestamp}
                  fpsRate={2}
                />
              </div>
            </div>

            <div className="grid grid-cols-1 xl:grid-cols-5 gap-6">
              <div className="xl:col-span-3">
                <LiveThermalImage
                  latestImage={latestRecord?.image}
                  loading={false}
                />
              </div>
              <div className="xl:col-span-2">
                <SensorDataPanel sensorData={sensorData} />
              </div>
            </div>

            {records.length > 0 && <TrendChart records={records} />}
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-6 animate-in fade-in duration-500">
            <ManualAnalysis liveSensorData={sensorData} />
          </div>
        )}

        {/* Detection History */}
        <div className="mt-12 space-y-6">
          <div className="flex items-center justify-between px-2">
            <div className="flex items-center gap-3">
               <Layers className="text-blue-500 w-6 h-6" />
               <h2 className="text-2xl font-bold text-white">Detection History</h2>
            </div>
            <div className="flex items-center gap-2 text-[10px] text-slate-500 uppercase tracking-widest font-bold">
               <div className="w-2 h-2 bg-green-500 rounded-full" /> Normal
               <div className="w-2 h-2 bg-amber-500 rounded-full ml-4" /> Warning
               <div className="w-2 h-2 bg-red-500 rounded-full ml-4" /> Fault
            </div>
          </div>

          <div className="glass-panel rounded-3xl overflow-hidden">
            {records.length > 0 ? (
              <FaultHistoryTable
                records={records}
                onImageClick={(record) => setSelectedImage(record)}
              />
            ) : (
              <div className="p-24 text-center">
                <div className="inline-flex p-4 bg-slate-900 rounded-full mb-4">
                  <Activity className="w-8 h-8 text-slate-700" />
                </div>
                <p className="text-slate-500 font-medium">No diagnostic history available.</p>
              </div>
            )}
          </div>
        </div>

        {/* Modal Fix (Glass Style) */}
        {selectedImage && (
          <div 
            className="fixed inset-0 z-[100] bg-black/80 backdrop-blur-xl flex items-center justify-center p-4 animate-in fade-in duration-300"
            onClick={() => setSelectedImage(null)}
          >
            <div 
              className="glass-panel rounded-3xl max-w-2xl w-full border-slate-700/50 overflow-hidden shadow-2xl"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="p-6 border-b border-white/5 flex items-center justify-between">
                <div>
                  <h3 className="text-xl font-bold text-white">Spatial Thermal Profile</h3>
                  <p className="text-xs text-slate-500 mt-1">{new Date(selectedImage.timestamp).toLocaleString()}</p>
                </div>
                <button
                  onClick={() => setSelectedImage(null)}
                  className="p-2 bg-white/5 hover:bg-white/10 rounded-full transition-colors"
                >
                  <Settings className="w-5 h-5" />
                </button>
              </div>
              <div className="p-8 space-y-6">
                <div className="relative rounded-2xl overflow-hidden border border-white/10 group">
                  <img
                    src={`data:image/jpeg;base64,${selectedImage.image}`}
                    alt="Full thermal capture"
                    className="w-full h-auto"
                  />
                  <div className="absolute inset-0 bg-blue-500/5 group-hover:bg-blue-500/0 transition-colors pointer-events-none" />
                </div>
                
                <div className="grid grid-cols-3 gap-4">
                  <div className="bg-white/5 p-4 rounded-2xl">
                    <span className="text-[10px] text-slate-500 uppercase tracking-widest font-bold">Severity</span>
                    <p className={`text-xl font-black mt-2 ${
                      selectedImage.label === 'FAULT' ? 'text-red-400' : 'text-green-400'
                    }`}>{selectedImage.label}</p>
                  </div>
                  <div className="bg-white/5 p-4 rounded-2xl">
                    <span className="text-[10px] text-slate-500 uppercase tracking-widest font-bold">Certainty</span>
                    <p className="text-xl font-black mt-2 text-white">{selectedImage.confidence}%</p>
                  </div>
                  <div className="bg-white/5 p-4 rounded-2xl">
                    <span className="text-[10px] text-slate-500 uppercase tracking-widest font-bold">Risk Level</span>
                    <p className="text-xl font-black mt-2 text-slate-300">MEDIUM</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        <ImageGalleryModal
          isOpen={galleryOpen}
          onClose={() => setGalleryOpen(false)}
          records={records}
        />

        <footer className="mt-20 mb-10 text-center border-t border-white/5 pt-10">
          <div className="flex flex-col items-center gap-4">
            <div className="flex gap-8 text-[10px] font-black tracking-widest text-slate-600 uppercase">
               <span>Compliance: IEC 60502</span>
               <span>Inference: MobileNetV2 Fusion</span>
               <span>Node: CLOUD-EDGE-01</span>
            </div>
            <p className="text-slate-700 text-[10px]">
              &copy; 2026 AI INFRASTRUCTURE SYSTEMS. ALL RIGHTS RESERVED.
            </p>
          </div>
        </footer>
      </div>
    </div>
  );
}

export default DashboardProfessional;
