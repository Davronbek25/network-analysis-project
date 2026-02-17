import networkx as nx
import matplotlib.pyplot as plt
from scipy.io import mmread
import random

def giant_component_size(graph):
    if not graph.nodes():
        return 0
    return len(max(nx.connected_components(graph), key=len))

def simulate_attack(original_graph, attack_type, num_nodes_to_remove_per_step=10):
    graph = original_graph.copy()
    n_nodes = graph.number_of_nodes()
    g_n_values = []
    removed_nodes_count = []

    initial_gc_size = giant_component_size(graph)
    g_n_values.append(initial_gc_size / n_nodes)
    removed_nodes_count.append(0)

    nodes_to_remove = []
    if attack_type == 'random':
        nodes_to_remove = list(graph.nodes())
        random.shuffle(nodes_to_remove)
    elif attack_type == 'highest_degree':
        nodes_to_remove = sorted(graph.nodes(), key=lambda x: graph.degree(x), reverse=True)
    elif attack_type == 'highest_pagerank':
        pagerank = nx.pagerank(graph)
        nodes_to_remove = sorted(graph.nodes(), key=lambda x: pagerank[x], reverse=True)
    elif attack_type == 'highest_betweenness':
        betweenness = nx.betweenness_centrality(graph)
        nodes_to_remove = sorted(graph.nodes(), key=lambda x: betweenness[x], reverse=True)
    else:
        raise ValueError("Invalid attack type")

    removed_count = 0
    while graph.number_of_nodes() > 0 and removed_count < n_nodes:
        current_nodes_to_remove = []
        for _ in range(num_nodes_to_remove_per_step):
            if nodes_to_remove:
                current_nodes_to_remove.append(nodes_to_remove.pop(0))
            else:
                break

        if not current_nodes_to_remove:
            break

        graph.remove_nodes_from(current_nodes_to_remove)
        removed_count += len(current_nodes_to_remove)

        gc_size = giant_component_size(graph)
        g_n_values.append(gc_size / n_nodes)
        removed_nodes_count.append(removed_count)

    return removed_nodes_count, g_n_values

# Load the graph
mtx_matrix = mmread("./bio-diseasome.mtx")
G = nx.from_scipy_sparse_array(mtx_matrix)

# Ensure we are working with the giant component if the graph is not connected
if not nx.is_connected(G):
    largest_cc = max(nx.connected_components(G), key=len)
    G_gc = G.subgraph(largest_cc).copy()
else:
    G_gc = G

print(f"Working with a graph of {G_gc.number_of_nodes()} nodes and {G_gc.number_of_edges()} edges.")

attack_types = ['random', 'highest_degree', 'highest_pagerank', 'highest_betweenness']
results = {}

for attack_type in attack_types:
    print(f"Simulating {attack_type} attack...")
    removed_nodes, gc_sizes = simulate_attack(G_gc, attack_type, num_nodes_to_remove_per_step=int(G_gc.number_of_nodes() * 0.01) + 1)
    results[attack_type] = (removed_nodes, gc_sizes)

plt.figure(figsize=(10, 6))
for attack_type, (removed_nodes, gc_sizes) in results.items():
    plt.plot([x / G_gc.number_of_nodes() for x in removed_nodes], gc_sizes, label=attack_type.replace('_', ' ').title())

plt.xlabel('Fraction of Nodes Removed')
plt.ylabel('Size of Giant Component (G/N)')
plt.title('Network Robustness under Different Attack Strategies')
plt.legend()
plt.grid(True)
plt.savefig('part2_robustness_plot.png')
plt.show()


