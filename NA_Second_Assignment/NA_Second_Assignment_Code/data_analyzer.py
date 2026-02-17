from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class DataAnalyzer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()

    def calculate_cosine_similarity(self, messages):
        # Filter out empty messages before vectorization
        non_empty_messages = [msg for msg in messages if msg.strip() != ""]
        if not non_empty_messages:
            return np.array([[]]) # Return an empty 2D array if no messages

        # Fit and transform the messages to TF-IDF vectors
        tfidf_matrix = self.vectorizer.fit_transform(non_empty_messages)

        # Calculate cosine similarity
        cosine_sim = cosine_similarity(tfidf_matrix)
        return cosine_sim

    def analyze_message_spread(self, message_history):
        spread_over_time = []
        for step_messages in message_history:
            informed_nodes = sum(1 for msg in step_messages.values() if msg != "")
            spread_over_time.append(informed_nodes)
        return spread_over_time
    
    def analyze_message_corruption(self, final_messages, original_message, malicious_nodes_indices):
        corrupted_messages_count = 0
        total_informed_nodes = 0
        corrupted_nodes = []
        malicious_nodes = []

        for node_id, message in final_messages.items():
            if message != "":  # Only consider informed nodes
                total_informed_nodes += 1

                # Check if the node is malicious
                if node_id in malicious_nodes_indices:
                    if message != original_message:  # Malicious node with a corrupted message
                        malicious_nodes.append(node_id)
                        corrupted_messages_count += 1
                else:
                    # Non-malicious node with a corrupted message
                    if message != original_message:
                        corrupted_nodes.append(node_id)
                        corrupted_messages_count += 1

        # Print results
        if len(corrupted_nodes) > 0:
            print(f"Corrupted nodes: {corrupted_nodes}")
        if len(malicious_nodes) > 0:
            print(f"Malicious nodes: {malicious_nodes}")

        # Calculate corruption percentage
        corruption_percentage = (corrupted_messages_count / total_informed_nodes) * 100 if total_informed_nodes > 0 else 0
        return corrupted_messages_count, corruption_percentage


