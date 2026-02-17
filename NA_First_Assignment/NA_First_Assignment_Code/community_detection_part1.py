import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import time
import os
import pickle
import community as community_louvain
from collections import defaultdict

# Create output directory for results
os.makedirs("community_results", exist_ok=True)

# Load the graph from Matrix Market file
print("Loading graph from Matrix Market file...")
start_time = time.time()

# Read the Matrix Market file manually
with open("bio-diseasome.mtx", "r") as f:
    lines = f.readlines()

# Parse header
header = lines[0].strip()
print(f"File header: {header}")

# Parse dimensions
dimensions = lines[1].strip().split()
num_rows = int(dimensions[0])
num_cols = int(dimensions[1])
num_entries = int(dimensions[2])
print(f"Matrix dimensions: {num_rows} x {num_cols} with {num_entries} non-zero entries")

# Create empty graph
G = nx.Graph()

# Add nodes
for i in range(1, num_rows + 1):
    G.add_node(i)

# Add edges from the data
for i in range(2, len(lines)):
    line = lines[i].strip()
    if line:
        parts = line.split()
        if len(parts) >= 2:
            source = int(parts[0])
            target = int(parts[1])
            G.add_edge(source, target)

load_time = time.time() - start_time
print(f"Graph loaded in {load_time:.2f} seconds")

# Basic properties
num_nodes = G.number_of_nodes()
num_edges = G.number_of_edges()
print(f"Number of nodes: {num_nodes}")
print(f"Number of edges: {num_edges}")

# Check if graph is connected
is_connected = nx.is_connected(G)
print(f"Is the graph connected? {is_connected}")

# Function to save communities to file
def save_communities(communities, algorithm_name):
    # Save as pickle for later use
    with open(f"community_results/{algorithm_name}_communities.pkl", "wb") as f:
        pickle.dump(communities, f)
    
    # Save as text for human readability
    with open(f"community_results/{algorithm_name}_communities.txt", "w") as f:
        f.write(f"{algorithm_name} Community Detection Results\n")
        f.write("="*40 + "\n\n")
        
        if isinstance(communities, dict):
            # For algorithms that return node -> community mapping
            community_to_nodes = defaultdict(list)
            for node, community_id in communities.items():
                community_to_nodes[community_id].append(node)
            
            f.write(f"Number of communities: {len(community_to_nodes)}\n\n")
            
            for community_id, nodes in sorted(community_to_nodes.items()):
                f.write(f"Community {community_id}: {len(nodes)} nodes\n")
                # Only print first 10 nodes if there are many
                if len(nodes) > 10:
                    f.write(f"  Sample nodes: {', '.join(str(n) for n in sorted(nodes)[:10])}...\n")
                else:
                    f.write(f"  Nodes: {', '.join(str(n) for n in sorted(nodes))}\n")
        else:
            # For algorithms that return list of communities
            f.write(f"Number of communities: {len(communities)}\n\n")
            
            for i, community in enumerate(communities):
                f.write(f"Community {i}: {len(community)} nodes\n")
                # Only print first 10 nodes if there are many
                if len(community) > 10:
                    f.write(f"  Sample nodes: {', '.join(str(n) for n in sorted(list(community))[:10])}...\n")
                else:
                    f.write(f"  Nodes: {', '.join(str(n) for n in sorted(list(community)))}\n")

# 1. Louvain Algorithm
print("\n=== Running Louvain Algorithm ===")
start_time = time.time()
louvain_partition = community_louvain.best_partition(G)
louvain_time = time.time() - start_time
print(f"Louvain algorithm completed in {louvain_time:.2f} seconds")

# Count communities
louvain_communities = defaultdict(list)
for node, community_id in louvain_partition.items():
    louvain_communities[community_id].append(node)

print(f"Louvain found {len(louvain_communities)} communities")
community_sizes = [len(nodes) for nodes in louvain_communities.values()]
print(f"Community size statistics: min={min(community_sizes)}, max={max(community_sizes)}, avg={np.mean(community_sizes):.2f}")

# Save Louvain results
save_communities(louvain_partition, "louvain")

# 2. Girvan-Newman Algorithm (if feasible)
print("\n=== Checking feasibility of Girvan-Newman Algorithm ===")
# Girvan-Newman can be slow for large graphs, so we'll check the size first
if G.number_of_nodes() <= 1000 and G.number_of_edges() <= 5000:
    print("Graph size is suitable for Girvan-Newman algorithm")
    print("Running Girvan-Newman Algorithm...")
    
    start_time = time.time()
    comp = nx.community.girvan_newman(G)
    
    # We'll take a limited number of iterations to keep runtime reasonable
    gn_communities = []
    for i, communities in enumerate(comp):
        gn_communities = list(communities)
        print(f"Iteration {i+1}: {len(gn_communities)} communities")
        if i >= 5 or len(gn_communities) >= 20:  # Limit iterations
            break
    
    gn_time = time.time() - start_time
    print(f"Girvan-Newman algorithm completed in {gn_time:.2f} seconds")
    
    # Save Girvan-Newman results
    save_communities(gn_communities, "girvan_newman")
else:
    print("Graph is too large for Girvan-Newman algorithm, skipping this method")
    gn_time = "N/A"

# Save execution times
with open("community_results/execution_times.txt", "w") as f:
    f.write("Community Detection Algorithm Execution Times\n")
    f.write("="*40 + "\n\n")
    f.write(f"Louvain Algorithm: {louvain_time:.2f} seconds\n")
    f.write(f"Girvan-Newman Algorithm: {gn_time}\n")
    
print("\nCommunity detection part 1 completed. Results saved in 'community_results' directory.")
