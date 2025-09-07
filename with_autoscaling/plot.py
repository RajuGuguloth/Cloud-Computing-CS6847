import matplotlib.pyplot as plt
import re
import os
from collections import defaultdict

def parse_results(file_path):
    """
    Parses a result file to extract the request rate and average response time.

    Args:
        file_path (str): The path to the result file.

    Returns:
        tuple: A tuple containing (request_rate, avg_response_time) or (None, None) on failure.
    """
    try:
        # Extract the request rate from the filename (e.g., cs24m036dockerswarm100.txt -> 100)
        match = re.search(r'(\d+)\.txt$', file_path)
        if not match:
            return None, None
        request_rate = int(match.group(1))

        avg_response_time = None
        with open(file_path, 'r') as f:
            for line in f:
                # Find the line containing "average_response_time="
                if "average_response_time=" in line:
                    # Extract the floating point number from the line
                    time_match = re.search(r'(\d+\.\d+)', line)
                    if time_match:
                        avg_response_time = float(time_match.group(1))
                        break # Found it, no need to read further
        
        return request_rate, avg_response_time

    except (ValueError, IndexError) as e:
        print(f"Could not parse file {file_path}: {e}")
        return None, None

def plot_data(platform_data, title, filename):
    """
    Generates and saves a single performance plot for one or more platforms.
    """
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(10, 6))

    for platform, data in platform_data.items():
        # Sort data by request rate for a clean plot
        sorted_data = sorted(data.items())
        if not sorted_data:
            continue
        
        rps = [item[0] for item in sorted_data]
        times = [item[1] for item in sorted_data]
        
        ax.plot(rps, times, marker='o', linestyle='-', label=platform.capitalize())
    
    # --- The following lines have been changed from the previous version ---
    # Logarithmic scales have been removed to show absolute values.
    # ax.set_yscale('log')
    # ax.set_xscale('log')

    ax.set_title(title, fontsize=16, fontweight='bold')
    ax.set_xlabel('Requests Per Second (RPS)', fontsize=12)
    ax.set_ylabel('Average Response Time (ms)', fontsize=12)
    
    ax.legend()
    ax.grid(True, which="both", ls="--")
    
    # Format the y-axis to show numbers with commas (e.g., 40,000) for readability
    ax.get_yaxis().set_major_formatter(
        plt.FuncFormatter(lambda x, p: format(int(x), ','))
    )
    ax.get_xaxis().set_major_formatter(
        plt.FuncFormatter(lambda x, p: format(int(x), ','))
    )

    plt.tight_layout()
    plt.savefig(filename)
    print(f"Plot saved as {filename}")
    plt.close()


def main():
    """
    Main function to find result files, parse them, and generate all plots.
    """
    # Look for result files in the current directory
    all_files = [f for f in os.listdir('.') if f.startswith('cs24m036') and f.endswith('.txt')]
    
    # defaultdict simplifies adding new keys
    results = defaultdict(dict)

    for filename in all_files:
        rps, time = parse_results(filename)
        if rps is not None and time is not None:
            if 'dockerswarm' in filename:
                results['dockerswarm'][rps] = time
            elif 'kubernetes' in filename:
                results['kubernetes'][rps] = time

    if not results:
        print("No valid result files found. Exiting.")
        return

    # Plot 1: Docker Swarm only
    if 'dockerswarm' in results:
        plot_data(
            {'dockerswarm': results['dockerswarm']},
            'Docker Swarm Performance: RPS vs. Response Time',
            'dockerswarm_performance_linear.png'
        )

    # Plot 2: Kubernetes only
    if 'kubernetes' in results:
        plot_data(
            {'kubernetes': results['kubernetes']},
            'Kubernetes Performance: RPS vs. Response Time',
            'kubernetes_performance_linear.png'
        )
    
    # Plot 3: Combined plot
    plot_data(
        results,
        'Performance Comparison: Docker Swarm vs. Kubernetes',
        'comparison_performance_linear.png'
    )


if __name__ == '__main__':
    # Ensure matplotlib is installed
    try:
        import matplotlib
    except ImportError:
        print("Error: 'matplotlib' is not installed. Please install it using 'pip install matplotlib'")
        exit(1)
    main()

