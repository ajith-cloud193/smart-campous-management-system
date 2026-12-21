import React, { useRef, useState } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { ContactShadows, Float, Html, OrbitControls, Sparkles } from '@react-three/drei';
import * as THREE from 'three';
import { Building2, Cpu, Sparkles as SparklesIcon, Users } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { ThreeErrorBoundary } from './ThreeErrorBoundary';

export interface CampusBuildingInfo {
  id: string;
  name: string;
  code: string;
  department: string;
  position: [number, number, number];
  size: [number, number, number];
  color: string;
  accent: string;
  capacity: string;
  energyStatus: string;
}

const BUILDINGS: CampusBuildingInfo[] = [
  {
    id: 'quantum',
    name: 'Quantum Block A',
    code: 'CSE',
    department: 'Computer Science & Engineering',
    position: [-2.7, 1.35, -0.8],
    size: [1.6, 2.7, 1.4],
    color: '#0ea5e9',
    accent: '#38bdf8',
    capacity: '1,240 Students • 18 Smart Labs',
    energyStatus: '94% Solar Grid Active',
  },
  {
    id: 'dome',
    name: 'Aetheris Innovation Dome',
    code: 'HUB',
    department: 'Central Library, AI Core & Auditorium',
    position: [0, 0.95, 0.6],
    size: [1.9, 1.9, 1.9],
    color: '#6366f1',
    accent: '#818cf8',
    capacity: '2,000 Seats • 24/7 Digital Twin',
    energyStatus: 'Net-Zero Microgrid',
  },
  {
    id: 'photonics',
    name: 'Photonics Block B',
    code: 'ECE',
    department: 'Electronics, Robotics & IoT',
    position: [2.8, 1.15, -0.6],
    size: [1.5, 2.3, 1.5],
    color: '#10b981',
    accent: '#34d399',
    capacity: '880 Students • Cleanroom & Drone Bay',
    energyStatus: '91% Smart HVAC Efficiency',
  },
  {
    id: 'horizon',
    name: 'Horizon Center C',
    code: 'MGT',
    department: 'Technology Management & FinTech',
    position: [0.1, 0.85, -2.6],
    size: [2.3, 1.7, 1.2],
    color: '#8b5cf6',
    accent: '#a78bfa',
    capacity: '620 Students • Executive Studios',
    energyStatus: '88% Renewable Powered',
  },
];

interface BuildingMeshProps {
  building: CampusBuildingInfo;
  selected: boolean;
  onSelect: (b: CampusBuildingInfo) => void;
}

