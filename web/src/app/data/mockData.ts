// Mock data for the perturbation explorer

export interface CellLine {
  id: string;
  name: string;
  description: string;
}

export interface Drug {
  id: string;
  name: string;
  dose: string;
  time: string;
}

export interface GeneKnockout {
  id: string;
  name: string;
}

export interface GeneData {
  symbol: string;
  log2FoldChange: number;
  pValue: number;
  description?: string;
  labeled?: boolean;
}

export interface PathwayData {
  name: string;
  enrichmentScore: number;
  pValue: number;
  direction: 'up' | 'down';
}

export interface KnownBiologyCheck {
  gene: string;
  expected: 'up' | 'down';
  found: boolean;
}

export interface DrugLandscapePoint {
  id: string;
  name: string;
  x: number;
  y: number;
  mechanism: 'kinase-inhibitor' | 'chemotherapy' | 'epigenetic' | 'hormone' | 'unknown';
  dose: string;
  time: string;
  cluster?: string;
}

export interface DrugCluster {
  id: string;
  name: string;
  description: string;
  centerX: number;
  centerY: number;
}

export const cellLines: CellLine[] = [
  { id: 'mcf7', name: 'MCF7', description: 'breast cancer, ER+' },
  { id: 'pc3', name: 'PC3', description: 'prostate cancer, ER-' },
  { id: 'a549', name: 'A549', description: 'lung adenocarcinoma' },
  { id: 'hela', name: 'HeLa', description: 'cervical cancer' },
];

export const drugs: Drug[] = [
  { id: 'tamoxifen', name: 'Tamoxifen', dose: '10 μM', time: '24h' },
  { id: 'fulvestrant', name: 'Fulvestrant', dose: '100 nM', time: '24h' },
  { id: 'trichostatin-a', name: 'Trichostatin A', dose: '1 μM', time: '6h' },
  { id: 'doxorubicin', name: 'Doxorubicin', dose: '1 μM', time: '24h' },
];

export const geneKnockouts: GeneKnockout[] = [
  { id: 'esr1', name: 'ESR1' },
  { id: 'tp53', name: 'TP53' },
  { id: 'brca1', name: 'BRCA1' },
  { id: 'myc', name: 'MYC' },
];

// Generate mock gene expression data for Tamoxifen on MCF7
export const generateTamoxifenMCF7Data = (): GeneData[] => {
  const heroGenes: GeneData[] = [
    // Downregulated genes (tamoxifen suppresses ER targets)
    { symbol: 'TFF1', log2FoldChange: -2.8, pValue: 1e-10, description: 'Trefoil factor 1, ER target gene', labeled: true },
    { symbol: 'PGR', log2FoldChange: -2.3, pValue: 5e-9, description: 'Progesterone receptor, ER target', labeled: true },
    { symbol: 'GREB1', log2FoldChange: -2.5, pValue: 2e-9, description: 'Growth regulating estrogen receptor binding 1', labeled: true },
    { symbol: 'MYC', log2FoldChange: -1.8, pValue: 1e-7, description: 'MYC proto-oncogene', labeled: true },
    { symbol: 'ESR1', log2FoldChange: -1.5, pValue: 5e-6, description: 'Estrogen receptor 1', labeled: true },
    { symbol: 'CCND1', log2FoldChange: -1.2, pValue: 2e-5, description: 'Cyclin D1, cell cycle regulator', labeled: true },
    
    // Upregulated genes
    { symbol: 'CDKN1A', log2FoldChange: 2.1, pValue: 1e-8, description: 'Cyclin dependent kinase inhibitor 1A (p21)', labeled: true },
    { symbol: 'GADD45A', log2FoldChange: 1.8, pValue: 3e-7, description: 'Growth arrest and DNA damage inducible alpha', labeled: true },
  ];

  // Generate random background genes
  const backgroundGenes: GeneData[] = [];
  const geneSymbols = ['ACTB', 'GAPDH', 'TUBB', 'ALDOA', 'ENO1', 'LDHA', 'PKM', 'PGK1', 
                        'TPI1', 'PPIA', 'RPL13', 'RPLP0', 'RPS18', 'B2M', 'UBC'];
  
  for (let i = 0; i < 12000; i++) {
    const log2FC = (Math.random() - 0.5) * 8; // Random fold change between -4 and 4
    const pValue = Math.pow(10, -(Math.random() * 12)); // Random p-value
    
    const symbol = i < geneSymbols.length 
      ? geneSymbols[i] 
      : `GENE${i.toString().padStart(5, '0')}`;
    
    backgroundGenes.push({
      symbol,
      log2FoldChange: log2FC,
      pValue,
      description: `Generic gene ${symbol}`,
      labeled: false
    });
  }

  return [...heroGenes, ...backgroundGenes];
};

