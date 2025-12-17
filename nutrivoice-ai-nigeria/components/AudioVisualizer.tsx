import React from 'react';

interface AudioVisualizerProps {
  isActive: boolean;
  volume: number; // 0 to 1
}

const AudioVisualizer: React.FC<AudioVisualizerProps> = ({ isActive, volume }) => {
  const bars = 5;
  
  return (
    <div className="flex items-center justify-center gap-1.5 h-16">
      {Array.from({ length: bars }).map((_, i) => {
        // Calculate dynamic height based on volume and index to create a wave effect
        let height = 4; // minimum height
        if (isActive) {
            // Create a symmetric wave pattern that scales with volume
            const waveFactor = 1 - Math.abs(i - (bars - 1) / 2) / ((bars - 1) / 2);
            height = 10 + (volume * 100 * waveFactor) + (Math.random() * 10);
            height = Math.min(height, 64); // Cap max height
        }

        return (
          <div
            key={i}
            className={`w-2 rounded-full visualizer-bar ${isActive ? 'bg-emerald-500' : 'bg-slate-300'}`}
            style={{
              height: `${height}px`,
            }}
          />
        );
      })}
    </div>
  );
};

export default AudioVisualizer;