import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import time
import os
import pickle
from collections import defaultdict
from sklearn.metrics import normalized_mutual_info_score, adjusted_rand_score

# Create output directory for results if it doesn't exist
os.makedirs("community_results", exist_ok=True)
os.makedirs("evaluation_results", exist_ok=True)

print("Loading community detection results...")

# Function to load communities from pickle files
def load_communities(algorithm_name):
    with open(f"community_results/{algorithm_name}_communities.pkl", "rb") as f:
        return pickle.load(f)

# Load results from each algorithm
try:
    louvain_communities = load_communities("louvain")
    print("Loaded Louvain communities")
except FileNotFoundError:
    print("Louvain communities file not found")
    louvain_communities = None

try:
    girvan_newman_communities = load_communities("girvan_newman")
    print("Loaded Girvan-Newman communities")
except FileNotFoundError:
    print("Girvan-Newman communities file not found")
    girvan_newman_communities = None

try:
    leiden_communities = load_communities("leiden")
    print("Loaded Leiden communities")
except FileNotFoundError:
    print("Leiden communities file not found")
    leiden_communities = None

# Function to convert community format for evaluation
def prepare_community_labels(communities, all_nodes=None):
    """
    Convert community data to node labels for evaluation metrics
    """
    if isinstance(communities, dict):
        # Already in node -> community format
        return communities
    elif isinstance(communities, list):
        # Convert list of communities to node -> community format
        node_to_community = {}
        for i, community in enumerate(communities):
            for node in community:
                node_to_community[node] = i
        return node_to_community
    else:
        raise ValueError("Unsupported community format")

# Get all nodes from any available community detection result
all_nodes = set()
if louvain_communities:
    all_nodes.update(louvain_communities.keys())
elif leiden_communities:
    all_nodes.update(leiden_communities.keys())
elif girvan_newman_communities:
    for community in girvan_newman_communities:
        all_nodes.update(community)

all_nodes = list(all_nodes)
print(f"Total nodes for evaluation: {len(all_nodes)}")

# Prepare community labels for each algorithm
algorithm_labels = {}
if louvain_communities:
    algorithm_labels["Louvain"] = prepare_community_labels(louvain_communities, all_nodes)
if girvan_newman_communities:
    algorithm_labels["Girvan-Newman"] = prepare_community_labels(girvan_newman_communities, all_nodes)
if leiden_communities:
    algorithm_labels["Leiden"] = prepare_community_labels(leiden_communities, all_nodes)

# Calculate NMI and ARI between all pairs of algorithms
print("\nCalculating evaluation metrics...")
algorithms = list(algorithm_labels.keys())
n_algorithms = len(algorithms)

nmi_matrix = np.zeros((n_algorithms, n_algorithms))
ari_matrix = np.zeros((n_algorithms, n_algorithms))

for i in range(n_algorithms):
    for j in range(n_algorithms):
        alg1 = algorithms[i]
        alg2 = algorithms[j]
        
        # Get labels for common nodes
        common_nodes = set(algorithm_labels[alg1].keys()) & set(algorithm_labels[alg2].keys())
        labels1 = [algorithm_labels[alg1][node] for node in common_nodes]
        labels2 = [algorithm_labels[alg2][node] for node in common_nodes]
        
        # Calculate metrics
        nmi = normalized_mutual_info_score(labels1, labels2)
        ari = adjusted_rand_score(labels1, labels2)
        
        nmi_matrix[i, j] = nmi
        ari_matrix[i, j] = ari
        
        print(f"{alg1} vs {alg2}: NMI = {nmi:.4f}, ARI = {ari:.4f}")

