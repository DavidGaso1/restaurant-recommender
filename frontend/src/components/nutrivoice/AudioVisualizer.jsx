
import React, { useEffect, useRef } from 'react';

const AudioVisualizer = ({ isActive, volume }) => {
  const canvasRef = useRef(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    // Set canvas dimensions
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    ctx.scale(dpr, dpr);
    
    let animationId;
    let offset = 0;
    
    const render = () => {
      // Clear canvas
      ctx.clearRect(0, 0, rect.width, rect.height);
      
      const centerY = rect.height / 2;
      const numberOfBars = 30;
      const barWidth = 4;
      const gap = 6;
      const totalWidth = numberOfBars * (barWidth + gap);
      const startX = (rect.width - totalWidth) / 2;
      
      // Draw Bars
      for (let i = 0; i < numberOfBars; i++) {
        // Calculate dynamic height based on volume and sine wave for idle state
        let barHeight;
        
        if (isActive) {
          // Active state: Randomize around volume
          const noise = Math.random() * 0.5 + 0.5; 
          barHeight = Math.max(4, volume * 100 * noise * (Math.sin(i * 0.5 + offset) * 0.5 + 1));
        } else {
          // Idle state: Gentle wave
          barHeight = Math.max(4, 10 * Math.sin(i * 0.3 + offset * 0.5) + 5);
        }
        
        const x = startX + i * (barWidth + gap);
        
        ctx.fillStyle = isActive ? '#10B981' : '#CBD5E1'; // Emerald-500 or Slate-300
        
        // Rounded caps
        ctx.beginPath();
        ctx.roundRect(x, centerY - barHeight / 2, barWidth, barHeight, 20);
        ctx.fill();
      }
      
      offset += 0.1;
      animationId = requestAnimationFrame(render);
    };
    
    render();
    
    return () => cancelAnimationFrame(animationId);
  }, [isActive, volume]);

  return (
    <canvas 
      ref={canvasRef} 
      className="w-full h-full"
    />
  );
};

export default AudioVisualizer;
