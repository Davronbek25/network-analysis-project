import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import time
import os
import pickle
import igraph as ig
import leidenalg as la
from collections import defaultdict

# Create output directory for results if it doesn't exist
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
G_nx = nx.Graph()

# Add nodes
for i in range(1, num_rows + 1):
    G_nx.add_node(i)

# Add edges from the data
for i in range(2, len(lines)):
    line = lines[i].strip()
    if line:
        parts = line.split()
        if len(parts) >= 2:
            source = int(parts[0])
            target = int(parts[1])
            G_nx.add_edge(source, target)

load_time = time.time() - start_time
print(f"Graph loaded in {load_time:.2f} seconds")

# Basic properties
num_nodes = G_nx.number_of_nodes()
num_edges = G_nx.number_of_edges()
print(f"Number of nodes: {num_nodes}")
print(f"Number of edges: {num_edges}")

# Check if graph is connected
is_connected = nx.is_connected(G_nx)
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

# Convert NetworkX graph to igraph for Leiden algorithm
print("\n=== Converting NetworkX graph to igraph for Leiden algorithm ===")
# Create a mapping of node names to indices
node_to_idx = {node: i for i, node in enumerate(G_nx.nodes())}
idx_to_node = {i: node for node, i in node_to_idx.items()}

# Create igraph object
G_ig = ig.Graph()
G_ig.add_vertices(len(node_to_idx))
G_ig.add_edges([(node_to_idx[u], node_to_idx[v]) for u, v in G_nx.edges()])

# 3. Leiden Algorithm
print("\n=== Running Leiden Algorithm ===")
start_time = time.time()

# Run Leiden algorithm with default parameters
leiden_partition = la.find_partition(G_ig, la.ModularityVertexPartition)
leiden_time = time.time() - start_time
print(f"Leiden algorithm completed in {leiden_time:.2f} seconds")

# Convert igraph partition to node -> community mapping
leiden_communities = {}
for i, community_id in enumerate(leiden_partition.membership):
    node = idx_to_node[i]
    leiden_communities[node] = community_id

# Count communities
leiden_community_groups = defaultdict(list)
for node, community_id in leiden_communities.items():
    leiden_community_groups[community_id].append(node)

print(f"Leiden found {len(leiden_community_groups)} communities")
community_sizes = [len(nodes) for nodes in leiden_community_groups.values()]
print(f"Community size statistics: min={min(community_sizes)}, max={max(community_sizes)}, avg={np.mean(community_sizes):.2f}")

# Save Leiden results
save_communities(leiden_communities, "leiden")

# Load execution times from previous run
try:
    with open("community_results/execution_times.txt", "r") as f:
        previous_times = f.read()
except FileNotFoundError:
    previous_times = "Community Detection Algorithm Execution Times\n" + "="*40 + "\n\n"

# Update execution times
with open("community_results/execution_times.txt", "w") as f:
    f.write(previous_times)
    f.write(f"Leiden Algorithm: {leiden_time:.2f} seconds\n")
    
print("\nLeiden community detection completed. Results saved in 'community_results' directory.")
