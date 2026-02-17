import networkx as nx
from scipy.io import mmread

# Load the graph from the .mtx file
mtx_matrix = mmread('./bio-diseasome.mtx')

# Convert the SciPy sparse matrix to a NetworkX graph
G = nx.from_scipy_sparse_array(mtx_matrix)

print(f"Number of nodes: {G.number_of_nodes()}")
print(f"Number of edges: {G.number_of_edges()}")

# Check if the graph is connected and find the giant component
if not nx.is_connected(G):
    largest_cc = max(nx.connected_components(G), key=len)
    G_gc = G.subgraph(largest_cc).copy()
    print(f"Graph is not connected. Size of the giant component: {G_gc.number_of_nodes()} nodes")
else:
    G_gc = G
    print("Graph is connected.")

# Save the graph for later use (optional, but good for large graphs)
nx.write_gml(G_gc, 'bio-diseasome_gc.gml')


