import React from 'react';

/**
 * A rounded box that is never lit, except for a thin white rim light
 * travelling around its edge. Used in shot 1 and again at the end of shot 10.
 */
export const RimBox: React.FC<{
  cx: number;
  cy: number;
  size: number;
  angle: number; // degrees, where the light sits on the rim
  opacity?: number;
}> = ({cx, cy, size, angle, opacity = 1}) => {
  const radius = size * 0.26;
  const ring = (width: number): React.CSSProperties => ({
    position: 'absolute',
    inset: 0,
    borderRadius: radius,
    padding: width,
    background: `conic-gradient(from ${angle}deg,
      rgba(255,255,255,0) 0deg,
      rgba(255,255,255,0) 255deg,
      rgba(255,255,255,0.3) 305deg,
      rgba(255,255,255,1) 340deg,
      rgba(255,255,255,0.0) 360deg)`,
    WebkitMask:
      'linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0)',
    WebkitMaskComposite: 'xor',
    maskComposite: 'exclude',
  });

  return (
    <div
      style={{
        position: 'absolute',
        left: cx - size / 2,
        top: cy - size / 2,
        width: size,
        height: size,
        opacity,
      }}
    >
      {/* wide bloom */}
      <div style={{...ring(10), filter: 'blur(26px)', opacity: 0.45}} />
      {/* near glow */}
      <div style={{...ring(4), filter: 'blur(6px)', opacity: 0.7}} />
      {/* the rim itself */}
      <div style={ring(2)} />
    </div>
  );
};

export const RIM = {cx: 540, cy: 780, size: 540, startAngle: 200, degPerFrame: 1.6};
