import networkx as nx
import numpy as np
import random
from scipy.io import mmread

class NetworkSimulator:
    def __init__(self, graph_path, initial_gossipers, malicious_nodes_indices, message_tampering_strategy=None):
        self.graph = self._load_graph_from_mtx(graph_path)
        self.num_nodes = self.graph.number_of_nodes()
        self.initial_gossipers = initial_gossipers
        self.malicious_nodes_indices = malicious_nodes_indices
        self.message_tampering_strategy = message_tampering_strategy if message_tampering_strategy else self._default_tampering_strategy
        self.node_messages = {node: "" for node in self.graph.nodes()}  # Stores the message each node has received
        self.node_status = {node: "uninformed" for node in self.graph.nodes()} # uninformed, informed, malicious_informed
        self.message_history = [] # To track message spread over time

    def _load_graph_from_mtx(self, graph_path):
        # Load graph from .mtx file using scipy.io.mmread
        mtx_matrix = mmread(graph_path)
        # Convert the sparse matrix to a NetworkX graph
        graph = nx.Graph(mtx_matrix)
        return graph

    def _default_tampering_strategy(self, original_message):
        # Default strategy: replace a word with a random number string
        words = original_message.split()
        if not words: return ""
        tampered_word = str(random.randint(1000, 9999))
        word_to_replace_index = random.randint(0, len(words) - 1)
        words[word_to_replace_index] = tampered_word
        return " ".join(words)

    def _initialize_gossipers(self, initial_message):
        for node_id in self.initial_gossipers:
            if node_id in self.graph.nodes():
                self.node_messages[node_id] = initial_message
                self.node_status[node_id] = "informed"

    def simulate_propagation(self, initial_message, steps=float('inf'), threshold=0.5):
        self._initialize_gossipers(initial_message)
        self.message_history.append(self.node_messages.copy())

        newly_informed_nodes = {node_id: initial_message for node_id in self.initial_gossipers}  # Initialize with initial gossipers

        step = 0
        while newly_informed_nodes or step < steps:  # Continue while there are newly informed nodes and steps remain
            step += 1
            current_newly_informed_nodes = {}
            for node_id in self.graph.nodes():
                if self.node_status[node_id] == "uninformed":
                    neighbors = list(self.graph.neighbors(node_id))
                    if not neighbors:
                        continue  # Skip if no neighbors
                    informed_neighbors = [n for n in neighbors if self.node_status[n] in ["informed", "malicious_informed"]]
                    if len(informed_neighbors) / len(neighbors) >= threshold:
                        # Node becomes informed, receives message from a random informed neighbor
                        source_node = random.choice(informed_neighbors)
                        received_message = self.node_messages[source_node]

                        if node_id in self.malicious_nodes_indices:
                            current_newly_informed_nodes[node_id] = self.message_tampering_strategy(received_message)
                            self.node_status[node_id] = "malicious_informed"
                        else:
                            current_newly_informed_nodes[node_id] = received_message
                            self.node_status[node_id] = "informed"

            self.node_messages.update(current_newly_informed_nodes)
            self.message_history.append(self.node_messages.copy())

            # Update newly informed nodes for the next iteration
            newly_informed_nodes = current_newly_informed_nodes

        return self.node_messages


