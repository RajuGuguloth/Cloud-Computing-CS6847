import argparse
import asyncio
import time
import string
import random
import aiohttp
import os

# --- Configuration ---
# The public IP of your VM where the server is running.
SERVER_URL = "http://4.213.198.89:30538/reverse" # for docker swarm "http://4.213.198.89:5001/reverse"

# Predefined list of strings to use when rps=10, as per the assignment format.
STRINGS_FOR_10_RPS = [
    "5PKOHcL6OuxRd0xXHQ",
    "JHfJtHH9",
    "gZFEMAS2JA",
    "NkmPg9jT2uMwWvQ9",
    "lV0NTS",
    "tcmViV3cxd6J794H",
    "SKZpKaksPB1",
    "5ygFfJXEgn7ssgyuS",
    "mvZpKaksPB1",
    "tD58eeUOLh"
]

def generate_random_string(length=10):
    """Generates a random alphanumeric string of a given length."""
    letters_and_digits = string.ascii_letters + string.digits
    return ''.join(random.choice(letters_and_digits) for i in range(length))

async def send_request(session, text_to_send):
    """
    Sends a single asynchronous request to the server and measures response time.

    Args:
        session (aiohttp.ClientSession): The client session to use for the request.
        text_to_send (str): The string to be reversed.

    Returns:
        tuple: A tuple containing (original_text, reversed_text, response_time_ms)
               Returns (original_text, "Error", -1.0) on failure.
    """
    start_time = time.perf_counter()
    try:
        # The 'text' parameter is sent as a URL query parameter for a GET request.
        params = {'text': text_to_send}
        async with session.get(SERVER_URL, params=params) as response:
            response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
            data = await response.json()
            end_time = time.perf_counter()
            response_time_ms = (end_time - start_time) * 1000
            return (text_to_send, data.get("reversed", "N/A"), response_time_ms)
    except Exception as e:
        print(f"Request failed for '{text_to_send}': {e}")
        return (text_to_send, "Error", -1.0)

async def main():
    """
    Main function to parse arguments, run the load test, and write results.
    """
    parser = argparse.ArgumentParser(description="Client to load test a string reversal server.")
    parser.add_argument("--roll_number", type=str, required=True, help="Your roll number for the output filename.")
    parser.add_argument("--platform", type=str, choices=['dockerswarm', 'kubernetes'], required=True, help="Target platform (dockerswarm or kubernetes).")
    parser.add_argument("--rps", type=int, required=True, help="Requests per second to send.")
    parser.add_argument("--duration", type=int, default=1, help="Duration of the test in seconds (default: 10).")
    parser.add_argument("--dir", type=str, default=".", help="Output directory to save results files (default: current directory).")


    args = parser.parse_args()

    print(f"Starting test for {args.platform} with {args.rps} RPS for {args.duration} seconds...")

    all_results = []
    total_requests = args.rps * args.duration

    # Determine which strings to use for the test
    if args.rps == 10:
        # For exactly 10 RPS, use the predefined list, assuming duration=1 to send exactly 10.
        # If duration > 1, we will cycle through them.
        strings_to_test = [STRINGS_FOR_10_RPS[i % 10] for i in range(total_requests)]
    else:
        # For other rates, generate random strings.
        strings_to_test = [generate_random_string() for _ in range(total_requests)]

    async with aiohttp.ClientSession() as session:
        tasks = []
        # Create all tasks at once
        for text in strings_to_test:
            tasks.append(send_request(session, text))

        # Stagger the start of tasks to match the RPS rate
        for i in range(args.duration):
            start_index = i * args.rps
            end_index = (i + 1) * args.rps
            
            # Gather tasks for the current second
            current_second_tasks = tasks[start_index:end_index]
            
            # Start timer for the second
            second_start_time = time.perf_counter()
            
            # Run tasks for the current second
            results_for_second = await asyncio.gather(*current_second_tasks)
            all_results.extend(results_for_second)
            
            # Calculate time elapsed and sleep for the remainder of the second
            elapsed = time.perf_counter() - second_start_time
            sleep_duration = max(0, 1.0 - elapsed)
            if sleep_duration > 0:
                await asyncio.sleep(sleep_duration)

    # --- Process Results and Write Output File ---
    successful_requests = [res for res in all_results if res[2] != -1.0]

    if not successful_requests:
        print("No successful requests were made.")
        return

    # Calculate average response time from successful requests
    total_time = sum(res[2] for res in successful_requests)
    average_response_time = total_time / len(successful_requests)

    # Create the output directory if it doesn't exist
    os.makedirs(args.dir, exist_ok=True)

    # Construct the output filename and full path
    output_filename = f"{args.roll_number}{args.platform}{args.rps}.txt"
    output_filepath = os.path.join(args.dir, output_filename)


    # Write results to the file based on the RPS value
    with open(output_filepath, "w") as f:
        if args.rps == 10:
            # Detailed output for 10 RPS
            for original, reversed_str, _ in successful_requests:
                f.write(f"Original: {original}\n")
                f.write(f"Reversed: {reversed_str}\n")
                f.write("--------------------\n")
            f.write(f"average_response_time={average_response_time:.2f}ms\n")
        else:
            # Summary output for other RPS values
            f.write(f"average_response_time={average_response_time:.2f}ms\n")

    print(f"\nTest complete. Results saved to '{output_filepath}'")
    print(f"Total Requests Sent: {len(all_results)}")
    print(f"Successful Requests: {len(successful_requests)}")
    print(f"Average Response Time: {average_response_time:.2f}ms")


if __name__ == "__main__":
    # Ensure aiohttp is installed
    try:
        import aiohttp
    except ImportError:
        print("Error: 'aiohttp' is not installed. Please install it using 'pip install aiohttp'")
        exit(1)
    
    asyncio.run(main())

