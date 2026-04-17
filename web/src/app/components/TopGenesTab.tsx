import { GeneData } from '../data/mockData';

interface TopGenesTabProps {
  data: GeneData[];
}

export function TopGenesTab({ data }: TopGenesTabProps) {
  // Sort by p-value and fold change
  const upregulated = data
    .filter(g => g.log2FoldChange > 0 && g.pValue < 0.05)
    .sort((a, b) => a.pValue - b.pValue)
    .slice(0, 20);

  const downregulated = data
    .filter(g => g.log2FoldChange < 0 && g.pValue < 0.05)
    .sort((a, b) => a.pValue - b.pValue)
    .slice(0, 20);

  const GeneTable = ({ genes, title, color }: { genes: GeneData[], title: string, color: string }) => (
    <div>
      <h3 className="text-sm font-medium mb-3 flex items-center gap-2">
        <div className={`w-2 h-2 rounded-full ${color}`} />
        {title}
      </h3>
      <div className="border border-gray-200 rounded-lg overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              <th className="text-left py-2 px-3 font-medium text-gray-700">Gene</th>
              <th className="text-right py-2 px-3 font-medium text-gray-700">log2 FC</th>
              <th className="text-right py-2 px-3 font-medium text-gray-700">p-value</th>
              <th className="text-left py-2 px-3 font-medium text-gray-700">Description</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {genes.map((gene, idx) => (
              <tr key={idx} className="hover:bg-gray-50 transition-colors">
                <td className="py-2 px-3">
                  <button className="font-medium text-blue-600 hover:text-blue-700 hover:underline">
                    {gene.symbol}
                  </button>
                </td>
                <td className="py-2 px-3 text-right font-mono text-xs">
                  {gene.log2FoldChange.toFixed(2)}
                </td>
                <td className="py-2 px-3 text-right font-mono text-xs">
                  {gene.pValue.toExponential(2)}
                </td>
                <td className="py-2 px-3 text-gray-600 text-xs">
                  {gene.description || 'No description available'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );

  return (
    <div className="grid grid-cols-2 gap-6">
      <GeneTable genes={upregulated} title="Top 20 Upregulated" color="bg-red-500" />
      <GeneTable genes={downregulated} title="Top 20 Downregulated" color="bg-blue-500" />
    </div>
  );
}
