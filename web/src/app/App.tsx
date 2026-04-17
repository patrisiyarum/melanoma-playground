import { useState, useMemo } from 'react';
import { Header } from './components/Header';
import { PerturbationControls, PerturbationConfig } from './components/PerturbationControls';
import { ResultsArea } from './components/ResultsArea';
import {
  generateTamoxifenMCF7Data,
  generateTrichostatinMCF7Data,
  pathwaysTamoxifenMCF7,
  pathwaysTrichostatinMCF7,
  knownBiologyTamoxifenMCF7,
  knownBiologyTrichostatinMCF7,
  generateDrugLandscape,
  drugClusters,
  Example
} from './data/mockData';

function App() {
  const [perturbationA, setPerturbationA] = useState<PerturbationConfig>({
    cellLine: 'mcf7',
    type: 'drug',
    selection: 'tamoxifen'
  });

  const [perturbationB, setPerturbationB] = useState<PerturbationConfig | null>(null);

  const [showAbout, setShowAbout] = useState(false);
  const [initialTab, setInitialTab] = useState<'volcano' | 'topGenes' | 'pathways' | 'drugLandscape' | 'knownBiology'>('volcano');

  // Generate landscape data once
  const landscapeData = useMemo(() => generateDrugLandscape(), []);

  // Get data based on current selections
  const getDataForPerturbation = (config: PerturbationConfig) => {
    // For demo purposes, we'll return different data sets based on the drug selection
    if (config.selection === 'tamoxifen') {
      return {
        genes: generateTamoxifenMCF7Data(),
        pathways: pathwaysTamoxifenMCF7,
        knownBiology: knownBiologyTamoxifenMCF7
      };
    } else if (config.selection === 'trichostatin-a') {
      return {
        genes: generateTrichostatinMCF7Data(),
        pathways: pathwaysTrichostatinMCF7,
        knownBiology: knownBiologyTrichostatinMCF7
      };
    } else {
      // Default to tamoxifen data
      return {
        genes: generateTamoxifenMCF7Data(),
        pathways: pathwaysTamoxifenMCF7,
        knownBiology: knownBiologyTamoxifenMCF7
      };
    }
  };

  const perturbationAData = getDataForPerturbation(perturbationA);
  const perturbationBData = perturbationB ? getDataForPerturbation(perturbationB) : null;

  const handleExampleSelect = (example: Example) => {
    setPerturbationA(example.perturbationA);
    setPerturbationB(example.perturbationB || null);
    
    // If it's the landscape example, switch to that tab
    if (example.id === 'explore-mcf7-landscape') {
      setInitialTab('drugLandscape');
    } else {
      setInitialTab('volcano');
    }
  };

  const handleShareClick = () => {
    // In a real app, this would generate a shareable link
    alert('Share functionality would generate a URL with the current state encoded.');
  };

  const handleDrugSelect = (drugId: string, isShiftKey: boolean) => {
    // Load drug into perturbation A or B depending on shift key
    if (isShiftKey) {
      // Load into perturbation B
      setPerturbationB({
        cellLine: perturbationA.cellLine,
        type: 'drug',
        selection: drugId
      });
    } else {
      // Load into perturbation A
      setPerturbationA({
        ...perturbationA,
        type: 'drug',
        selection: drugId
      });
    }
  };

  return (
    <div className="h-screen flex flex-col bg-white">
      <Header
        onExampleSelect={handleExampleSelect}
        onAboutClick={() => setShowAbout(true)}
        onShareClick={handleShareClick}
      />

      <PerturbationControls
        perturbationA={perturbationA}
        perturbationB={perturbationB}
        onPerturbationAChange={setPerturbationA}
        onPerturbationBChange={setPerturbationB}
      />

      <ResultsArea
        perturbationAData={perturbationAData}
        perturbationBData={perturbationBData}
        landscapeData={landscapeData}
        clusters={drugClusters}
        selectedDrugA={perturbationA.type === 'drug' ? perturbationA.selection : null}
        selectedDrugB={perturbationB?.type === 'drug' ? perturbationB.selection : null}
        currentCellLine={perturbationA.cellLine}
        onDrugSelect={handleDrugSelect}
        initialTab={initialTab}
      />

      {/* About Modal */}
      {showAbout && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 p-6">
            <h2 className="text-xl font-medium mb-4">About Perturbation Explorer</h2>
            <div className="space-y-3 text-sm text-gray-700 leading-relaxed">
              <p>
                Perturbation Explorer is a research tool for analyzing gene expression changes in 
                cancer cells treated with drugs or genetic perturbations.
              </p>
              <p>
                The tool visualizes differential gene expression through interactive volcano plots, 
                identifies enriched biological pathways, and validates results against known biology 
                to build confidence in data quality.
              </p>
              <p>
                <strong>Features:</strong>
              </p>
              <ul className="list-disc list-inside space-y-1 ml-2">
                <li>Compare two perturbations side-by-side</li>
                <li>Interactive volcano plots with labeled key genes</li>
                <li>Pathway enrichment analysis using MSigDB Hallmark gene sets</li>
                <li>Drug landscape visualization showing 1000+ drugs in UMAP space</li>
                <li>Known biology validation checks</li>
              </ul>
              <p className="text-xs text-gray-500 mt-4">
                This is a demonstration interface. In a production version, data would be loaded 
                from a real gene expression database.
              </p>
            </div>
            <div className="mt-6 flex justify-end">
              <button
                onClick={() => setShowAbout(false)}
                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors text-sm"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;