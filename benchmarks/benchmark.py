from application.hashtables.hash_table import HashTable
import time 
import statistics

dummy_data = {}

for i in range (10000):
    key = f"key {i}"
    value = i + 3

    dummy_data[key] = value

def run_set_hashtable_benchmark(num_tests, dummy_data):
    benchmark_test_results = []

    for i in range(num_tests):
        hashtable = HashTable(8)
        start_hashtable = time.perf_counter()

        for key, value in dummy_data.items():
            hashtable.set_value(key, value)

        end_hashtable = time.perf_counter()
        hashtable_time = end_hashtable - start_hashtable
        benchmark_test_results.append(hashtable_time)

    return benchmark_test_results


def run_set_dictionary_benchmark(num_tests, dummy_data):
    
    dictionary_benchmark_test_results = []
    for i in range (num_tests):
        empty_dictionary = {}

        start_empty_dictionary = time.perf_counter()

        for key, value in dummy_data.items():
            empty_dictionary[key] = value

        end_empty_dictionary = time.perf_counter()

        dictionary_time = end_empty_dictionary - start_empty_dictionary
        dictionary_benchmark_test_results.append(dictionary_time)

    return dictionary_benchmark_test_results


def run_get_dictionary_benchmark(num_tests, dummy_data):

    dictionary_benchmark_test_results = []

    for i in range (num_tests):

        dictionary = {}
        keys = []

        for key, value in dummy_data.items():
            dictionary[key] = value
            keys.append(key)

        start_dictionary_get_test = time.perf_counter()

        for key in keys:
            dictionary[key]
        
        end_dictionary_get_test = time.perf_counter()

        time_taken = end_dictionary_get_test - start_dictionary_get_test
        dictionary_benchmark_test_results.append(time_taken)
    
    return dictionary_benchmark_test_results
        

def run_get_hashtable_benchmark(num_tests, dummy_data):

    hashtable_get_benchmark_results = []

    for i in range (num_tests):

        hashtable = HashTable(8) # new instance per run

        keys = []

        for key, value in dummy_data.items():
            hashtable.set_value(key, value)
            keys.append(key)

        start_hashtable_get_test = time.perf_counter()

        for key in keys:
            hashtable.get_value(key)
        
        end_hashtable_get_test = time.perf_counter()
        time_taken = end_hashtable_get_test - start_hashtable_get_test
        hashtable_get_benchmark_results.append(time_taken)

    return hashtable_get_benchmark_results
    


def run_delete_dictionary_benchmark(num_tests, dummy_data):

    dictionary_delete_benchmark_results = []
    
    for i in range (num_tests):
        dictionary = {}
        keys = []
         
        for key, value in dummy_data.items():
            dictionary[key] = value
            keys.append(key)

        start_dictionary_delete_test = time.perf_counter()

        for key in keys:
            del dictionary[key]
        
        end_dictionary_delete_test = time.perf_counter()
        time_taken = end_dictionary_delete_test - start_dictionary_delete_test
        dictionary_delete_benchmark_results.append(time_taken)
    
    return dictionary_delete_benchmark_results
        


def run_delete_hashtable_benchmark(num_tests, dummy_data):
    
    hashtable_delete_benchmark_results = []

    for i in range (num_tests):
        hashtable = HashTable(8)
        keys = []

        for key, value in dummy_data.items():
            keys.append(key)
            hashtable.set_value(key, value)
        
        start_hashtable_delete_test = time.perf_counter()

        for key in keys:
            hashtable.delete_value(key)
        
        end_hashtable_delete_test = time.perf_counter()
        time_taken = end_hashtable_delete_test - start_hashtable_delete_test
        hashtable_delete_benchmark_results.append(time_taken)

    return hashtable_delete_benchmark_results




num_tests = 5
data = dummy_data


dictionary_set_benchmark_results = run_set_dictionary_benchmark(num_tests, dummy_data)
hashtable_benchmark_results_set = run_set_hashtable_benchmark(num_tests, dummy_data)
set_median_hashtable = statistics.median(hashtable_benchmark_results_set)
set_median_dictionary = statistics.median(dictionary_set_benchmark_results)
set_ratio = set_median_hashtable / set_median_dictionary

dictionary_benchmark_get_results = run_get_dictionary_benchmark(num_tests, data)
hashtable_get_benchmark_results = run_get_hashtable_benchmark(num_tests, data)
get_median_hashtable = statistics.median(hashtable_get_benchmark_results)
get_median_dictionary = statistics.median(dictionary_benchmark_get_results)
get_ratio = get_median_hashtable / get_median_dictionary

dictionary_delete_benchmark_results = run_delete_dictionary_benchmark(num_tests, data)
hashtable_delete_benchmark_results = run_delete_hashtable_benchmark(num_tests, data)
delete_median_hashtable = statistics.median(hashtable_delete_benchmark_results)
delete_median_dictionary = statistics.median(dictionary_delete_benchmark_results)
delete_ratio = delete_median_hashtable / delete_median_dictionary

# print(f"Benchmark SET Value: {len(data)} insertions")
print("")
print("PyStore HashTable Benchmark")
print(f"Dataset: {len(data)} entries")
print(f"Runs: {num_tests}")
print("")
print(f"{'Operation':<12} {'HashTable (s)': <18} {'Python dict (s)': <18} {'Ratio':<10}")
print("-" * 65)
print(f"{'SET':<12} {set_median_hashtable:<18.6f} {set_median_dictionary:<18.6f} {f'{set_ratio:.2f}x':<10}")
print(f"{'GET':<12} {get_median_hashtable:<18.6f} {get_median_dictionary:<18.6f} {f'{get_ratio:.2f}x':<10}")
print(f"{'DELETE':<12} {delete_median_hashtable :<18.6f} {delete_median_dictionary:<18.6f} {f'{delete_ratio:.2f}x':<10}")





# Not big O notation describes how work scales with input size, not how 

# source .venv/bin/activate