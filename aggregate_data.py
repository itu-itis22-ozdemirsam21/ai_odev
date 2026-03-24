import os
import string
from collections import defaultdict

def aggregate_all_data(base_dir="data/storage"):
    for letter in string.ascii_lowercase:
        path = os.path.join(base_dir, f"{letter}.data")
        if not os.path.exists(path):
            continue
            
        aggregated = defaultdict(int)
        
        # Read and aggregate
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split(" ")
                if len(parts) >= 5:
                    token = parts[0]
                    relevant_url = parts[1]
                    origin_url = parts[2]
                    depth = int(parts[3])
                    score = int(parts[4])
                    key = (token, relevant_url, origin_url, depth)
                    aggregated[key] += score
                    
        # Write back aggregated
        with open(path, "w", encoding="utf-8") as f:
            for key, total_freq in aggregated.items():
                token, relevant_url, origin_url, depth = key
                f.write(f"{token} {relevant_url} {origin_url} {depth} {total_freq}\n")

if __name__ == "__main__":
    print("Aggregating data files...")
    aggregate_all_data()
    print("Done.")