const BuildingMesh: React.FC<BuildingMeshProps> = ({
  building,
  selected,
  onSelect,
}) => {
  const meshRef = useRef<THREE.Mesh>(null);
  const materialRef = useRef<THREE.MeshStandardMaterial>(null);
  const [hovered, setHovered] = useState(false);

  useFrame((_, delta) => {
    if (meshRef.current) {
      const targetScale = hovered || selected ? 1.06 : 1.0;

      const currentScale = meshRef.current.scale.x;

const nextScale = THREE.MathUtils.lerp(
  currentScale,
  targetScale,
  Math.min(delta * 6, 1)
);

meshRef.current.scale.setScalar(nextScale);

      if (materialRef.current) {
        const pulse = selected
          ? 0.48 + Math.sin(performance.now() * 0.0024) * 0.16
          : hovered
            ? 0.42
            : 0.18;

        materialRef.current.emissiveIntensity = THREE.MathUtils.lerp(
          materialRef.current.emissiveIntensity,
          pulse,
          Math.min(delta * 5, 1)
        );
      }
    }
  });

  const [w, h, d] = building.size;

  return (
    <group position={building.position}>
      <mesh
        ref={meshRef}
        castShadow
        receiveShadow
        onClick={(e) => {
          e.stopPropagation();
          onSelect(building);
        }}
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
      >
        {building.id === 'dome' ? (
          <cylinderGeometry args={[w * 0.55, w * 0.65, h, 8]} />
        ) : (
          <boxGeometry args={[w, h, d]} />
        )}

        <meshStandardMaterial
          ref={materialRef}
          color={building.color}
          metalness={0.55}
          roughness={0.22}
          emissive={building.accent}
          emissiveIntensity={selected ? 0.65 : hovered ? 0.42 : 0.18}
        />
      </mesh>
      {/* Selected Building Highlight Ring */}
      <mesh
        visible={selected}
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, -h / 2 + 0.06, 0]}
      >
        <ringGeometry args={[Math.max(w, d) * 0.55, Math.max(w, d) * 0.62, 48]} />
        <meshStandardMaterial
          color="#22d3ee"
          emissive="#22d3ee"
          emissiveIntensity={1.5}
          transparent
          opacity={0.9}
          side={THREE.DoubleSide}
        />
      </mesh>

      {/* Glowing rooftop beacon */}
      <mesh position={[0, h / 2 + 0.12, 0]}>
        <boxGeometry args={[w * 0.72, 0.08, d * 0.72]} />
        <meshStandardMaterial
          color={building.accent}
          emissive={building.accent}
          emissiveIntensity={1.1}
        />
      </mesh>

      {/* Floating holographic tag */}
      <Html position={[0, h / 2 + 0.55, 0]} center distanceFactor={9}>
        <button
          type="button"
          onClick={() => onSelect(building)}
          className={`px-2.5 py-1 rounded-full text-[11px] font-semibold whitespace-nowrap backdrop-blur-md border transition-all ${
            selected
              ? 'bg-cyan-500 text-white border-cyan-300 shadow-lg'
              : 'bg-slate-900/80 text-slate-100 border-white/20 hover:border-cyan-400'
          }`}
        >
          {building.code} • {building.name}
        </button>
      </Html>
    </group>
  );
};
function CampusLandscaping() {
  const treePositions: [number, number, number][] = [
    [-4.8, 0, 2.2],
    [4.8, 0, 2.2],
    [-4.8, 0, -2.8],
    [4.8, 0, -3.2],
    [-2.8, 0, 4.5],
    [2.8, 0, 4.5],
    [-5.1, 0, 0],
    [5.1, 0, 0],
  ];

  return (
    <group>
      {treePositions.map((position, index) => (
        <group key={index} position={position}>
          {/* Tree Trunk */}
          <mesh position={[0, 0.45, 0]} castShadow>
            <cylinderGeometry args={[0.09, 0.14, 0.9, 12]} />
            <meshStandardMaterial color="#854d0e" roughness={0.9} />
          </mesh>

          {/* Main Tree Canopy */}
          <mesh position={[0, 1.25, 0]} castShadow>
            <sphereGeometry args={[0.55, 24, 24]} />
            <meshStandardMaterial
              color={index % 2 === 0 ? "#166534" : "#15803d"}
              roughness={0.85}
            />
          </mesh>

          {/* Upper Green Canopy */}
          <mesh position={[0, 1.65, 0]} castShadow>
            <sphereGeometry args={[0.38, 20, 20]} />
            <meshStandardMaterial color="#22c55e" roughness={0.8} />
          </mesh>

          {/* Side Leaves */}
          <mesh position={[-0.32, 1.18, 0.12]} castShadow>
            <sphereGeometry args={[0.3, 16, 16]} />
            <meshStandardMaterial color="#15803d" />
          </mesh>

          <mesh position={[0.32, 1.18, -0.12]} castShadow>
            <sphereGeometry args={[0.3, 16, 16]} />
            <meshStandardMaterial color="#16a34a" />
          </mesh>

          {/* Grass Base */}
          <mesh
            rotation={[-Math.PI / 2, 0, 0]}
            position={[0, 0.015, 0]}
            receiveShadow
          >
            <circleGeometry args={[0.7, 32]} />
            <meshStandardMaterial color="#365c32" roughness={1} />
          </mesh>
        </group>
      ))}
    </group>
  );
}
function CampusGardenLighting() {
  const lampPositions: [number, number, number][] = [
    [-3.5, 0, 0],
    [3.5, 0, 0],
    [-3.5, 0, -3.5],
    [3.5, 0, -3.5],
  ];

  return (
    <group>
      {lampPositions.map((position, index) => (
        <group key={index} position={position}>
          {/* Lamp post */}
          <mesh position={[0, 0.55, 0]} castShadow>
            <cylinderGeometry args={[0.035, 0.06, 1.1, 12]} />
            <meshStandardMaterial
              color="#334155"
              metalness={0.7}
              roughness={0.3}
            />
          </mesh>

          {/* Glowing golden lamp */}
          <mesh position={[0, 1.15, 0]}>
            <sphereGeometry args={[0.13, 16, 16]} />
            <meshStandardMaterial
              color="#fbbf24"
              emissive="#f59e0b"
              emissiveIntensity={2.5}
            />
          </mesh>

          {/* Warm light */}
          <pointLight
            position={[0, 1.15, 0]}
            color="#fbbf24"
            intensity={1.2}
            distance={4}
            decay={2}
          />
        </group>
      ))}
    </group>
  );
}
function CampusWaterFountain() {
  const waterJets = useRef<THREE.Mesh[]>([]);

  useFrame(({ clock }) => {
    waterJets.current.forEach((jet, index) => {
      if (!jet) return;

      const wave = Math.sin(clock.elapsedTime * 2.5 + index * 1.8);
      const height = 0.75 + (wave + 1) * 0.2;

      jet.scale.y = height;
      jet.position.y = 0.3 + height / 2;
    });
  });

  return (
    <group position={[0, 0, 3.35]}>
      {/* Stone Fountain Basin */}
      <mesh position={[0, 0.16, 0]} receiveShadow>
        <cylinderGeometry args={[0.9, 0.82, 0.32, 48, 1, true]} />
        <meshStandardMaterial
          color="#64748b"
          metalness={0.65}
          roughness={0.3}
          side={THREE.DoubleSide}
        />
      </mesh>

      {/* Blue Water Surface */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.29, 0]}>
        <circleGeometry args={[0.76, 48]} />
        <meshStandardMaterial
          color="#0ea5e9"
          emissive="#0284c7"
          emissiveIntensity={0.8}
          metalness={0.5}
          roughness={0.18}
          transparent
          opacity={0.85}
        />
      </mesh>

      {/* Decorative Basin Border */}
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.32, 0]}>
        <torusGeometry args={[0.84, 0.055, 12, 48]} />
        <meshStandardMaterial
          color="#94a3b8"
          metalness={0.8}
          roughness={0.2}
        />
      </mesh>

      {/* Animated Water Jets */}
      {[0, 1, 2].map((index) => (
        <mesh
          key={index}
          ref={(mesh) => {
            if (mesh) waterJets.current[index] = mesh;
          }}
          position={[
            index === 0 ? 0 : index === 1 ? -0.32 : 0.32,
            0.75,
            index === 0 ? 0 : 0.15,
          ]}
        >
          <cylinderGeometry args={[0.025, 0.055, 1, 12]} />
          <meshStandardMaterial
            color="#7dd3fc"
            emissive="#38bdf8"
            emissiveIntensity={2}
            transparent
            opacity={0.8}
          />
        </mesh>
      ))}

      {/* Fountain Blue Glow */}
      <pointLight
        position={[0, 1, 0]}
        color="#38bdf8"
        intensity={1.5}
        distance={3}
      />
    </group>
  );
}
function CampusStreetLights() {
  const positions: [number, number, number][] = [
    [-4.4, 0, 1.1],
    [4.4, 0, 1.1],
    [-4.4, 0, -1.8],
    [4.4, 0, -1.8],
  ];

  return (
    <group>
      {positions.map((position, index) => (
        <group key={index} position={position}>
          {/* Tall street light pole */}
          <mesh position={[0, 1.35, 0]} castShadow>
            <cylinderGeometry args={[0.045, 0.075, 2.7, 12]} />
            <meshStandardMaterial
              color="#334155"
              metalness={0.8}
              roughness={0.25}
            />
          </mesh>

          {/* Curved-style light arm */}
          <mesh position={[0.28, 2.65, 0]} rotation={[0, 0, -0.25]}>
            <boxGeometry args={[0.65, 0.07, 0.09]} />
            <meshStandardMaterial color="#475569" metalness={0.7} />
          </mesh>

          {/* LED lamp */}
          <mesh position={[0.55, 2.72, 0]}>
            <boxGeometry args={[0.32, 0.12, 0.22]} />
            <meshStandardMaterial
              color="#fef3c7"
              emissive="#fbbf24"
              emissiveIntensity={2.5}
            />
          </mesh>

          <pointLight
            position={[0.55, 2.65, 0]}
            color="#fde68a"
            intensity={1.1}
            distance={5}
          />
        </group>
      ))}
    </group>
  );
}
function CampusBenches() {
  const benchPositions: [number, number, number][] = [
    [-1.8, 0, 3.35],
    [1.8, 0, 3.35],
  ];

  return (
    <group>
      {benchPositions.map((position, index) => (
        <group
          key={index}
          position={position}
          rotation={[0, index === 0 ? Math.PI / 2 : -Math.PI / 2, 0]}
        >
          {/* Wooden Seat */}
          <mesh position={[0, 0.55, 0]} castShadow>
            <boxGeometry args={[1.5, 0.14, 0.42]} />
            <meshStandardMaterial color="#92400e" roughness={0.65} />
          </mesh>

          {/* Backrest */}
          <mesh position={[0, 0.88, -0.18]} castShadow>
            <boxGeometry args={[1.5, 0.55, 0.1]} />
            <meshStandardMaterial color="#78350f" roughness={0.7} />
          </mesh>

          {/* Metal Legs */}
          {[-0.58, 0.58].map((x) => (
            <mesh key={x} position={[x, 0.27, 0]} castShadow>
              <boxGeometry args={[0.09, 0.54, 0.32]} />
              <meshStandardMaterial
                color="#475569"
                metalness={0.75}
                roughness={0.3}
              />
            </mesh>
          ))}
        </group>
      ))}
    </group>
  );
}
function CampusGridAndRings() {
  const ringRef = useRef<THREE.Mesh>(null);

  useFrame((_, delta) => {
    if (ringRef.current) {
      ringRef.current.rotation.z += delta * 0.12;
    }
  });

  return (
    <group>
      <mesh
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, -0.02, 0]}
        receiveShadow
      >
        <circleGeometry args={[6.2, 64]} />
        <meshStandardMaterial
          color="#0f172a"
          metalness={0.4}
          roughness={0.7}
        />
      </mesh>

      <gridHelper
        args={[12, 24, '#06b6d4', '#1e293b']}
        position={[0, 0.01, 0]}
      />

      <mesh
        ref={ringRef}
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, 0.03, 0]}
      >
        <ringGeometry args={[4.4, 4.52, 64]} />
        <meshStandardMaterial
          color="#22d3ee"
          emissive="#22d3ee"
          emissiveIntensity={0.8}
          side={THREE.DoubleSide}
        />
      </mesh>

      <Float speed={1.5} floatIntensity={0.4}>
        <mesh position={[0, 3.6, 0]}>
          <octahedronGeometry args={[0.32, 0]} />
          <meshStandardMaterial
            color="#38bdf8"
            emissive="#38bdf8"
            emissiveIntensity={1.2}
            wireframe
          />
        </mesh>
      </Float>
    </group>
  );
}