// Generate mock data for Trichostatin A on MCF7 (HDAC inhibitor)
export const generateTrichostatinMCF7Data = (): GeneData[] => {
  const heroGenes: GeneData[] = [
    { symbol: 'CDKN1A', log2FoldChange: 3.2, pValue: 1e-11, description: 'p21, cell cycle arrest', labeled: true },
    { symbol: 'GADD45A', log2FoldChange: 2.8, pValue: 5e-10, description: 'DNA damage response', labeled: true },
    { symbol: 'BTG2', log2FoldChange: 2.5, pValue: 1e-9, description: 'Growth arrest', labeled: true },
    { symbol: 'HDAC1', log2FoldChange: -1.5, pValue: 2e-6, description: 'Histone deacetylase 1', labeled: true },
  ];

  const backgroundGenes: GeneData[] = [];
  for (let i = 0; i < 12000; i++) {
    const log2FC = (Math.random() - 0.5) * 8;
    const pValue = Math.pow(10, -(Math.random() * 12));
    backgroundGenes.push({
      symbol: `GENE${i.toString().padStart(5, '0')}`,
      log2FoldChange: log2FC,
      pValue,
      labeled: false
    });
  }

  return [...heroGenes, ...backgroundGenes];
};

export const pathwaysTamoxifenMCF7: PathwayData[] = [
  { name: 'Estrogen Response Early', enrichmentScore: 8.5, pValue: 1e-15, direction: 'down' },
  { name: 'Estrogen Response Late', enrichmentScore: 7.2, pValue: 5e-12, direction: 'down' },
  { name: 'MYC Targets V1', enrichmentScore: 5.8, pValue: 2e-10, direction: 'down' },
  { name: 'E2F Targets', enrichmentScore: 4.5, pValue: 1e-8, direction: 'down' },
  { name: 'G2M Checkpoint', enrichmentScore: 4.2, pValue: 5e-8, direction: 'down' },
  { name: 'P53 Pathway', enrichmentScore: 3.8, pValue: 1e-6, direction: 'up' },
  { name: 'Apoptosis', enrichmentScore: 3.2, pValue: 5e-6, direction: 'up' },
  { name: 'DNA Repair', enrichmentScore: 2.8, pValue: 1e-5, direction: 'up' },
];

export const pathwaysTrichostatinMCF7: PathwayData[] = [
  { name: 'P53 Pathway', enrichmentScore: 9.2, pValue: 1e-16, direction: 'up' },
  { name: 'Apoptosis', enrichmentScore: 7.5, pValue: 2e-13, direction: 'up' },
  { name: 'DNA Repair', enrichmentScore: 6.8, pValue: 1e-11, direction: 'up' },
  { name: 'Cell Cycle Arrest', enrichmentScore: 6.2, pValue: 5e-10, direction: 'up' },
  { name: 'MYC Targets V1', enrichmentScore: 4.5, pValue: 1e-7, direction: 'down' },
  { name: 'E2F Targets', enrichmentScore: 4.0, pValue: 5e-7, direction: 'down' },
];

export const knownBiologyTamoxifenMCF7 = {
  title: 'Expected behavior for Tamoxifen on MCF7',
  description: 'Tamoxifen blocks the estrogen receptor in ER+ breast cancer cells. We expect suppression of ESR1 targets: TFF1, PGR, GREB1, MYC.',
  checks: [
    { gene: 'TFF1', expected: 'down' as const, found: true },
    { gene: 'PGR', expected: 'down' as const, found: true },
    { gene: 'GREB1', expected: 'down' as const, found: true },
    { gene: 'MYC', expected: 'down' as const, found: true },
    { gene: 'ESR1', expected: 'down' as const, found: true },
  ],
  citations: [
    { title: 'Jordan et al. (1987) - Tamoxifen action in breast cancer', url: '#' },
    { title: 'Carroll et al. (2006) - ER genomic binding sites', url: '#' },
  ]
};

