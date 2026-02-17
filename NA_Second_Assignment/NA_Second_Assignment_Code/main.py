import networkx as nx
from network_simulator import NetworkSimulator
from data_analyzer import DataAnalyzer
from visualizer import Visualizer
import os
import random
from scipy.io import mmread

def run_simulation_and_analyze(graph_path, initial_gossipers, malicious_nodes_indices, initial_message, steps, threshold, experiment_name):
    print(f"\n--- Running Experiment: {experiment_name} ---")
    simulator = NetworkSimulator(graph_path, initial_gossipers, malicious_nodes_indices)
    final_messages = simulator.simulate_propagation(initial_message, threshold)

    analyzer = DataAnalyzer()
    visualizer = Visualizer()

    # Analyze message spread
    spread_over_time = analyzer.analyze_message_spread(simulator.message_history)
    print(f"Message spread over time: {spread_over_time}")

    # Analyze message corruption
    corrupted_count, corruption_percentage = analyzer.analyze_message_corruption(final_messages, initial_message, malicious_nodes_indices)
    print(f"Corrupted messages count: {corrupted_count}")
    print(f"Corruption percentage: {corruption_percentage:.2f}%")

    # Generate network graph
    graph_filename = f"results/{experiment_name}_network_graph.png"
    visualizer.draw_network_graph(simulator.graph, final_messages, malicious_nodes_indices, initial_gossipers, filename=graph_filename)
    print(f"Network graph saved to {graph_filename}")

    # Generate heatmap of cosine similarity and draw bar chart
    all_messages = [msg for msg in final_messages.values() if msg.strip() != ""]
    if len(all_messages) > 1:
        cosine_sim_matrix = analyzer.calculate_cosine_similarity(all_messages)
        # Create labels for the heatmap based on node IDs that received messages
        labels = [f"Node {node_id}" for node_id, msg in final_messages.items() if msg.strip() != ""]
        heatmap_filename = f"results/{experiment_name}_heatmap.png"
        barChart_filename = f"results/{experiment_name}_bar_chart.png"
        visualizer.draw_heatmap(cosine_sim_matrix, labels, filename=heatmap_filename)
        print(f"Heatmap saved to {heatmap_filename}")
        visualizer.draw_barChart(final_messages, filename=barChart_filename)
        print(f"Bar chart saved to {barChart_filename}")
    else:
        print("Not enough messages to generate a meaningful heatmap.")

    return corrupted_count, corruption_percentage

if __name__ == "__main__":
    # Ensure results directory exists
    if not os.path.exists("results"):
        os.makedirs("results")

    graph_path = "bio-diseasome.mtx"
    # Load the graph once to get node information for experiments
    temp_graph_matrix = mmread(graph_path)
    temp_graph = nx.Graph(temp_graph_matrix)
    all_nodes = list(temp_graph.nodes())
    num_total_nodes = len(all_nodes)

    # Experiment 1: Default parameters
    # Select initial gossipers and malicious nodes randomly from the available nodes
    random.seed(42) # for reproducibility
    exp1_initial_gossipers = random.sample(all_nodes, 2)
    exp1_malicious_nodes = random.sample([n for n in all_nodes if n not in exp1_initial_gossipers], 6)

    run_simulation_and_analyze(
        graph_path=graph_path,
        initial_gossipers=exp1_initial_gossipers,
        malicious_nodes_indices=exp1_malicious_nodes,
        initial_message="this is my secret message",
        steps=10,
        threshold=0.5,
        experiment_name="default_parameters"
    )

    # Experiment 2: Different numbers of initial gossipers
    exp2_initial_gossipers = random.sample(all_nodes, 5)
    exp2_malicious_nodes = random.sample([n for n in all_nodes if n not in exp2_initial_gossipers], 6)
    run_simulation_and_analyze(
        graph_path=graph_path,
        initial_gossipers=exp2_initial_gossipers,
        malicious_nodes_indices=exp2_malicious_nodes,
        initial_message="this is my secret message",
        steps=10,
        threshold=0.5,
        experiment_name="more_gossipers"
    )

    # Experiment 3: Different numbers of malicious nodes
    exp3_initial_gossipers = random.sample(all_nodes, 2)
    exp3_malicious_nodes = random.sample([n for n in all_nodes if n not in exp3_initial_gossipers], 10)
    run_simulation_and_analyze(
        graph_path=graph_path,
        initial_gossipers=exp3_initial_gossipers,
        malicious_nodes_indices=exp3_malicious_nodes,
        initial_message="this is my secret message",
        steps=10,
        threshold=0.5,
        experiment_name="more_malicious_nodes"
    )

    # Experiment 4: Variable thresholds for accepting and forwarding the information
    exp4_initial_gossipers = random.sample(all_nodes, 2)
    exp4_malicious_nodes = random.sample([n for n in all_nodes if n not in exp4_initial_gossipers], 6)
    run_simulation_and_analyze(
        graph_path=graph_path,
        initial_gossipers=exp4_initial_gossipers,
        malicious_nodes_indices=exp4_malicious_nodes,
        initial_message="this is my secret message",
        steps=10,
        threshold=0.2,
        experiment_name="lower_threshold"
    )

    run_simulation_and_analyze(
        graph_path=graph_path,
        initial_gossipers=exp4_initial_gossipers,
        malicious_nodes_indices=exp4_malicious_nodes,
        initial_message="this is my secret message",
        steps=10,
        threshold=0.8,
        experiment_name="higher_threshold"
    )

    # Experiment 5: Targeted malicious nodes
    # Identify central nodes (e.g., high degree centrality)
    central_nodes_sorted = sorted(temp_graph.degree(), key=lambda x: x[1], reverse=True)
    # Ensure we don\'t pick more malicious nodes than available non-gossiper nodes
    num_targeted_malicious = min(6, num_total_nodes - 2) # 2 gossipers
    targeted_malicious_nodes = [node for node, degree in central_nodes_sorted if node not in exp1_initial_gossipers][:num_targeted_malicious]
    
    run_simulation_and_analyze(
        graph_path=graph_path,
        initial_gossipers=exp1_initial_gossipers,
        malicious_nodes_indices=targeted_malicious_nodes,
        initial_message="this is my secret message",
        steps=10,
        threshold=0.5,
        experiment_name="targeted_malicious_nodes"
    )
    
    # Experiment 6: Final experiment: Extreme parameters
    exp6_initial_gossipers = random.sample(all_nodes, 150)
    exp6_malicious_nodes = random.sample([n for n in all_nodes if n not in exp1_initial_gossipers], 60)
    run_simulation_and_analyze(
        graph_path=graph_path,
        initial_gossipers=exp6_initial_gossipers,
        malicious_nodes_indices=exp6_malicious_nodes,
        initial_message="this is my secret message",
        steps=10,
        threshold=0.2,
        experiment_name="extreme_parameters"
    )


