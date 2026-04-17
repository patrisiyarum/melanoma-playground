import { useState, useMemo } from 'react';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts';
import { DrugLandscapePoint, DrugCluster, cellLines } from '../data/mockData';

interface DrugLandscapeTabProps {
  landscapeData: DrugLandscapePoint[];
  clusters: DrugCluster[];
  selectedDrugA: string | null;
  selectedDrugB: string | null;
  currentCellLine: string;
  onDrugSelect: (drugId: string, isShiftKey: boolean) => void;
}

const MECHANISM_COLORS = {
  'kinase-inhibitor': '#8b5cf6',
  'chemotherapy': '#f59e0b',
  'epigenetic': '#10b981',
  'hormone': '#ec4899',
  'unknown': '#9ca3af'
};

const MECHANISM_LABELS = {
  'kinase-inhibitor': 'Kinase inhibitors',
  'chemotherapy': 'Chemotherapy',
  'epigenetic': 'Epigenetic drugs',
  'hormone': 'Hormone therapies',
  'unknown': 'Unknown mechanism'
};

export function DrugLandscapeTab({
  landscapeData,
  clusters,
  selectedDrugA,
  selectedDrugB,
  currentCellLine,
  onDrugSelect
}: DrugLandscapeTabProps) {
  const [selectedCluster, setSelectedCluster] = useState<string | null>(null);

  // Get cell line name
  const cellLineName = cellLines.find(cl => cl.id === currentCellLine)?.name || 'MCF7';

  // Find selected drug positions
  const drugA = landscapeData.find(d => d.id === selectedDrugA);
  const drugB = landscapeData.find(d => d.id === selectedDrugB);

  // Separate data by mechanism for different scatter series
  const dataByMechanism = useMemo(() => {
    const grouped: Record<string, DrugLandscapePoint[]> = {
      'kinase-inhibitor': [],
      'chemotherapy': [],
      'epigenetic': [],
      'hormone': [],
      'unknown': []
    };

    landscapeData.forEach(drug => {
      grouped[drug.mechanism].push(drug);
    });

    return grouped;
  }, [landscapeData]);

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-white border border-gray-200 rounded-lg shadow-lg p-3 text-sm">
          <div className="font-semibold">{data.name}</div>
          <div className="text-gray-600 mt-1">
            Mechanism: {MECHANISM_LABELS[data.mechanism as keyof typeof MECHANISM_LABELS]}
          </div>
          <div className="text-gray-600">
            {data.dose}, {data.time}
          </div>
        </div>
      );
    }
    return null;
  };

  const handleDotClick = (data: any, event: any) => {
    const isShiftKey = event?.shiftKey || false;
    onDrugSelect(data.id, isShiftKey);
  };

  return (
    <div className="flex gap-6 h-full">
      {/* Cluster sidebar */}
      <div className="w-64 flex-shrink-0 space-y-4">
        <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
          <h3 className="text-sm font-medium mb-3">Clusters identified</h3>
          <div className="space-y-2">
            {clusters.map(cluster => (
              <button
                key={cluster.id}
                onClick={() => setSelectedCluster(cluster.id === selectedCluster ? null : cluster.id)}
                className={`w-full text-left px-3 py-2 rounded-md text-sm transition-colors ${
                  selectedCluster === cluster.id
                    ? 'bg-blue-100 text-blue-900 border border-blue-300'
                    : 'hover:bg-gray-100 border border-transparent'
                }`}
              >
                <div className="font-medium">{cluster.name}</div>
                <div className="text-xs text-gray-600 mt-0.5">{cluster.description}</div>
              </button>
            ))}
          </div>
        </div>

        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
          <div className="text-xs text-blue-900">
            <strong>Tip:</strong> Click any drug to load it into Perturbation A. 
            Hold Shift + Click to load into Perturbation B.
          </div>
        </div>
      </div>

      {/* Landscape plot */}
      <div className="flex-1 flex flex-col">
        <div className="flex-1 relative">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 20, right: 20, bottom: 60, left: 60 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                type="number"
                dataKey="x"
                domain={[-6, 6]}
                stroke="#6b7280"
                label={{ value: 'UMAP 1', position: 'bottom', offset: 40, style: { fill: '#1f2937', fontSize: 14 } }}
              />
              <YAxis
                type="number"
                dataKey="y"
                domain={[-6, 6]}
                stroke="#6b7280"
                label={{ value: 'UMAP 2', angle: -90, position: 'left', offset: 40, style: { fill: '#1f2937', fontSize: 14 } }}
              />
              <Tooltip content={<CustomTooltip />} />

              {/* Highlight selected cluster */}
              {selectedCluster && clusters.find(c => c.id === selectedCluster) && (() => {
                const cluster = clusters.find(c => c.id === selectedCluster)!;
                return (
                  <>
                    <circle
                      cx={((cluster.centerX + 6) / 12) * 100 + '%'}
                      cy={(100 - ((cluster.centerY + 6) / 12) * 100) + '%'}
                      r="60"
                      fill="rgba(59, 130, 246, 0.1)"
                      stroke="rgba(59, 130, 246, 0.3)"
                      strokeWidth="2"
                      strokeDasharray="5 5"
                    />
                  </>
                );
              })()}

              {/* Plot points by mechanism */}
              {Object.entries(dataByMechanism).map(([mechanism, data]) => (
                <Scatter
                  key={mechanism}
                  name={MECHANISM_LABELS[mechanism as keyof typeof MECHANISM_LABELS]}
                  data={data}
                  fill={MECHANISM_COLORS[mechanism as keyof typeof MECHANISM_COLORS]}
                  opacity={0.6}
                  shape="circle"
                  onClick={handleDotClick}
                  style={{ cursor: 'pointer' }}
                />
              ))}
            </ScatterChart>
          </ResponsiveContainer>

          {/* Highlighted drugs overlay */}
          {drugA && (
            <div
              className="absolute pointer-events-none"
              style={{
                left: `${((drugA.x + 6) / 12) * 100}%`,
                top: `${100 - ((drugA.y + 6) / 12) * 100}%`,
                transform: 'translate(-50%, -50%)',
              }}
            >
              <div className="relative">
                <div className="w-10 h-10 rounded-full border-4 border-blue-600 bg-transparent" />
                <div className="absolute -top-6 left-1/2 transform -translate-x-1/2 bg-blue-600 text-white px-2 py-1 rounded text-xs font-medium whitespace-nowrap">
                  {drugA.name}
                </div>
              </div>
            </div>
          )}

          {drugB && (
            <div
              className="absolute pointer-events-none"
              style={{
                left: `${((drugB.x + 6) / 12) * 100}%`,
                top: `${100 - ((drugB.y + 6) / 12) * 100}%`,
                transform: 'translate(-50%, -50%)',
              }}
            >
              <div className="relative">
                <div className="w-10 h-10 rounded-full border-4 border-purple-600 bg-transparent" />
                <div className="absolute -top-6 left-1/2 transform -translate-x-1/2 bg-purple-600 text-white px-2 py-1 rounded text-xs font-medium whitespace-nowrap">
                  {drugB.name}
                </div>
              </div>
            </div>
          )}

          {/* Connection line between A and B */}
          {drugA && drugB && (
            <svg
              className="absolute inset-0 pointer-events-none"
              style={{ width: '100%', height: '100%' }}
            >
              <line
                x1={`${((drugA.x + 6) / 12) * 100}%`}
                y1={`${100 - ((drugA.y + 6) / 12) * 100}%`}
                x2={`${((drugB.x + 6) / 12) * 100}%`}
                y2={`${100 - ((drugB.y + 6) / 12) * 100}%`}
                stroke="#9ca3af"
                strokeWidth="2"
                strokeDasharray="5 5"
                opacity="0.5"
              />
            </svg>
          )}
        </div>

        {/* Legend and caption */}
        <div className="pt-4 border-t border-gray-200 mt-4 space-y-3">
          <div className="flex items-center gap-6 text-sm flex-wrap">
            {Object.entries(MECHANISM_LABELS).map(([key, label]) => (
              <div key={key} className="flex items-center gap-2">
                <div
                  className="w-3 h-3 rounded-full"
                  style={{ backgroundColor: MECHANISM_COLORS[key as keyof typeof MECHANISM_COLORS] }}
                />
                <span className="text-gray-600">{label}</span>
              </div>
            ))}
          </div>

          <div className="text-sm text-gray-500 italic">
            Drugs near each other on this map produce similar gene expression responses in {cellLineName}.
            Total drugs shown: {landscapeData.length.toLocaleString()}
          </div>
        </div>
      </div>
    </div>
  );
}
