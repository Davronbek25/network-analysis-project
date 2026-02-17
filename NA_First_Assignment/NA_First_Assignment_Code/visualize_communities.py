import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import time
import os
import pickle
import matplotlib.colors as mcolors
import random
from collections import defaultdict

# Create output directory for visualizations
os.makedirs("community_visualizations", exist_ok=True)
# Create the subdirectory inside the parent directory
os.makedirs("community_visualizations/separate_community_visualizations", exist_ok=True)
# Create the subdirectory inside the parent directory
os.makedirs("community_visualizations/separate_community_visualizations/louvain", exist_ok=True)
# Create the subdirectory inside the parent directory
os.makedirs("community_visualizations/separate_community_visualizations/girvan_newman", exist_ok=True)
# Create the subdirectory inside the parent directory
os.makedirs("community_visualizations/separate_community_visualizations/leiden", exist_ok=True)

print("Loading graph and community detection results...")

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

# Function to generate distinct colors for communities
def generate_colors(num_communities):
    """Generate a list of distinct colors for visualization"""
    # Use a combination of built-in color maps and random colors if needed
    base_colors = list(mcolors.TABLEAU_COLORS.values())
    
    if num_communities <= len(base_colors):
        return base_colors[:num_communities]
    
    # If we need more colors, add some random ones
    colors = base_colors.copy()
    while len(colors) < num_communities:
        # Generate random colors that are distinct from existing ones
        r, g, b = random.random(), random.random(), random.random()
        colors.append((r, g, b))
    
    return colors

# Function to visualize communities
def visualize_communities(G, communities, algorithm_name):
    """
    Visualize graph with communities colored differently
    """
    plt.figure(figsize=(12, 10))
    
    # Convert communities to the right format if needed
    if isinstance(communities, dict):
        # Node -> community format
        node_to_community = communities
        
        # Get unique communities
        unique_communities = set(node_to_community.values())
        num_communities = len(unique_communities)
        
        # Generate colors
        colors = generate_colors(num_communities)
        color_map = {comm: colors[i % len(colors)] for i, comm in enumerate(unique_communities)}
        
        # Assign node colors
        node_colors = [color_map[node_to_community[node]] if node in node_to_community else (0.7, 0.7, 0.7) for node in G.nodes()]
    
    elif isinstance(communities, list):
        # List of communities format
        num_communities = len(communities)
        
        # Generate colors
        colors = generate_colors(num_communities)
        
        # Create a mapping from node to community
        node_to_community = {}
        for i, community in enumerate(communities):
            for node in community:
                node_to_community[node] = i
        
        # Assign node colors
        node_colors = [colors[node_to_community[node]] if node in node_to_community else (0.7, 0.7, 0.7) for node in G.nodes()]
    
    # Draw the graph
    pos = nx.spring_layout(G, seed=42)  # Use consistent layout
    nx.draw_networkx_nodes(G, pos, node_size=50, node_color=node_colors, alpha=0.8)
    nx.draw_networkx_edges(G, pos, alpha=0.2)
    
    # Add title and legend
    plt.title(f"Communities detected by {algorithm_name} algorithm in Bio-Diseasome Network")
    
    # Create a custom legend
    if isinstance(communities, dict):
        community_sizes = defaultdict(int)
        for node, comm in node_to_community.items():
            community_sizes[comm] += 1
        
        # Sort communities by size
        sorted_communities = sorted(community_sizes.items(), key=lambda x: x[1], reverse=True)
        
        # Add legend for top communities (to avoid overcrowding)
        legend_patches = []
        for i, (comm, size) in enumerate(sorted_communities):
            if i >= 10:  # Limit to top 10 communities
                break
            legend_patches.append(plt.Line2D([0], [0], marker='o', color='w', 
                                            markerfacecolor=color_map[comm], markersize=10, 
                                            label=f'Community {comm} ({size} diseases)'))
        
        if len(sorted_communities) > 10:
            legend_patches.append(plt.Line2D([0], [0], marker='o', color='w', 
                                            markerfacecolor='gray', markersize=10, 
                                            label=f'Other communities'))
    
    elif isinstance(communities, list):
        # Add legend for communities
        legend_patches = []
        for i, community in enumerate(communities):
            if i >= 10:  # Limit to top 10 communities
                break
            legend_patches.append(plt.Line2D([0], [0], marker='o', color='w', 
                                            markerfacecolor=colors[i], markersize=10, 
                                            label=f'Community {i} ({len(community)} diseases)'))
        
        if len(communities) > 10:
            legend_patches.append(plt.Line2D([0], [0], marker='o', color='w', 
                                            markerfacecolor='gray', markersize=10, 
                                            label=f'Other communities'))
    
    plt.legend(handles=legend_patches, loc='upper right', bbox_to_anchor=(1.1, 1))
    plt.axis('off')
    plt.tight_layout()
    
    # Save the figure
    plt.savefig(f"community_visualizations/{algorithm_name}_communities.png", dpi=300, bbox_inches='tight')
    print(f"Visualization saved as 'community_visualizations/{algorithm_name}_communities.png'")

    def visualize_communities_separately(G, communities, algorithm_name, colors):
        """Visualize each community as a separate graph and save the plots."""
        if isinstance(communities, dict):
            community_to_node = defaultdict(list)
            for node, community in communities.items():
                community_to_node[community].append(node)

            # Sort the dictionary by keys to ensure consistent order
            sorted_communities = sorted(community_to_node.items(), key=lambda x: x[0])

            # Extract the node lists in sorted order
            communities = [nodes for _, nodes in sorted_communities]
        for i, community in enumerate(communities):
            # Extract the subgraph for the current community
            subgraph = G.subgraph(community)

            # Create a new figure for the community
            plt.figure(figsize=(12, 10))

            # Generate positions for the nodes in the subgraph
            pos = nx.spring_layout(subgraph)

            # Check the number of nodes in the subgraph
            if subgraph.number_of_nodes() > 100:
                # Disable labels and bounding box for large graphs
                with_labels = False
                font_size = None
                bbox = None
            else:
                # Enable labels and bounding box for smaller graphs
                with_labels = True
                font_size = 10
                bbox = dict(facecolor="white", edgecolor="black", boxstyle="round,pad=0.1")

            # Draw the subgraph
            nx.draw(
                subgraph,
                pos,
                with_labels=with_labels,
                font_size=font_size,
                bbox=bbox,
                node_size=20,
                node_color=colors[i % len(colors)],
                alpha=0.8
            )

            # Add a title for the community
            plt.title(f"{algorithm_name.capitalize()} - Community {i} ({len(community)} nodes)")

            # Save the figure
            plt.savefig(
                f"community_visualizations/separate_community_visualizations/{algorithm_name}/community_{i}.png",
                dpi=300, bbox_inches='tight')
            plt.close()  # Close the figure to free memory

            print(
                f"Saved visualization for {algorithm_name} - Community {i} as 'community_visualizations/{algorithm_name}_community_{i}.png'")

    # Visualize communities for each algorithm
    visualize_communities_separately(G, communities, algorithm_name, node_colors)


# Visualize communities for each algorithm
if louvain_communities:
    print("\nVisualizing Louvain communities...")
    visualize_communities(G, louvain_communities, "louvain")

if girvan_newman_communities:
    print("\nVisualizing Girvan-Newman communities...")
    visualize_communities(G, girvan_newman_communities, "girvan_newman")

if leiden_communities:
    print("\nVisualizing Leiden communities...")
    visualize_communities(G, leiden_communities, "leiden")

print("\nCommunity visualizations completed.")
