import Card from './Card';
import { Thermometer, Droplets, Zap, Activity, Gauge } from 'lucide-react';

function SensorDataPanel({ sensorData = {} }) {
  const {
    temperature = '--',
    humidity = '--',
    vibration = '--',
    current = '--',
    voltage = '--',
  } = sensorData;

  const sensors = [
    { label: 'Temp', value: temperature, unit: '°C', icon: <Thermometer className="w-5 h-5 text-blue-400" /> },
    { label: 'Humid', value: humidity, unit: '%', icon: <Droplets className="w-5 h-5 text-cyan-400" /> },
    { label: 'Vib', value: vibration, unit: 'g', icon: <Activity className="w-5 h-5 text-amber-400" /> },
    { label: 'Current', value: current, unit: 'A', icon: <Zap className="w-5 h-5 text-purple-400" /> },
    { label: 'Voltage', value: voltage, unit: 'V', icon: <Gauge className="w-5 h-5 text-emerald-400" /> },
  ];

  return (
    <div className="glass-panel rounded-2xl p-6 h-full flex flex-col">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h2 className="text-xl font-bold text-white">Sensor Metrics</h2>
          <p className="text-xs text-slate-500 mt-1 uppercase tracking-widest font-bold">IoT Integrated Telemetry</p>
        </div>
        <div className="p-2 bg-blue-500/10 rounded-lg">
          <Activity className="w-5 h-5 text-blue-500" />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 flex-grow">
        {sensors.map((sensor) => (
          <div
            key={sensor.label}
            className="glass-card rounded-xl p-4 flex items-center justify-between"
          >
            <div className="flex items-center gap-3">
               <div className="p-2 bg-black/40 rounded-lg">
                 {sensor.icon}
               </div>
               <span className="text-xs font-bold text-slate-400 uppercase tracking-tighter">{sensor.label}</span>
            </div>
            <div className="text-right">
              <span className="text-xl font-black text-white">{sensor.value}</span>
              <span className="text-[10px] font-bold text-slate-500 ml-1">{sensor.unit}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-8 p-3 bg-blue-500/5 border border-blue-500/10 rounded-xl text-center">
        <p className="text-[10px] text-blue-400 font-bold uppercase tracking-[0.2em]">
          Data Source: Industrial Edge Gateway
        </p>
      </div>
    </div>
  );
}

export default SensorDataPanel;
