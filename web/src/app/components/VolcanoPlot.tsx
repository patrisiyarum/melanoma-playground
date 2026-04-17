import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine, Label } from 'recharts';
import { Download } from 'lucide-react';
import { GeneData } from '../data/mockData';

interface VolcanoPlotProps {
  data: GeneData[];
}

export function VolcanoPlot({ data }: VolcanoPlotProps) {
  // Transform data for the plot
  const plotData = data.map(gene => ({
    x: gene.log2FoldChange,
    y: -Math.log10(gene.pValue),
    symbol: gene.symbol,
    pValue: gene.pValue,
    foldChange: gene.log2FoldChange,
    labeled: gene.labeled,
    // Color by significance
    significance: Math.abs(gene.log2FoldChange) > 1 && gene.pValue < 0.05
      ? (gene.log2FoldChange > 0 ? 'up' : 'down')
      : 'ns'
  }));

  // Calculate summary stats
  const totalGenes = data.length;
  const significantUp = data.filter(g => g.log2FoldChange > 1 && g.pValue < 0.05).length;
  const significantDown = data.filter(g => g.log2FoldChange < -1 && g.pValue < 0.05).length;

  // Separate data by significance for different scatter series
  const upregulated = plotData.filter(d => d.significance === 'up');
  const downregulated = plotData.filter(d => d.significance === 'down');
  const nonSignificant = plotData.filter(d => d.significance === 'ns');

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-white border border-gray-200 rounded-lg shadow-lg p-3 text-sm">
          <div className="font-semibold">{data.symbol}</div>
          <div className="text-gray-600 mt-1">
            log2 FC: {data.foldChange.toFixed(3)}
          </div>
          <div className="text-gray-600">
            p-value: {data.pValue.toExponential(2)}
          </div>
        </div>
      );
    }
    return null;
  };

  const CustomLabel = ({ viewBox, value }: any) => {
    const { x, y } = viewBox;
    return (
      <text
        x={x}
        y={y}
        fill="#1f2937"
        fontSize="12"
        fontWeight="500"
        textAnchor="middle"
        dominantBaseline="middle"
      >
        {value}
      </text>
    );
  };

  return (
    <div className="flex gap-6 h-full">
      {/* Summary stats sidebar */}
      <div className="w-64 flex-shrink-0">
        <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
          <h3 className="text-sm font-medium mb-3">Summary Statistics</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-600">Total genes:</span>
              <span className="font-medium">{totalGenes.toLocaleString()}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Significantly up:</span>
              <span className="font-medium text-red-600">{significantUp}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Significantly down:</span>
              <span className="font-medium text-blue-600">{significantDown}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Volcano plot */}
      <div className="flex-1 flex flex-col">
        <div className="flex-1">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 20, right: 20, bottom: 60, left: 60 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis
                type="number"
                dataKey="x"
                domain={[-6, 6]}
                tickCount={7}
                stroke="#6b7280"
                label={{ value: 'log2 fold change', position: 'bottom', offset: 40, style: { fill: '#1f2937', fontSize: 14 } }}
              />
              <YAxis
                type="number"
                dataKey="y"
                domain={[0, 12]}
                tickCount={7}
                stroke="#6b7280"
                label={{ value: '-log10 p-value', angle: -90, position: 'left', offset: 40, style: { fill: '#1f2937', fontSize: 14 } }}
              />
              <Tooltip content={<CustomTooltip />} />
              
              {/* Reference lines for significance thresholds */}
              <ReferenceLine x={-1} stroke="#9ca3af" strokeDasharray="3 3" />
              <ReferenceLine x={1} stroke="#9ca3af" strokeDasharray="3 3" />
              <ReferenceLine y={-Math.log10(0.05)} stroke="#9ca3af" strokeDasharray="3 3" />

              {/* Plot points by significance */}
              <Scatter
                name="Non-significant"
                data={nonSignificant}
                fill="#d1d5db"
                opacity={0.5}
                shape="circle"
              />
              <Scatter
                name="Downregulated"
                data={downregulated}
                fill="#3b82f6"
                opacity={0.7}
                shape="circle"
              />
              <Scatter
                name="Upregulated"
                data={upregulated}
                fill="#ef4444"
                opacity={0.7}
                shape="circle"
              />
            </ScatterChart>
          </ResponsiveContainer>

          {/* Labeled genes overlay */}
          <div className="relative -mt-[500px] pointer-events-none h-0">
            {plotData
              .filter(d => d.labeled)
              .map((gene, idx) => {
                // Simple positioning logic for labels
                const xPercent = ((gene.x + 6) / 12) * 100;
                const yPercent = 100 - (gene.y / 12) * 100;
                
                return (
                  <div
                    key={gene.symbol}
                    className="absolute text-xs font-medium bg-white/90 px-1.5 py-0.5 rounded border border-gray-300 shadow-sm"
                    style={{
                      left: `${xPercent}%`,
                      top: `${yPercent}%`,
                      transform: 'translate(-50%, -50%)',
                    }}
                  >
                    {gene.symbol}
                  </div>
                );
              })}
          </div>
        </div>

        {/* Legend and download */}
        <div className="flex items-center justify-between pt-4 border-t border-gray-200 mt-4">
          <div className="flex items-center gap-6 text-sm">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-gray-300" />
              <span className="text-gray-600">Non-significant</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-red-500" />
              <span className="text-gray-600">Upregulated</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-blue-500" />
              <span className="text-gray-600">Downregulated</span>
            </div>
          </div>

          <button className="flex items-center gap-2 px-3 py-1.5 text-sm border border-gray-300 rounded-md hover:bg-gray-50 transition-colors">
            <Download className="w-4 h-4" />
            Download plot
          </button>
        </div>
      </div>
    </div>
  );
}
