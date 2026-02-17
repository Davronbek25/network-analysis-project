import networkx as nx
import matplotlib.pyplot as plt
from scipy.io import mmread
import random
import numpy as np
from tabulate import tabulate

def giant_component_size(graph):
    if not graph.nodes():
        return 0
    return len(max(nx.connected_components(graph), key=len))

def calculate_moments_and_fc(graph):
    degrees = [d for n, d in graph.degree()]
    if not degrees:
        return 0, 0, 0
    first_moment = np.mean(degrees)
    second_moment = np.mean([d**2 for d in degrees])
    if second_moment == 0:
        return first_moment, second_moment, 0
    fc = 1 - (first_moment / second_moment)
    return first_moment, second_moment, fc

def add_edges_strategy_high_degree_neighbors(graph, num_edges_to_add=50):
    modified_graph = graph.copy()
    nodes_by_degree = sorted(modified_graph.degree(), key=lambda x: x[1], reverse=True)
    
    edges_added = 0
    for node, _ in nodes_by_degree:
        if edges_added >= num_edges_to_add:
            break
        
        neighbors = list(modified_graph.neighbors(node))
        if len(neighbors) < 2:
            continue
            
        random.shuffle(neighbors)
        for i in range(len(neighbors)):
            for j in range(i + 1, len(neighbors)):
                if edges_added >= num_edges_to_add:
                    break
                n1, n2 = neighbors[i], neighbors[j]
                if not modified_graph.has_edge(n1, n2):
                    modified_graph.add_edge(n1, n2)
                    edges_added += 1
            if edges_added >= num_edges_to_add:
                break
    return modified_graph

def add_edges_strategy_random(graph, num_edges_to_add=50):
    modified_graph = graph.copy()
    nodes = list(modified_graph.nodes())
    edges_added = 0
    while edges_added < num_edges_to_add:
        u, v = random.sample(nodes, 2)
        if not modified_graph.has_edge(u, v) and u != v:
            modified_graph.add_edge(u, v)
            edges_added += 1
    return modified_graph

def add_edges_strategy_high_betweenness(graph, num_edges_to_add=50):
    modified_graph = graph.copy()
    nodes = list(modified_graph.nodes())
    betweenness = nx.betweenness_centrality(modified_graph)
    nodes_by_betweenness = sorted(nodes, key=lambda x: betweenness[x], reverse=True)
    
    edges_added = 0
    while edges_added < num_edges_to_add:
        # Pick a random node
        u = random.choice(nodes)
        # Pick a node with high betweenness centrality (e.g., from top 10%)
        v = random.choice(nodes_by_betweenness[:int(len(nodes_by_betweenness)*0.1) + 1])
        
        if not modified_graph.has_edge(u, v) and u != v:
            modified_graph.add_edge(u, v)
            edges_added += 1
    return modified_graph

# Load the graph
mtx_matrix = mmread("./bio-diseasome.mtx")
G = nx.from_scipy_sparse_array(mtx_matrix)

# Ensure we are working with the giant component if the graph is not connected
if not nx.is_connected(G):
    largest_cc = max(nx.connected_components(G), key=len)
    G_gc = G.subgraph(largest_cc).copy()
else:
    G_gc = G

num_edges_to_add = int(G_gc.number_of_edges() * 0.05) # Add 5% of existing edges

results = {}

# Original Graph Analysis
first_moment_orig, second_moment_orig, fc_orig = calculate_moments_and_fc(G_gc)
results["Original"] = {
    "nodes": G_gc.number_of_nodes(),
    "edges": G_gc.number_of_edges(),
    "1st_moment": first_moment_orig,
    "2nd_moment": second_moment_orig,
    "fc": fc_orig
}

# Strategy 1: High Degree Neighbors
G_enhanced_hdn = add_edges_strategy_high_degree_neighbors(G_gc, num_edges_to_add=num_edges_to_add)
first_moment_hdn, second_moment_hdn, fc_hdn = calculate_moments_and_fc(G_enhanced_hdn)
results["High Degree Neighbors"] = {
    "nodes": G_enhanced_hdn.number_of_nodes(),
    "edges": G_enhanced_hdn.number_of_edges(),
    "1st_moment": first_moment_hdn,
    "2nd_moment": second_moment_hdn,
    "fc": fc_hdn
}

# Strategy 2: Random Edge Addition
G_enhanced_random = add_edges_strategy_random(G_gc, num_edges_to_add=num_edges_to_add)
first_moment_random, second_moment_random, fc_random = calculate_moments_and_fc(G_enhanced_random)
results["Random Edge Addition"] = {
    "nodes": G_enhanced_random.number_of_nodes(),
    "edges": G_enhanced_random.number_of_edges(),
    "1st_moment": first_moment_random,
    "2nd_moment": second_moment_random,
    "fc": fc_random
}

# Strategy 3: High Betweenness Centrality
G_enhanced_hbc = add_edges_strategy_high_betweenness(G_gc, num_edges_to_add=num_edges_to_add)
first_moment_hbc, second_moment_hbc, fc_hbc = calculate_moments_and_fc(G_enhanced_hbc)
results["High Betweenness Centrality"] = {
    "nodes": G_enhanced_hbc.number_of_nodes(),
    "edges": G_enhanced_hbc.number_of_edges(),
    "1st_moment": first_moment_hbc,
    "2nd_moment": second_moment_hbc,
    "fc": fc_hbc
}

# Prepare data for table
table_data = []
for name, data in results.items():
    table_data.append([
        name,
        data["nodes"],
        data["edges"],
        f"{data['1st_moment']:.5f}",
        f"{data['2nd_moment']:.5f}",
        f"{data['fc']:.5f}"
    ])

headers = ["Graph", "Nodes", "Edges", "1st Moment", "2nd Moment", "fc"]

# Print table to a file
with open("part3_results_table_new_strategies.txt", "w") as f:
    f.write(tabulate(table_data, headers=headers, tablefmt="grid"))

# Plotting fc comparison
labels = list(results.keys())
fc_values = [data["fc"] for data in results.values()]

plt.figure(figsize=(12, 7))
plt.bar(labels, fc_values, color=["skyblue", "lightcoral", "lightgreen", "gold"])
plt.ylabel("Critical Threshold (fc)")
plt.title("Comparison of Critical Threshold (fc) - Original vs. Enhanced Graphs")
plt.ylim(0, 1) # fc is between 0 and 1
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.savefig("part3_fc_comparison_new_strategies.png")
plt.show()


