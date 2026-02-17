import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import time
import os
import scipy.io as sio

# Create output directory for plots
os.makedirs("plots", exist_ok=True)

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

# If not connected, get the largest connected component
if not is_connected:
    print("Graph is not connected. Getting largest connected component...")
    largest_cc = max(nx.connected_components(G), key=len)
    G = G.subgraph(largest_cc).copy()
    print(f"Largest connected component has {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")

# Calculate diameter
print("Calculating diameter...")
start_time = time.time()
try:
    diameter = nx.diameter(G)
    print(f"Diameter: {diameter}")
except nx.NetworkXError as e:
    print(f"Error calculating diameter: {e}")
    diameter = "N/A (Graph not connected)"
diameter_time = time.time() - start_time
print(f"Diameter calculated in {diameter_time:.2f} seconds")

# Calculate average clustering coefficient
print("Calculating average clustering coefficient...")
start_time = time.time()
avg_clustering = nx.average_clustering(G)
clustering_time = time.time() - start_time
print(f"Average clustering coefficient: {avg_clustering:.4f}")
print(f"Clustering coefficient calculated in {clustering_time:.2f} seconds")

# Calculate assortativity
print("Calculating degree assortativity...")
start_time = time.time()
assortativity = nx.degree_assortativity_coefficient(G)
assortativity_time = time.time() - start_time
print(f"Degree assortativity coefficient: {assortativity:.4f}")
print(f"Assortativity calculated in {assortativity_time:.2f} seconds")

# Calculate degree distribution
print("Calculating degree distribution...")
degree_sequence = sorted([d for n, d in G.degree()], reverse=True)
degree_count = {}
for d in degree_sequence:
    if d in degree_count:
        degree_count[d] += 1
    else:
        degree_count[d] = 1

# Plot degree distribution
plt.figure(figsize=(10, 6))
plt.bar(degree_count.keys(), degree_count.values(), width=0.80, color="b")
plt.title("Degree Distribution of Bio-Diseasome Network")
plt.ylabel("Count")
plt.xlabel("Degree")
plt.grid(axis='y', alpha=0.75)
plt.savefig("plots/degree_distribution.png", dpi=300, bbox_inches='tight')
print("Degree distribution plot saved as 'plots/degree_distribution.png'")

# Plot degree distribution (log-log)
plt.figure(figsize=(10, 6))
plt.loglog(list(degree_count.keys()), list(degree_count.values()), 'bo-')
plt.title("Degree Distribution of Bio-Diseasome Network (log-log scale)")
plt.ylabel("Count (log)")
plt.xlabel("Degree (log)")
plt.grid(True, which="both", ls="-", alpha=0.75)
plt.savefig("plots/degree_distribution_loglog.png", dpi=300, bbox_inches='tight')
print("Log-log degree distribution plot saved as 'plots/degree_distribution_loglog.png'")

# Domain information
domain_info = """
The Bio-Diseasome network represents the relationships between human diseases and their genetic associations. 
In this network:
- Nodes represent diseases
- Edges connect diseases that share at least one gene or have similar genetic profiles
- The network helps in understanding how different diseases are related at the genetic level
- It can reveal clusters of diseases with similar genetic underpinnings
- This network is valuable for identifying potential new therapeutic targets and understanding disease comorbidities

The bio-diseasome was introduced in a landmark paper "The human disease network" (Goh et al., PNAS, 2007), 
which constructed a network where two diseases are connected if they share at least one gene with mutations 
associated with both diseases. This approach helps identify unexpected relationships between seemingly 
unrelated diseases and provides insights into the genetic basis of human disease.
"""

# Save results to a text file
with open("first_results/graph_characteristics.txt", "w") as f:
    f.write(f"Bio-Diseasome Graph Characteristics Analysis\n")
    f.write(f"=========================================\n\n")
    
    f.write(f"Domain Information:\n")
    f.write(f"-----------------\n")
    f.write(domain_info)
    f.write(f"\n\n")
    
    f.write(f"Basic Metrics:\n")
    f.write(f"-------------\n")
    f.write(f"Number of nodes: {num_nodes}\n")
    f.write(f"Number of edges: {num_edges}\n")
    f.write(f"Is connected: {is_connected}\n")
    if not is_connected:
        f.write(f"Largest connected component: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges\n")
    f.write(f"Diameter: {diameter}\n")
    f.write(f"Average clustering coefficient: {avg_clustering:.4f}\n")
    f.write(f"Degree assortativity coefficient: {assortativity:.4f}\n\n")
    
    f.write(f"Interpretation:\n")
    f.write(f"==============\n\n")
    
    # Interpret diameter
    if diameter != "N/A (Graph not connected)":
        if diameter <= 3:
            f.write(f"The diameter of {diameter} indicates a compact network where diseases are closely related, suggesting strong genetic overlaps across different disease categories.\n")
        elif diameter <= 6:
            f.write(f"The diameter of {diameter} suggests a 'small-world' property, where most diseases can be connected to others through a relatively small number of genetic associations.\n")
        else:
            f.write(f"The diameter of {diameter} indicates a network with longer paths between some diseases, suggesting more distinct genetic profiles between certain disease categories.\n")
    
    # Interpret clustering coefficient
    if avg_clustering > 0.5:
        f.write(f"The high average clustering coefficient of {avg_clustering:.4f} suggests that diseases tend to form tightly knit groups with a high density of shared genetic factors.\n")
    elif avg_clustering > 0.3:
        f.write(f"The moderate average clustering coefficient of {avg_clustering:.4f} indicates some level of local clustering in the network, suggesting groups of diseases with related genetic backgrounds.\n")
    else:
        f.write(f"The low average clustering coefficient of {avg_clustering:.4f} suggests that diseases do not tend to form tightly connected clusters, indicating more diverse genetic associations.\n")
    
    # Interpret assortativity
    if assortativity > 0.2:
        f.write(f"The positive assortativity coefficient of {assortativity:.4f} indicates that diseases with many genetic associations tend to connect to other diseases with many associations (assortative mixing).\n")
    elif assortativity > -0.2 and assortativity < 0.2:
        f.write(f"The assortativity coefficient of {assortativity:.4f} is close to zero, suggesting no strong preference for diseases to connect based on the number of their genetic associations.\n")
    else:
        f.write(f"The negative assortativity coefficient of {assortativity:.4f} indicates that diseases with many genetic associations tend to connect to diseases with fewer associations (disassortative mixing).\n")
    
    # Interpret degree distribution
    max_degree = max(degree_sequence)
    min_degree = min(degree_sequence)
    avg_degree = sum(degree_sequence) / len(degree_sequence)
    f.write(f"\nThe degree distribution shows that diseases have between {min_degree} and {max_degree} connections, with an average of {avg_degree:.2f} connections per disease.\n")
    
    # Check for power-law distribution
    f.write(f"The degree distribution pattern suggests ")
    if max_degree > 10 * min_degree:
        f.write(f"some diseases act as 'hubs' with many genetic associations, while most diseases have relatively few associations. This is characteristic of many biological networks and indicates the presence of diseases with broad genetic impacts.\n")
    else:
        f.write(f"a relatively uniform distribution of genetic associations across diseases, without strong 'hub' diseases dominating the network.\n")

print("Results saved to 'graph_characteristics.txt'")
