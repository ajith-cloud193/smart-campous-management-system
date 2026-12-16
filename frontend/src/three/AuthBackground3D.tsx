import React, { useMemo, useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Float, Sparkles } from '@react-three/drei';
import * as THREE from 'three';
import { useTheme } from '../context/ThemeContext';
import { ThreeErrorBoundary } from './ThreeErrorBoundary';

function CampusCoreGeometry() {
  const groupRef = useRef<THREE.Group>(null);
  const ringRef = useRef<THREE.Mesh>(null);
  const ring2Ref = useRef<THREE.Mesh>(null);

  useFrame((state, delta) => {
    if (groupRef.current) {
      groupRef.current.rotation.y += delta * 0.18;
      // Mouse-responsive parallax
      groupRef.current.position.x = THREE.MathUtils.lerp(groupRef.current.position.x, state.pointer.x * 0.65, 0.05);
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, state.pointer.y * 0.45, 0.05);
    }
    if (ringRef.current) {
      ringRef.current.rotation.z += delta * 0.25;
    }
    if (ring2Ref.current) {
      ring2Ref.current.rotation.x -= delta * 0.2;
    }
  });

  const nodes = useMemo(
    () => [
      [-2.2, 1.1, -1.2],
      [2.4, -0.9, -1.0],
      [-1.8, -1.4, 0.6],
      [1.9, 1.5, 0.4],
    ],
    [],
  );

  return (
    <group ref={groupRef}>
      <Float speed={1.8} rotationIntensity={0.35} floatIntensity={0.6}>
        <mesh>
          <icosahedronGeometry args={[1.35, 1]} />
          <meshStandardMaterial color="#06b6d4" wireframe emissive="#22d3ee" emissiveIntensity={0.85} />
        </mesh>
        <mesh scale={0.72}>
          <octahedronGeometry args={[1.1, 0]} />
          <meshStandardMaterial color="#6366f1" metalness={0.75} roughness={0.2} emissive="#4f46e5" emissiveIntensity={0.4} />
        </mesh>
      </Float>

      <mesh ref={ringRef} rotation={[Math.PI / 3, 0.2, 0]}>
        <torusGeometry args={[2.3, 0.03, 16, 80]} />
        <meshStandardMaterial color="#38bdf8" emissive="#38bdf8" emissiveIntensity={0.7} />
      </mesh>

      <mesh ref={ring2Ref} rotation={[-Math.PI / 4, 0.5, 0]}>
        <torusGeometry args={[2.85, 0.025, 16, 80]} />
        <meshStandardMaterial color="#a855f7" emissive="#a855f7" emissiveIntensity={0.6} />
      </mesh>

      {nodes.map((pos, idx) => (
        <Float key={idx} speed={2 + idx * 0.3} floatIntensity={0.5}>
          <mesh position={pos as [number, number, number]}>
            <boxGeometry args={[0.26, 0.26, 0.26]} />
            <meshStandardMaterial color="#10b981" emissive="#10b981" emissiveIntensity={0.55} />
          </mesh>
        </Float>
      ))}
    </group>
  );
}

const StaticGradientFallback: React.FC = () => (
  <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-cyan-500/20 via-indigo-950/60 to-slate-950 pointer-events-none" />
);

export const AuthBackground3D: React.FC = () => {
  const { enable3D, theme } = useTheme();

  if (!enable3D) {
    return <StaticGradientFallback />;
  }

  return (
    <ThreeErrorBoundary fallback={<StaticGradientFallback />}>
      <div className="absolute inset-0 pointer-events-none">
        <Canvas
          dpr={[1, 1.5]}
          camera={{ position: [0, 0, 6.2], fov: 48 }}
          gl={{ antialias: true, powerPreference: 'high-performance', alpha: true }}
        >
          <ambientLight intensity={theme === 'dark' ? 0.55 : 0.85} />
          <pointLight position={[5, 5, 5]} intensity={1.6} color="#22d3ee" />
          <pointLight position={[-5, -4, 3]} intensity={1.2} color="#8b5cf6" />
          <CampusCoreGeometry />
          <Sparkles count={70} scale={10} size={2.2} speed={0.35} color="#38bdf8" />
        </Canvas>
      </div>
    </ThreeErrorBoundary>
  );
};
