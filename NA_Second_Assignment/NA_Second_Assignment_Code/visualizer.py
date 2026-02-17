import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import seaborn as sns
from matplotlib.lines import Line2D

class Visualizer:
    def __init__(self):
        pass

    def draw_network_graph(self, graph, node_messages, malicious_nodes_indices, initial_gossipers, filename="network_graph.png"):
        plt.figure(figsize=(10, 8))
        pos = nx.kamada_kawai_layout(graph)  # For consistent layout
        # pos = nx.spring_layout(graph, seed=42)  # For consistent layout

        node_colors = []
        node_labels = {}
        for node_id in graph.nodes():
            if node_id in malicious_nodes_indices:
                node_colors.append("red")
            elif node_id in initial_gossipers:
                node_colors.append("green")
            elif node_messages[node_id] != "":
                node_colors.append("blue")
            else:
                node_colors.append("lightgray")
            
            # if node_messages[node_id] != "" and node_messages[node_id] != "this is my secret message":
            #     node_labels[node_id] = node_messages[node_id]

        # Add legend
        legend_elements = [
            Line2D([0], [0], marker='o', color='w', markerfacecolor="red", markersize=10, label="Malicious Nodes"),
            Line2D([0], [0], marker='o', color='w', markerfacecolor="green", markersize=10, label="Initial Gossipers"),
            Line2D([0], [0], marker='o', color='w', markerfacecolor="blue", markersize=10, label="Informed Nodes"),
            Line2D([0], [0], marker='o', color='w', markerfacecolor="lightgrey", markersize=10, label="Non-Informed Nodes"),
        ]
        plt.legend(handles=legend_elements, loc="upper right")
        
        nx.draw_networkx_nodes(graph, pos, node_color=node_colors, node_size=20)
        nx.draw_networkx_edges(graph, pos, alpha=0.5)
        nx.draw_networkx_labels(graph, pos, labels=node_labels, font_size=8)
        plt.title("Network Graph with Message Spread")
        plt.savefig(filename)
        plt.close()

    def draw_heatmap(self, cosine_similarity_matrix, labels, filename="heatmap.png"):
        max_labels = 20
        if len(labels) > max_labels:
            xticklabels = False
            yticklabels = False
            annot = False
        else:
            xticklabels = labels
            yticklabels = labels
            annot = True

        plt.figure(figsize=(12, 10))
        sns.heatmap(
            cosine_similarity_matrix,
            annot=annot,  # disable cell annotation for large matrices
            cmap="coolwarm",
            xticklabels=xticklabels,
            yticklabels=yticklabels,
            cbar=True,
        )
        plt.title("Cosine Similarity Heatmap of Messages")
        plt.tight_layout()
        plt.savefig(filename)
        plt.close()
    
    def draw_barChart(self, node_messages, filename="barchart.png"):
        """
        Draws a bar chart based on node_messages and saves it to a file.

        Parameters:
        - node_messages (dict): A dictionary where keys are node IDs and values are messages.
        - filename (str): The filename to save the bar chart.
        """
        # Convert node_messages to messages_to_nodes
        messages_to_nodes = {}
        for message in node_messages.values():
            if message in messages_to_nodes:
                messages_to_nodes[message] += 1
            else:
                messages_to_nodes[message] = 1
                
         # Extract data for the bar chart
        messages = list(messages_to_nodes.keys())
        node_counts = list(messages_to_nodes.values())

        # Create the bar chart
        plt.figure(figsize=(10, 6))
        plt.bar(messages, node_counts, color='skyblue')
        plt.xlabel("Messages")
        plt.ylabel("Number of Nodes")
        plt.title("Node Count per Message")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()

        # Save the bar chart to a file
        plt.savefig(filename)
        plt.close()