export const knownBiologyTrichostatinMCF7 = {
  title: 'Expected behavior for Trichostatin A on MCF7',
  description: 'Trichostatin A is an HDAC inhibitor that causes hyperacetylation of histones, leading to chromatin relaxation. We expect activation of p53 pathway genes and cell cycle arrest.',
  checks: [
    { gene: 'CDKN1A', expected: 'up' as const, found: true },
    { gene: 'GADD45A', expected: 'up' as const, found: true },
    { gene: 'BTG2', expected: 'up' as const, found: true },
    { gene: 'HDAC1', expected: 'down' as const, found: true },
  ],
  citations: [
    { title: 'Marks et al. (2001) - HDAC inhibitor mechanisms', url: '#' },
    { title: 'Gui et al. (2004) - TSA induces p21', url: '#' },
  ]
};

export interface Example {
  id: string;
  name: string;
  perturbationA: {
    cellLine: string;
    type: 'drug' | 'knockout';
    selection: string;
  };
  perturbationB?: {
    cellLine: string;
    type: 'drug' | 'knockout';
    selection: string;
  };
}

export const examples: Example[] = [
  {
    id: 'tamoxifen-mcf7',
    name: 'Tamoxifen on MCF7',
    perturbationA: {
      cellLine: 'mcf7',
      type: 'drug',
      selection: 'tamoxifen'
    }
  },
  {
    id: 'trichostatin-mcf7',
    name: 'Trichostatin A on MCF7',
    perturbationA: {
      cellLine: 'mcf7',
      type: 'drug',
      selection: 'trichostatin-a'
    }
  },
  {
    id: 'tamoxifen-vs-fulvestrant',
    name: 'Tamoxifen vs Fulvestrant on MCF7',
    perturbationA: {
      cellLine: 'mcf7',
      type: 'drug',
      selection: 'tamoxifen'
    },
    perturbationB: {
      cellLine: 'mcf7',
      type: 'drug',
      selection: 'fulvestrant'
    }
  },
  {
    id: 'tamoxifen-mcf7-vs-pc3',
    name: 'Tamoxifen on MCF7 vs PC3',
    perturbationA: {
      cellLine: 'mcf7',
      type: 'drug',
      selection: 'tamoxifen'
    },
    perturbationB: {
      cellLine: 'pc3',
      type: 'drug',
      selection: 'tamoxifen'
    }
  },
  {
    id: 'explore-mcf7-landscape',
    name: 'Explore the MCF7 drug landscape',
    perturbationA: {
      cellLine: 'mcf7',
      type: 'drug',
      selection: 'tamoxifen'
    }
  }
];

