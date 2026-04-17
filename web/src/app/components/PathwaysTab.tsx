import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { PathwayData } from '../data/mockData';

interface PathwaysTabProps {
  pathways: PathwayData[];
}

export function PathwaysTab({ pathways }: PathwaysTabProps) {
  // Sort by p-value (most significant first)
  const sortedPathways = [...pathways].sort((a, b) => a.pValue - b.pValue);

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-white border border-gray-200 rounded-lg shadow-lg p-3 text-sm">
          <div className="font-semibold">{data.name}</div>
          <div className="text-gray-600 mt-1">
            Enrichment: {data.enrichmentScore.toFixed(2)}
          </div>
          <div className="text-gray-600">
            p-value: {data.pValue.toExponential(2)}
          </div>
          <div className="mt-1">
            <span className={`text-xs font-medium ${data.direction === 'up' ? 'text-red-600' : 'text-blue-600'}`}>
              {data.direction === 'up' ? 'Activated' : 'Suppressed'}
            </span>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-sm font-medium mb-4">MSigDB Hallmark Pathways</h3>
        <div className="border border-gray-200 rounded-lg p-6 bg-white">
          <ResponsiveContainer width="100%" height={500}>
            <BarChart
              data={sortedPathways}
              layout="vertical"
              margin={{ top: 5, right: 30, left: 200, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                type="number"
                stroke="#6b7280"
                label={{ value: 'Enrichment Score', position: 'bottom', offset: 0, style: { fill: '#1f2937', fontSize: 12 } }}
              />
              <YAxis
                type="category"
                dataKey="name"
                stroke="#6b7280"
                tick={{ fontSize: 12 }}
                width={190}
              />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="enrichmentScore" radius={[0, 4, 4, 0]}>
                {sortedPathways.map((pathway, index) => (
                  <Cell
                    key={`cell-${index}`}
                    fill={pathway.direction === 'up' ? '#ef4444' : '#3b82f6'}
                    opacity={0.8}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="flex items-center gap-6 text-sm">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded bg-red-500" />
          <span className="text-gray-600">Activated pathways</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded bg-blue-500" />
          <span className="text-gray-600">Suppressed pathways</span>
        </div>
      </div>
    </div>
  );
}
