import { useState, useEffect } from 'react';
import { VolcanoPlot } from './VolcanoPlot';
import { TopGenesTab } from './TopGenesTab';
import { PathwaysTab } from './PathwaysTab';
import { KnownBiologyTab } from './KnownBiologyTab';
import { DrugLandscapeTab } from './DrugLandscapeTab';
import { GeneData, PathwayData, DrugLandscapePoint, DrugCluster } from '../data/mockData';

interface ResultsData {
  genes: GeneData[];
  pathways: PathwayData[];
  knownBiology: {
    title: string;
    description: string;
    checks: Array<{ gene: string; expected: 'up' | 'down'; found: boolean }>;
    citations: Array<{ title: string; url: string }>;
  };
}

interface ResultsAreaProps {
  perturbationAData: ResultsData;
  perturbationBData: ResultsData | null;
  landscapeData: DrugLandscapePoint[];
  clusters: DrugCluster[];
  selectedDrugA: string | null;
  selectedDrugB: string | null;
  currentCellLine: string;
  onDrugSelect: (drugId: string, isShiftKey: boolean) => void;
  initialTab?: 'volcano' | 'topGenes' | 'pathways' | 'drugLandscape' | 'knownBiology';
}

type TabType = 'volcano' | 'topGenes' | 'pathways' | 'drugLandscape' | 'knownBiology';

export function ResultsArea({ 
  perturbationAData, 
  perturbationBData,
  landscapeData,
  clusters,
  selectedDrugA,
  selectedDrugB,
  currentCellLine,
  onDrugSelect,
  initialTab = 'volcano'
}: ResultsAreaProps) {
  const [activeTab, setActiveTab] = useState<TabType>(initialTab);

  // Update active tab when initialTab changes
  useEffect(() => {
    setActiveTab(initialTab);
  }, [initialTab]);

  const tabs = [
    { id: 'volcano' as TabType, label: 'Volcano' },
    { id: 'topGenes' as TabType, label: 'Top Genes' },
    { id: 'pathways' as TabType, label: 'Pathways' },
    { id: 'drugLandscape' as TabType, label: 'Drug Landscape' },
    { id: 'knownBiology' as TabType, label: 'Known Biology Check' },
  ];

  const renderTabContent = (data: ResultsData) => {
    switch (activeTab) {
      case 'volcano':
        return <VolcanoPlot data={data.genes} />;
      case 'topGenes':
        return <TopGenesTab data={data.genes} />;
      case 'pathways':
        return <PathwaysTab pathways={data.pathways} />;
      case 'knownBiology':
        return (
          <KnownBiologyTab
            title={data.knownBiology.title}
            description={data.knownBiology.description}
            checks={data.knownBiology.checks}
            citations={data.knownBiology.citations}
          />
        );
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-gray-50 overflow-hidden">
      {/* Tabs */}
      <div className="border-b border-gray-200 bg-white px-6">
        <div className="flex gap-8">
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-3 text-sm font-medium border-b-2 transition-colors ${
                activeTab === tab.id
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto">
        {activeTab === 'drugLandscape' ? (
          // Drug Landscape is always full-width
          <div className="p-6 h-full">
            <DrugLandscapeTab
              landscapeData={landscapeData}
              clusters={clusters}
              selectedDrugA={selectedDrugA}
              selectedDrugB={selectedDrugB}
              currentCellLine={currentCellLine}
              onDrugSelect={onDrugSelect}
            />
          </div>
        ) : perturbationBData ? (
          // Split view for other tabs
          <div className="flex h-full">
            <div className="flex-1 p-6 border-r border-gray-200">
              <div className="mb-4">
                <span className="text-xs uppercase tracking-wide text-gray-500">Perturbation A</span>
              </div>
              <div className="h-[calc(100%-2rem)]">
                {renderTabContent(perturbationAData)}
              </div>
            </div>
            <div className="flex-1 p-6">
              <div className="mb-4">
                <span className="text-xs uppercase tracking-wide text-gray-500">Perturbation B</span>
              </div>
              <div className="h-[calc(100%-2rem)]">
                {renderTabContent(perturbationBData)}
              </div>
            </div>
          </div>
        ) : (
          // Single view
          <div className="p-6 h-full">
            {renderTabContent(perturbationAData)}
          </div>
        )}
      </div>
    </div>
  );
}