// Generate mock drug landscape data for MCF7
export const generateDrugLandscape = (): DrugLandscapePoint[] => {
  const landscapes: DrugLandscapePoint[] = [];
  
  // Known drugs with specific positions
  const knownDrugs = [
    { id: 'tamoxifen', name: 'Tamoxifen', x: -3.5, y: 2.1, mechanism: 'hormone' as const, cluster: 'ER antagonists' },
    { id: 'fulvestrant', name: 'Fulvestrant', x: -3.2, y: 2.4, mechanism: 'hormone' as const, cluster: 'ER antagonists' },
    { id: 'trichostatin-a', name: 'Trichostatin A', x: 1.8, y: -2.5, mechanism: 'epigenetic' as const, cluster: 'HDAC inhibitors' },
    { id: 'doxorubicin', name: 'Doxorubicin', x: 4.2, y: 1.3, mechanism: 'chemotherapy' as const, cluster: 'DNA damage' },
  ];

  knownDrugs.forEach(drug => {
    landscapes.push({
      id: drug.id,
      name: drug.name,
      x: drug.x,
      y: drug.y,
      mechanism: drug.mechanism,
      dose: '10 μM',
      time: '24h',
      cluster: drug.cluster
    });
  });

  // Generate ER antagonist cluster (around tamoxifen)
  for (let i = 0; i < 25; i++) {
    const angle = (Math.PI * 2 * i) / 25;
    const radius = 0.3 + Math.random() * 0.8;
    landscapes.push({
      id: `er-drug-${i}`,
      name: `ER-drug-${i}`,
      x: -3.5 + Math.cos(angle) * radius,
      y: 2.1 + Math.sin(angle) * radius,
      mechanism: 'hormone',
      dose: '10 μM',
      time: '24h',
      cluster: 'ER antagonists'
    });
  }

  // Generate HDAC inhibitor cluster
  for (let i = 0; i < 30; i++) {
    const angle = (Math.PI * 2 * i) / 30;
    const radius = 0.4 + Math.random() * 1.0;
    landscapes.push({
      id: `hdac-drug-${i}`,
      name: `HDAC-inhibitor-${i}`,
      x: 1.8 + Math.cos(angle) * radius,
      y: -2.5 + Math.sin(angle) * radius,
      mechanism: 'epigenetic',
      dose: '1 μM',
      time: '6h',
      cluster: 'HDAC inhibitors'
    });
  }

  // Generate kinase inhibitor cluster
  for (let i = 0; i < 80; i++) {
    const angle = (Math.PI * 2 * i) / 80;
    const radius = 0.5 + Math.random() * 1.5;
    landscapes.push({
      id: `kinase-drug-${i}`,
      name: `Kinase-inhibitor-${i}`,
      x: -1.5 + Math.cos(angle) * radius,
      y: -1.2 + Math.sin(angle) * radius,
      mechanism: 'kinase-inhibitor',
      dose: '1 μM',
      time: '24h',
      cluster: 'MAPK pathway suppression'
    });
  }

  // Generate chemotherapy cluster
  for (let i = 0; i < 40; i++) {
    const angle = (Math.PI * 2 * i) / 40;
    const radius = 0.4 + Math.random() * 1.2;
    landscapes.push({
      id: `chemo-drug-${i}`,
      name: `Chemotherapy-${i}`,
      x: 4.2 + Math.cos(angle) * radius,
      y: 1.3 + Math.sin(angle) * radius,
      mechanism: 'chemotherapy',
      dose: '1 μM',
      time: '24h',
      cluster: 'DNA damage'
    });
  }

  // Generate proteasome inhibitor cluster
  for (let i = 0; i < 25; i++) {
    const angle = (Math.PI * 2 * i) / 25;
    const radius = 0.3 + Math.random() * 0.9;
    landscapes.push({
      id: `proteasome-drug-${i}`,
      name: `Proteasome-inhibitor-${i}`,
      x: 2.8 + Math.cos(angle) * radius,
      y: 3.5 + Math.sin(angle) * radius,
      mechanism: 'unknown',
      dose: '100 nM',
      time: '24h',
      cluster: 'Proteasome inhibition'
    });
  }

  // Generate cell cycle arrest cluster
  for (let i = 0; i < 35; i++) {
    const angle = (Math.PI * 2 * i) / 35;
    const radius = 0.4 + Math.random() * 1.1;
    landscapes.push({
      id: `cell-cycle-drug-${i}`,
      name: `Cell-cycle-drug-${i}`,
      x: -2.2 + Math.cos(angle) * radius,
      y: -3.8 + Math.sin(angle) * radius,
      mechanism: 'unknown',
      dose: '10 μM',
      time: '24h',
      cluster: 'Cell cycle arrest'
    });
  }

  // Generate random scattered drugs
  for (let i = 0; i < 800; i++) {
    landscapes.push({
      id: `random-drug-${i}`,
      name: `Drug-${i}`,
      x: (Math.random() - 0.5) * 12,
      y: (Math.random() - 0.5) * 12,
      mechanism: 'unknown',
      dose: '1 μM',
      time: '24h'
    });
  }

  return landscapes;
};

export const drugClusters: DrugCluster[] = [
  {
    id: 'er-antagonists',
    name: 'ER antagonists',
    description: 'Estrogen receptor targeting therapies',
    centerX: -3.5,
    centerY: 2.1
  },
  {
    id: 'mapk-suppression',
    name: 'MAPK pathway suppression',
    description: 'Kinase inhibitors affecting MAPK signaling',
    centerX: -1.5,
    centerY: -1.2
  },
  {
    id: 'hdac-inhibitors',
    name: 'HDAC inhibitors',
    description: 'Epigenetic modulators',
    centerX: 1.8,
    centerY: -2.5
  },
  {
    id: 'dna-damage',
    name: 'DNA damage',
    description: 'Chemotherapy and DNA damaging agents',
    centerX: 4.2,
    centerY: 1.3
  },
  {
    id: 'proteasome-inhibition',
    name: 'Proteasome inhibition',
    description: 'Protein degradation inhibitors',
    centerX: 2.8,
    centerY: 3.5
  },
  {
    id: 'cell-cycle-arrest',
    name: 'Cell cycle arrest',
    description: 'Cell cycle checkpoint modulators',
    centerX: -2.2,
    centerY: -3.8
  }
];