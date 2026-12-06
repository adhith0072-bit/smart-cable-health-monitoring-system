import { useState, useRef } from 'react';
import { Upload, Thermometer, Droplets, Zap, Activity, ShieldCheck, AlertTriangle } from 'lucide-react';
import { predictWithImage } from '../api/api';
import toast from 'react-hot-toast';

function ManualAnalysis({ liveSensorData }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const fileInputRef = useRef(null);

  const [manualSensors, setManualSensors] = useState({
    temperature: liveSensorData?.temperature || 25,
    humidity: liveSensorData?.humidity || 60,
    current: liveSensorData?.current || 5,
    vibration: liveSensorData?.vibration || false,
  });

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setResult(null);
    }
  };

  const handleManualInference = async () => {
    if (!selectedFile) {
      toast.error('Please select a thermal image');
      return;
    }

    setIsAnalyzing(true);
    setResult(null);
    try {
      const data = await predictWithImage(selectedFile, manualSensors);
      setResult(data);
      if (data.label === 'FAULT') {
        toast.error('High risk fault detected in uploaded image!');
      } else {
        toast.success('Analysis complete: Cable status normal');
      }
    } catch (error) {
      toast.error('Analysis failed: ' + error.message);
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="glass-panel rounded-2xl p-6 h-full flex flex-col">
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-blue-500/20 rounded-lg">
          <Activity className="text-blue-400 w-5 h-5" />
        </div>
        <h2 className="text-xl font-bold text-gradient">AI Analysis Lab</h2>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 flex-grow">
        {/* Left: Upload Section */}
        <div className="space-y-4">
          <div 
            onClick={() => fileInputRef.current?.click()}
            className={`
              relative aspect-video rounded-xl border-2 border-dashed transition-all cursor-pointer overflow-hidden
              flex flex-col items-center justify-center gap-3
              ${previewUrl ? 'border-blue-500/50 bg-blue-500/5' : 'border-gray-700 hover:border-blue-500/40 bg-gray-800/30'}
            `}
          >
            {previewUrl ? (
              <>
                <img src={previewUrl} alt="Thermal preview" className="w-full h-full object-cover" />
                <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 hover:opacity-100 transition-opacity">
                  <p className="text-white text-sm font-medium">Click to Change</p>
                </div>
                {isAnalyzing && <div className="scanner-overlay" />}
              </>
            ) : (
              <>
                <div className="p-3 bg-gray-700/50 rounded-full">
                  <Upload className="text-gray-400 w-6 h-6" />
                </div>
                <div className="text-center">
                  <p className="text-sm font-medium text-gray-300">Drop thermal image or click</p>
                  <p className="text-xs text-gray-500 mt-1">Supports FLIR, JPG, PNG</p>
                </div>
              </>
            )}
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              onChange={handleFileChange}
              accept="image/*"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-2">
              <label className="text-xs text-gray-400 flex items-center gap-1">
                <Thermometer className="w-3 h-3" /> Temp (°C)
              </label>
              <input 
                type="number" 
                value={manualSensors.temperature}
                onChange={(e) => setManualSensors({...manualSensors, temperature: parseFloat(e.target.value)})}
                className="w-full bg-gray-800/50 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:border-blue-500 outline-none transition-all"
              />
            </div>
            <div className="space-y-2">
              <label className="text-xs text-gray-400 flex items-center gap-1">
                <Droplets className="w-3 h-3" /> Humidity (%)
              </label>
              <input 
                type="number" 
                value={manualSensors.humidity}
                onChange={(e) => setManualSensors({...manualSensors, humidity: parseFloat(e.target.value)})}
                className="w-full bg-gray-800/50 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:border-blue-500 outline-none transition-all"
              />
            </div>
            <div className="space-y-2">
              <label className="text-xs text-gray-400 flex items-center gap-1">
                <Zap className="w-3 h-3" /> Current (A)
              </label>
              <input 
                type="number" 
                value={manualSensors.current}
                onChange={(e) => setManualSensors({...manualSensors, current: parseFloat(e.target.value)})}
                className="w-full bg-gray-800/50 border border-gray-700 rounded-lg px-3 py-2 text-sm focus:border-blue-500 outline-none transition-all"
              />
            </div>
            <div className="space-y-2">
              <label className="text-xs text-gray-400 flex items-center gap-1">
                <Activity className="w-3 h-3" /> Vibration
              </label>
              <div className="flex mt-1">
                <button 
                  onClick={() => setManualSensors({...manualSensors, vibration: !manualSensors.vibration})}
                  className={`w-full py-1.5 rounded-lg text-xs font-medium border transition-all ${
                    manualSensors.vibration 
                    ? 'bg-amber-500/20 border-amber-500/50 text-amber-400' 
                    : 'bg-gray-800 border-gray-700 text-gray-500'
                  }`}
                >
                  {manualSensors.vibration ? 'Detected' : 'Silent'}
                </button>
              </div>
            </div>
          </div>

          <button
            onClick={handleManualInference}
            disabled={!selectedFile || isAnalyzing}
            className={`
              w-full py-3 rounded-xl font-bold flex items-center justify-center gap-2 transition-all
              ${!selectedFile || isAnalyzing 
                ? 'bg-gray-800 text-gray-600 grayscale cursor-not-allowed' 
                : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:shadow-lg hover:shadow-blue-500/20 text-white'}
            `}
          >
            {isAnalyzing ? (
              <span className="flex items-center gap-2">
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Processing Fusion...
              </span>
            ) : (
              'Run AI Diagnostics'
            )}
          </button>
        </div>

        {/* Right: Results Section */}
        <div className="flex flex-col">
          {result ? (
            <div className={`flex-grow rounded-xl p-5 border animate-in fade-in slide-in-from-bottom-4 duration-500 ${
              result.label === 'FAULT' ? 'bg-red-500/10 border-red-500/30' : 'bg-green-500/10 border-green-500/30'
            }`}>
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-bold text-gray-200">Analysis Result</h3>
                <div className={`px-3 py-1 rounded-full text-[10px] font-black tracking-widest uppercase ${
                  result.label === 'FAULT' ? 'bg-red-500 text-white' : 'bg-green-500 text-white'
                }`}>
                  {result.label}
                </div>
              </div>

              <div className="space-y-4">
                <div className="text-center py-4">
                  <div className={`text-5xl font-black mb-1 ${
                    result.label === 'FAULT' ? 'text-red-400' : 'text-green-400'
                  }`}>
                    {result.confidence.toFixed(1)}%
                  </div>
                  <div className="text-xs text-gray-400 uppercase tracking-tighter">Confidence Score</div>
                </div>

                <div className="grid grid-cols-2 gap-2">
                   <div className="bg-gray-900/40 rounded-lg p-3">
                      <p className="text-[10px] text-gray-500 uppercase mb-1">Image Prob</p>
                      <p className="text-sm font-bold text-blue-300">{(result.image_probability * 100).toFixed(1)}%</p>
                   </div>
                   <div className="bg-gray-900/40 rounded-lg p-3">
                      <p className="text-[10px] text-gray-500 uppercase mb-1">Sensor Prob</p>
                      <p className="text-sm font-bold text-purple-300">{(result.sensor_probability * 100).toFixed(1)}%</p>
                   </div>
                </div>

                <div className="mt-4 p-3 bg-gray-900/40 rounded-lg">
                  <div className="flex items-center gap-2 mb-2">
                    <ShieldCheck className="w-4 h-4 text-emerald-400" />
                    <span className="text-xs font-bold text-gray-300">System Risk Assessment</span>
                  </div>
                  <p className="text-xs text-gray-400 leading-relaxed italic">
                    "{result.label === 'FAULT' 
                      ? 'Critical thermal signature detected. Internal insulation failure highly probable.' 
                      : 'Thermal profile within safety margins. Mechanical stress is minimal.'}"
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex-grow flex flex-col items-center justify-center text-center p-8 border border-gray-800 rounded-xl bg-gray-900/20 border-dashed">
              <AlertTriangle className="text-gray-700 w-12 h-12 mb-3" />
              <p className="text-gray-500 text-sm">Waiting for data payload...<br/>Upload an image to begin.</p>
            </div>
          )}
          
          <div className="mt-4 text-[10px] text-gray-600 text-center uppercase tracking-widest">
            Experimental Fusion Inference Model v1.2
          </div>
        </div>
      </div>
    </div>
  );
}

export default ManualAnalysis;
