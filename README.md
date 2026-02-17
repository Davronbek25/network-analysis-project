# Network Analysis Assignments

This repository contains three comprehensive network analysis assignments completed as part of the Network Analysis course at the University of Genova. All assignments utilize the **Bio-Diseasome network**, a real-world biological network representing relationships between human diseases based on shared genetic associations.

## Dataset: Bio-Diseasome Network

The Bio-Diseasome network is a biological network introduced in the landmark paper "The human disease network" (Goh et al., PNAS, 2007).

### Network Characteristics
- **Nodes**: 516 diseases
- **Edges**: 1,188 connections
- **Nature**: Two diseases are connected if they share at least one gene with mutations associated with both diseases
- **Diameter**: 15
- **Average Clustering Coefficient**: 0.6358 (high clustering, indicating tightly knit disease groups)
- **Degree Assortativity**: 0.0666 (near-zero, suggesting random mixing patterns)
- **Average Degree**: 4.60 connections per disease
- **Degree Range**: 1 to 50 connections

The network exhibits **scale-free** properties with some diseases acting as 'hubs' with many genetic associations, while most diseases have relatively few associations.

---

## Assignment 1: Community Detection and Graph Analysis

### Overview
This assignment focuses on analyzing the structural properties of the Bio-Diseasome network and detecting communities using multiple algorithms.

### Key Components

#### 1. Graph Analysis (`analyze_graph.py`)
- Load and parse Matrix Market format (.mtx) files
- Calculate fundamental network metrics:
  - Number of nodes and edges
  - Network diameter
  - Average clustering coefficient
  - Degree assortativity
  - Degree distribution (linear and log-log plots)
- Interpret network characteristics in biological context

#### 2. Community Detection (`community_detection_part1.py`, `community_detection_part2.py`)
Three community detection algorithms implemented:
- **Louvain Algorithm**: Modularity optimization method
- **Leiden Algorithm**: Improved version of Louvain
- **Girvan-Newman Algorithm**: Edge betweenness-based hierarchical method

#### 3. Community Evaluation (`evaluate_communities.py`)
- Calculate modularity for each detected community structure
- Compute Normalized Mutual Information (NMI) between algorithm results
- Compute Adjusted Rand Index (ARI) between algorithm results
- Generate comparison heatmaps

#### 4. Visualization (`visualize_communities.py`)
- Create network visualizations with community coloring
- Generate separate visualizations for individual communities
- Export results in multiple formats (PNG, pickle, text)

### Results Structure
```
NA_First_Assignment_Code/
├── community_results/           # Community detection outputs
│   ├── louvain_communities.pkl/txt
│   ├── leiden_communities.pkl/txt
│   ├── girvan_newman_communities.pkl/txt
│   └── execution_times.txt
├── community_visualizations/    # Network visualizations
│   ├── louvain_communities.png
│   ├── leiden_communities.png
│   ├── girvan_newman_communities.png
│   └── separate_community_visualizations/
├── evaluation_results/          # Comparison metrics
│   ├── community_evaluation.txt
│   ├── nmi_matrix.png
│   └── ari_matrix.png
└── plots/                       # Degree distribution plots
    ├── degree_distribution.png
    └── degree_distribution_loglog.png
```

### Technologies Used
- NetworkX: Graph analysis and algorithms
- Python-Louvain: Louvain community detection
- Leidenalg: Leiden community detection
- Matplotlib: Visualizations
- SciPy: Matrix operations and file I/O

---

## Assignment 2: Gossip Protocol and Message Propagation

### Overview
This assignment simulates information propagation through the Bio-Diseasome network using a gossip protocol, with the added complexity of malicious nodes that corrupt messages.

### Key Components

#### 1. Network Simulator (`network_simulator.py`)
- Implements gossip protocol for message propagation
- Supports configurable parameters:
  - Initial gossipers (nodes that start with the correct message)
  - Malicious nodes (nodes that tamper with messages)
  - Acceptance threshold (cosine similarity threshold for accepting messages)
- Message tampering strategies (default: replace random word with random number)
- Tracks message history and propagation over time

#### 2. Data Analyzer (`data_analyzer.py`)
- Analyzes message spread patterns over time
- Calculates message corruption statistics
- Computes cosine similarity between messages using TF-IDF vectorization
- Generates similarity matrices

#### 3. Visualizer (`visualizer.py`)
- Network graph visualization with node coloring:
  - Initial gossipers
  - Malicious nodes
  - Informed/uninformed nodes
- Heatmaps of message similarity
- Bar charts of message distribution

#### 4. Main Experiment Runner (`main.py`)
Conducts six different experiments:
1. **Default Parameters**: 2 gossipers, 6 malicious nodes, threshold 0.5
2. **More Gossipers**: 5 gossipers, 6 malicious nodes, threshold 0.5
3. **More Malicious Nodes**: 2 gossipers, 10 malicious nodes, threshold 0.5
4. **Lower Threshold**: 2 gossipers, 6 malicious nodes, threshold 0.2
5. **Higher Threshold**: 2 gossipers, 6 malicious nodes, threshold 0.8
6. **Targeted Malicious Nodes**: 2 gossipers, 6 high-degree malicious nodes, threshold 0.5
7. **Extreme Parameters**: 150 gossipers, 60 malicious nodes, threshold 0.2

### Key Findings
- Message propagation heavily depends on the acceptance threshold
- Strategic placement of malicious nodes (high-degree nodes) increases corruption impact
- Higher thresholds reduce corruption but also slow propagation
- Number of initial gossipers affects message spread speed

