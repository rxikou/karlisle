'use client';

import { useEffect, useRef } from 'react';
import { startWaves } from '@/lib/waves';

export function Waves() {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => startWaves(canvas.current!), []);
  return <canvas id="waves" ref={canvas} aria-hidden="true" />;
}