# Save results to file
with open("evaluation_results/community_evaluation.txt", "w") as f:
    f.write("Community Detection Evaluation Results for Bio-Diseasome Network\n")
    f.write("="*60 + "\n\n")
    
    f.write("Normalized Mutual Information (NMI) Results:\n")
    f.write("-"*40 + "\n")
    f.write("NMI measures how much information is shared between two community partitions.\n")
    f.write("Values range from 0 (no mutual information) to 1 (perfect correlation).\n\n")
    
    f.write("NMI Matrix:\n")
    f.write("\t" + "\t".join(algorithms) + "\n")
    for i, alg in enumerate(algorithms):
        f.write(f"{alg}\t" + "\t".join([f"{nmi_matrix[i, j]:.4f}" for j in range(n_algorithms)]) + "\n")
    
    f.write("\n\nAdjusted Rand Index (ARI) Results:\n")
    f.write("-"*40 + "\n")
    f.write("ARI measures the similarity between two partitions, adjusted for chance.\n")
    f.write("Values range from -1 to 1, where 1 indicates perfect agreement, 0 is random chance, and negative values indicate disagreement.\n\n")
    
    f.write("ARI Matrix:\n")
    f.write("\t" + "\t".join(algorithms) + "\n")
    for i, alg in enumerate(algorithms):
        f.write(f"{alg}\t" + "\t".join([f"{ari_matrix[i, j]:.4f}" for j in range(n_algorithms)]) + "\n")
    
    # Interpretation
    f.write("\n\nInterpretation:\n")
    f.write("="*40 + "\n\n")
    
    # Find highest and lowest NMI pairs
    if n_algorithms > 1:
        nmi_pairs = []
        ari_pairs = []
        for i in range(n_algorithms):
            for j in range(i+1, n_algorithms):
                nmi_pairs.append((algorithms[i], algorithms[j], nmi_matrix[i, j]))
                ari_pairs.append((algorithms[i], algorithms[j], ari_matrix[i, j]))
        
        highest_nmi = max(nmi_pairs, key=lambda x: x[2])
        lowest_nmi = min(nmi_pairs, key=lambda x: x[2])
        highest_ari = max(ari_pairs, key=lambda x: x[2])
        lowest_ari = min(ari_pairs, key=lambda x: x[2])
        
        f.write(f"The highest NMI value of {highest_nmi[2]:.4f} is between {highest_nmi[0]} and {highest_nmi[1]}, ")
        f.write(f"indicating these algorithms produce the most similar community structures in the bio-diseasome network.\n\n")
        
        f.write(f"The lowest NMI value of {lowest_nmi[2]:.4f} is between {lowest_nmi[0]} and {lowest_nmi[1]}, ")
        f.write(f"suggesting these algorithms have the most different approaches to identifying disease communities.\n\n")
        
        f.write(f"The highest ARI value of {highest_ari[2]:.4f} is between {highest_ari[0]} and {highest_ari[1]}, ")
        f.write(f"confirming strong agreement in how diseases are grouped based on their genetic associations.\n\n")
        
        f.write(f"The lowest ARI value of {lowest_ari[2]:.4f} is between {lowest_ari[0]} and {lowest_ari[1]}, ")
        f.write(f"indicating less agreement in disease grouping.\n\n")
        
        # Overall consistency
        avg_nmi = np.mean([p[2] for p in nmi_pairs])
        avg_ari = np.mean([p[2] for p in ari_pairs])
        
        f.write(f"The average NMI across all algorithm pairs is {avg_nmi:.4f}, ")
        if avg_nmi > 0.7:
            f.write("suggesting high overall consistency in community detection across the bio-diseasome network.\n\n")
        elif avg_nmi > 0.4:
            f.write("indicating moderate consistency in community detection across the bio-diseasome network.\n\n")
        else:
            f.write("showing low consistency in community detection across algorithms for the bio-diseasome network.\n\n")
        
        f.write(f"The average ARI across all algorithm pairs is {avg_ari:.4f}, ")
        if avg_ari > 0.7:
            f.write("confirming high agreement in disease grouping across algorithms.\n\n")
        elif avg_ari > 0.4:
            f.write("suggesting moderate agreement in disease grouping.\n\n")
        else:
            f.write("indicating significant differences in how algorithms group diseases based on genetic associations.\n\n")
    
    # Conclusion
    f.write("Conclusion:\n")
    if n_algorithms > 1:
        if avg_nmi > 0.7 and avg_ari > 0.7:
            f.write("The high consistency across algorithms suggests that the community structure in the bio-diseasome network is well-defined and robust, indicating clear genetic relationships between disease groups.\n")
        elif avg_nmi > 0.4 and avg_ari > 0.4:
            f.write("The moderate consistency across algorithms suggests that while there is some agreement on community structure in the bio-diseasome network, there are also algorithm-specific differences in how disease communities are detected.\n")
        else:
            f.write("The low consistency across algorithms suggests that the community structure in the bio-diseasome network is not clearly defined, and different algorithms identify substantially different patterns of disease relationships.\n")
    else:
        f.write("Only one algorithm was available for evaluation, so consistency metrics could not be calculated.\n")

print("\nEvaluation completed. Results saved in 'evaluation_results/community_evaluation.txt'")

# Create visualizations of the matrices
plt.figure(figsize=(10, 8))
plt.imshow(nmi_matrix, cmap='viridis', interpolation='nearest')
plt.colorbar(label='NMI Score')
plt.title('Normalized Mutual Information Between Algorithms\nBio-Diseasome Network')
plt.xticks(range(n_algorithms), algorithms, rotation=45)
plt.yticks(range(n_algorithms), algorithms)
for i in range(n_algorithms):
    for j in range(n_algorithms):
        plt.text(j, i, f"{nmi_matrix[i, j]:.2f}", ha="center", va="center", color="white" if nmi_matrix[i, j] < 0.7 else "black")
plt.tight_layout()
plt.savefig("evaluation_results/nmi_matrix.png", dpi=300)

plt.figure(figsize=(10, 8))
plt.imshow(ari_matrix, cmap='viridis', interpolation='nearest')
plt.colorbar(label='ARI Score')
plt.title('Adjusted Rand Index Between Algorithms\nBio-Diseasome Network')
plt.xticks(range(n_algorithms), algorithms, rotation=45)
plt.yticks(range(n_algorithms), algorithms)
for i in range(n_algorithms):
    for j in range(n_algorithms):
        plt.text(j, i, f"{ari_matrix[i, j]:.2f}", ha="center", va="center", color="white" if ari_matrix[i, j] < 0.7 else "black")
plt.tight_layout()
plt.savefig("evaluation_results/ari_matrix.png", dpi=300)

print("Evaluation visualizations saved in 'evaluation_results' directory")