### Results Structure
```
NA_Second_Assignment_Code/
├── results/
│   ├── default_parameters_network_graph.png
│   ├── default_parameters_heatmap.png
│   ├── default_parameters_bar_chart.png
│   └── [similar files for other experiments]
```

### Technologies Used
- NetworkX: Graph operations
- Scikit-learn: TF-IDF vectorization and cosine similarity
- Matplotlib: Visualizations
- SciPy: Matrix Market file reading
- NumPy: Numerical operations

---

## Assignment 3: Network Robustness and Fortification

### Overview
This assignment analyzes the robustness of the Bio-Diseasome network under various attack strategies and explores fortification methods to improve resilience.

### Key Components

#### Part 1: Graph Loading (`load_graph.py`)
- Utility functions for loading the Bio-Diseasome network from .mtx format

#### Part 2: Robustness Analysis (`part2_analysis.py`)
Simulates four types of network attacks:
1. **Random Attack**: Remove nodes randomly
2. **Highest Degree Attack**: Remove nodes with highest degree first (targeted attack)
3. **Highest PageRank Attack**: Remove nodes with highest PageRank first
4. **Highest Betweenness Attack**: Remove nodes with highest betweenness centrality first

**Metric**: Giant component size (g(n)) as a function of nodes removed

#### Part 3: Network Fortification (`part3_analysis.py`)
Tests multiple edge-addition strategies to improve network robustness:
1. **High Degree Neighbors Strategy**: Connect neighbors of high-degree nodes
2. **Random Edge Addition**: Add edges randomly
3. **Bridge High-Degree Nodes**: Connect high-degree nodes directly
4. **Low-Degree Node Enhancement**: Connect low-degree nodes to increase overall connectivity

**Analysis**:
- Calculates first and second moments of degree distribution
- Computes critical threshold (fc): fc = 1 - (k) / (k²)
- Where (k) is average degree and (k²) is second moment
- Lower fc indicates better robustness

### Key Findings
- Network is most vulnerable to targeted attacks on high-degree nodes
- Random attacks have minimal impact on network connectivity
- Betweenness-based attacks effectively fragment the network
- Strategic edge addition (connecting high-degree neighbors) significantly improves robustness
- The critical threshold fc can predict network vulnerability

### Results Structure
```
NA_Third_Assignment_Code/
├── part2_robustness_plot.png              # Attack simulation results
├── part3_fc_comparison_new_strategies.png # Fortification strategy comparison
└── part3_results_table_new_strategies.txt # Numerical results
```

### Technologies Used
- NetworkX: Graph operations and centrality measures
- Matplotlib: Robustness plots
- NumPy: Statistical calculations
- SciPy: Matrix operations
- Tabulate: Results table formatting

---

## Dependencies

### Common Requirements
```
networkx
matplotlib
numpy
scipy
```

### Assignment-Specific Requirements
```
# Assignment 1
python-louvain
leidenalg
igraph

# Assignment 2
scikit-learn

# Assignment 3
tabulate
```

## Installation

```bash
# Clone the repository
git clone [repository-url]

# Navigate to specific assignment
cd NA_First_Assignment/NA_First_Assignment_Code

# Install dependencies
pip install -r requirements.txt  # if available
# or install manually:
pip install networkx matplotlib numpy scipy python-louvain leidenalg scikit-learn tabulate
```

## Running the Assignments

### Assignment 1: Community Detection
```bash
cd NA_First_Assignment/NA_First_Assignment_Code

# Step 1: Analyze graph properties
python analyze_graph.py

# Step 2: Detect communities
python community_detection_part1.py
python community_detection_part2.py

# Step 3: Evaluate communities
python evaluate_communities.py

# Step 4: Visualize results
python visualize_communities.py
```

### Assignment 2: Gossip Protocol Simulation
```bash
cd NA_Second_Assignment/NA_Second_Assignment_Code

# Run all experiments
python main.py
```

### Assignment 3: Robustness Analysis
```bash
cd NA_Third_Assignment/NA_Third_Assignment_Code

# Part 2: Robustness under attacks
python part2_analysis.py

# Part 3: Fortification strategies
python part3_analysis.py
```

## Reports

Each assignment includes a detailed report (Microsoft Word format):
- `NA_First_Assignment_Report.docx`
- `Report of Assignment 2 Netwroking Analysis.docx`
- `Report of Assignment 3 Netwroking Analysis u.docx`

These reports contain:
- Detailed methodology
- Results and visualizations
- Interpretation and analysis
- Conclusions and insights

## Key Insights from All Assignments

### Disease Network Structure
- The Bio-Diseasome network exhibits small-world properties with high clustering
- Hub diseases with many genetic associations play crucial roles in network connectivity
- Disease communities reveal functional groupings based on shared genetic mechanisms

### Information Propagation
- Message integrity is challenging to maintain in networks with malicious actors
- Strategic placement of malicious nodes significantly impacts information reliability
- Threshold-based filtering can help but reduces propagation efficiency

### Network Resilience
- Biological networks are resilient to random failures but vulnerable to targeted attacks
- Removing hub nodes drastically fragments the network
- Strategic fortification (adding edges between high-degree neighbors) improves robustness
- Understanding network vulnerability is crucial for disease prevention strategies

## Academic Context

**Course**: Network Analysis
**Institution**: University of Genova
**Academic Year**: 1st Year, 2nd Semester
**Date**: January 2025

## License

These assignments are submitted as academic work. Please respect academic integrity policies if referencing this work.

## Acknowledgments

- Bio-Diseasome dataset from Goh et al., PNAS, 2007
- NetworkX and associated libraries for network analysis tools
- Course instructors and teaching assistants

---

*For questions or issues, please refer to the individual assignment reports or contact the course instructors.*