export const CampusScene3D: React.FC<{ heightClass?: string }> = ({
  heightClass = 'h-[360px]',
}) => {
  const { enable3D, theme, toggle3D, webGLSupported } = useTheme();
  const [selected, setSelected] = useState<CampusBuildingInfo>(BUILDINGS[0]);

  const fallbackView = (
    <div
      className={`relative ${heightClass} rounded-2xl glass-panel p-6 flex flex-col justify-between overflow-hidden`}
    >
      <div className="flex items-center justify-between">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
            Smart Campus Blueprint
          </span>
          <h3 className="text-lg font-bold mt-1">
            Interactive Campus Directory
          </h3>
        </div>

        {webGLSupported && (
          <button
            type="button"
            onClick={toggle3D}
            className="btn-secondary text-xs py-1.5 px-3"
          >
            Enable 3D Twin
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 my-4">
        {BUILDINGS.map((b) => (
          <button
            key={b.id}
            type="button"
            onClick={() => setSelected(b)}
            className={`text-left p-3.5 rounded-xl border transition-all ${
              selected.id === b.id
                ? 'border-cyan-400 bg-cyan-500/10'
                : 'border-slate-200/60 dark:border-white/10 hover:border-cyan-400/50'
            }`}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-cyan-400">
                {b.code}
              </span>
              <Building2 className="w-4 h-4 text-slate-400" />
            </div>

            <p className="font-semibold text-sm mt-1">{b.name}</p>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {b.department}
            </p>
          </button>
        ))}
      </div>

      <div className="text-xs text-slate-500 dark:text-slate-400 flex flex-wrap gap-4">
        <span className="inline-flex items-center gap-1">
          <Users className="w-3.5 h-3.5 text-cyan-400" />
          {selected.capacity}
        </span>

        <span className="inline-flex items-center gap-1">
          <Cpu className="w-3.5 h-3.5 text-emerald-400" />
          {selected.energyStatus}
        </span>
      </div>
    </div>
  );

  if (!enable3D) return fallbackView;

  return (
    <ThreeErrorBoundary fallback={fallbackView}>
      <div
        className={`relative ${heightClass} rounded-2xl overflow-hidden glass-panel`}
      >
        <Canvas
          shadows
          dpr={[1, 1.5]}
          camera={{ position: [6.5, 5.2, 7.2], fov: 44 }}
          gl={{ antialias: true, powerPreference: 'high-performance' }}
        >
          <color
            attach="background"
            args={[theme === 'dark' ? '#060b18' : '#e2e8f0']}
          />

          <fog
            attach="fog"
            args={[theme === 'dark' ? '#060b18' : '#e2e8f0', 12, 24]}
          />

          <ambientLight intensity={theme === 'dark' ? 0.55 : 0.9} />
          <hemisphereLight
             args={['#c4b5fd', '#0f172a', 0.45]}
          />
          <directionalLight
            position={[8, 12, 6]}
            intensity={1.6}
            castShadow
          />
          <pointLight
            position={[-4, 4, 4]}
            intensity={1.1}
            color="#22d3ee"
          />
          <pointLight
            position={[4, 5, -4]}
            intensity={0.8}
            color="#a78bfa"
          />
          {/* Main Campus Road */}
<mesh
  rotation={[-Math.PI / 2, 0, 0]}
  position={[0, 0.025, 0]}
>
  <planeGeometry args={[7.5, 0.48]} />
  <meshStandardMaterial
    color="#334155"
    roughness={0.9}
  />
</mesh>

{/* Connecting Walkway */}
<mesh
  rotation={[-Math.PI / 2, 0, 0]}
  position={[0, 0.03, -1.2]}
>
  <planeGeometry args={[0.42, 5.5]} />
  <meshStandardMaterial
    color="#475569"
    roughness={0.85}
  />
</mesh>
          <CampusGridAndRings />
          <CampusLandscaping />
          <CampusGardenLighting />
          <CampusStreetLights />
          <CampusWaterFountain />
          <CampusBenches />

          {BUILDINGS.map((b) => (
            <BuildingMesh
              key={b.id}
              building={b}
              selected={selected.id === b.id}
              onSelect={setSelected}
            />
          ))}

          <ContactShadows
            position={[0, 0, 0]}
            opacity={0.45}
            scale={12}
            blur={2}
            far={4}
          />

          <Sparkles
            count={45}
            scale={9}
            size={2}
            speed={0.25}
            color="#38bdf8"
          />

          <OrbitControls
            enablePan={false}
            minDistance={5}
            maxDistance={13}
            maxPolarAngle={Math.PI / 2.2}
            autoRotate
            autoRotateSpeed={0.55}
          />
        </Canvas>

        {/* HUD Overlay */}
        <div className="absolute top-3 left-3 right-3 flex items-start justify-between pointer-events-none">
          <div className="glass-panel rounded-xl px-4 py-3 pointer-events-auto max-w-xs shadow-lg border border-cyan-400/20 backdrop-blur-xl">
            <div className="flex items-center gap-2">
              <SparklesIcon className="w-4 h-4 text-cyan-400" />
              <span className="text-xs font-bold uppercase tracking-wider text-cyan-400">
                3D Campus Digital Twin
              </span>
            </div>

            <p className="text-sm font-bold mt-1">{selected.name}</p>
            <span className="inline-flex mt-1 px-2 py-0.5 rounded-md bg-cyan-500/15 text-cyan-400 text-[10px] font-bold tracking-wider border border-cyan-400/20">
                  BUILDING CODE: {selected.code}
            </span>
            <p className="text-xs text-slate-500 dark:text-slate-300">
              {selected.department}
            </p>
            <p className="text-[11px] text-emerald-500 dark:text-emerald-400 mt-1">
              {selected.capacity}
            </p>
            <p className="text-[11px] text-cyan-400 mt-1">
               Energy Status: {selected.energyStatus}
            </p>
          </div>
          
          <button
            type="button"
            onClick={toggle3D}
            className="pointer-events-auto text-xs px-3 py-1.5 rounded-lg bg-slate-900/75 text-slate-200 border border-white/15 hover:border-cyan-400"
          >
            2D Mode
          </button>
        </div>

        <div className="absolute bottom-3 left-3 text-[11px] px-2.5 py-1 rounded-full bg-slate-900/65 text-slate-300 backdrop-blur-md">
          Drag to orbit • Scroll to zoom • Click any building to inspect
        </div>
      </div>
    </ThreeErrorBoundary>
  );
};