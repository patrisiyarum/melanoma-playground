import { Info, Plus, X, ChevronDown, ChevronUp } from 'lucide-react';
import { SearchableDropdown } from './SearchableDropdown';
import { cellLines, drugs, geneKnockouts } from '../data/mockData';
import { useState } from 'react';

export interface PerturbationConfig {
  cellLine: string;
  type: 'drug' | 'knockout';
  selection: string;
}

interface PerturbationControlsProps {
  perturbationA: PerturbationConfig;
  perturbationB: PerturbationConfig | null;
  onPerturbationAChange: (config: PerturbationConfig) => void;
  onPerturbationBChange: (config: PerturbationConfig | null) => void;
}

export function PerturbationControls({
  perturbationA,
  perturbationB,
  onPerturbationAChange,
  onPerturbationBChange
}: PerturbationControlsProps) {
  const [expandedDoseA, setExpandedDoseA] = useState(false);
  const [expandedDoseB, setExpandedDoseB] = useState(false);

  const cellLineOptions = cellLines.map(cl => ({
    id: cl.id,
    label: cl.name,
    sublabel: cl.description
  }));

  const drugOptions = drugs.map(d => ({
    id: d.id,
    label: d.name,
    sublabel: `${d.dose}, ${d.time}`
  }));

  const knockoutOptions = geneKnockouts.map(g => ({
    id: g.id,
    label: g.name
  }));

  const getDoseTimeInfo = (drugId: string) => {
    const drug = drugs.find(d => d.id === drugId);
    return drug ? `${drug.dose}, ${drug.time}` : '';
  };

  return (
    <div className="h-[120px] border-b border-gray-200 bg-white px-6 flex items-center">
      <div className="flex-1 flex items-center gap-8">
        {/* Perturbation A */}
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-3">
            <span className="text-xs uppercase tracking-wide text-gray-500">Perturbation A</span>
          </div>

          <div className="flex items-start gap-3">
            <div className="flex-1 space-y-2">
              <div className="flex items-center gap-2">
                <SearchableDropdown
                  options={cellLineOptions}
                  value={perturbationA.cellLine}
                  onChange={(value) => onPerturbationAChange({ ...perturbationA, cellLine: value })}
                  placeholder="Select cell line"
                />
                <button className="p-1.5 text-gray-400 hover:text-gray-600 transition-colors">
                  <Info className="w-4 h-4" />
                </button>
              </div>

              <div className="flex items-center gap-2">
                <div className="flex bg-gray-100 rounded-lg p-0.5">
                  <button
                    onClick={() => onPerturbationAChange({ ...perturbationA, type: 'drug' })}
                    className={`px-3 py-1 text-xs rounded-md transition-colors ${
                      perturbationA.type === 'drug'
                        ? 'bg-white text-gray-900 shadow-sm'
                        : 'text-gray-600 hover:text-gray-900'
                    }`}
                  >
                    Drug
                  </button>
                  <button
                    onClick={() => onPerturbationAChange({ ...perturbationA, type: 'knockout' })}
                    className={`px-3 py-1 text-xs rounded-md transition-colors ${
                      perturbationA.type === 'knockout'
                        ? 'bg-white text-gray-900 shadow-sm'
                        : 'text-gray-600 hover:text-gray-900'
                    }`}
                  >
                    Gene knockout
                  </button>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <SearchableDropdown
                  options={perturbationA.type === 'drug' ? drugOptions : knockoutOptions}
                  value={perturbationA.selection}
                  onChange={(value) => onPerturbationAChange({ ...perturbationA, selection: value })}
                  placeholder={perturbationA.type === 'drug' ? 'Select drug' : 'Select gene'}
                />
                {perturbationA.type === 'drug' && perturbationA.selection && (
                  <span className="text-xs text-gray-500 whitespace-nowrap">
                    {getDoseTimeInfo(perturbationA.selection)}
                  </span>
                )}
              </div>

              {perturbationA.type === 'drug' && (
                <button
                  onClick={() => setExpandedDoseA(!expandedDoseA)}
                  className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-700 transition-colors"
                >
                  {expandedDoseA ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                  dose/time advanced
                </button>
              )}

              {expandedDoseA && (
                <div className="pl-4 pt-1 space-y-2 text-xs">
                  <div>
                    <label className="text-gray-600 block mb-1">Dose (μM)</label>
                    <input
                      type="text"
                      defaultValue="10"
                      className="w-24 px-2 py-1 border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="text-gray-600 block mb-1">Time (hours)</label>
                    <input
                      type="text"
                      defaultValue="24"
                      className="w-24 px-2 py-1 border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Vertical divider */}
        <div className="w-px h-20 bg-gray-200" />

        {/* Perturbation B */}
        <div className="flex-1">
          {perturbationB ? (
            <>
              <div className="flex items-center gap-2 mb-3">
                <span className="text-xs uppercase tracking-wide text-gray-500">Perturbation B</span>
                <button
                  onClick={() => onPerturbationBChange(null)}
                  className="ml-auto p-1 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="flex items-start gap-3">
                <div className="flex-1 space-y-2">
                  <div className="flex items-center gap-2">
                    <SearchableDropdown
                      options={cellLineOptions}
                      value={perturbationB.cellLine}
                      onChange={(value) => onPerturbationBChange({ ...perturbationB, cellLine: value })}
                      placeholder="Select cell line"
                    />
                    <button className="p-1.5 text-gray-400 hover:text-gray-600 transition-colors">
                      <Info className="w-4 h-4" />
                    </button>
                  </div>

                  <div className="flex items-center gap-2">
                    <div className="flex bg-gray-100 rounded-lg p-0.5">
                      <button
                        onClick={() => onPerturbationBChange({ ...perturbationB, type: 'drug' })}
                        className={`px-3 py-1 text-xs rounded-md transition-colors ${
                          perturbationB.type === 'drug'
                            ? 'bg-white text-gray-900 shadow-sm'
                            : 'text-gray-600 hover:text-gray-900'
                        }`}
                      >
                        Drug
                      </button>
                      <button
                        onClick={() => onPerturbationBChange({ ...perturbationB, type: 'knockout' })}
                        className={`px-3 py-1 text-xs rounded-md transition-colors ${
                          perturbationB.type === 'knockout'
                            ? 'bg-white text-gray-900 shadow-sm'
                            : 'text-gray-600 hover:text-gray-900'
                        }`}
                      >
                        Gene knockout
                      </button>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <SearchableDropdown
                      options={perturbationB.type === 'drug' ? drugOptions : knockoutOptions}
                      value={perturbationB.selection}
                      onChange={(value) => onPerturbationBChange({ ...perturbationB, selection: value })}
                      placeholder={perturbationB.type === 'drug' ? 'Select drug' : 'Select gene'}
                    />
                    {perturbationB.type === 'drug' && perturbationB.selection && (
                      <span className="text-xs text-gray-500 whitespace-nowrap">
                        {getDoseTimeInfo(perturbationB.selection)}
                      </span>
                    )}
                  </div>

                  {perturbationB.type === 'drug' && (
                    <button
                      onClick={() => setExpandedDoseB(!expandedDoseB)}
                      className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-700 transition-colors"
                    >
                      {expandedDoseB ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                      dose/time advanced
                    </button>
                  )}

                  {expandedDoseB && (
                    <div className="pl-4 pt-1 space-y-2 text-xs">
                      <div>
                        <label className="text-gray-600 block mb-1">Dose (μM)</label>
                        <input
                          type="text"
                          defaultValue="10"
                          className="w-24 px-2 py-1 border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                      <div>
                        <label className="text-gray-600 block mb-1">Time (hours)</label>
                        <input
                          type="text"
                          defaultValue="24"
                          className="w-24 px-2 py-1 border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </>
          ) : (
            <button
              onClick={() => onPerturbationBChange({
                cellLine: 'mcf7',
                type: 'drug',
                selection: 'tamoxifen'
              })}
              className="w-full h-full flex items-center justify-center gap-2 text-gray-400 hover:text-gray-600 hover:bg-gray-50 rounded-lg transition-colors"
            >
              <Plus className="w-5 h-5" />
              <span className="text-sm">Add comparison</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
