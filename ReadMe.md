# PyStore

**PyStore** is an educational key-value database built in Python to help me learn about data structures, persistence, rcovery, testing and command-line application development. PyStore uses its own custom HashTable with collision handling and dynamic resizing.

PyStore is a project to aid my learning and is **not intended for production use**. 

## Features

- **Custom HashTable:** Implements separate chaining for collision handling and automatic resizing.
- **Key-value operations:** Supports inserting, retriving, updating and deleting data.
- **Input validation:** Validates keys and values, raising appropriate excemptions for invalid operations.
- **JSON persistence:** Save and load database snapshots from a JSON file.
- **Write-ahead logging (WAL):** Optionally records database operations before updating in-memory storage.
- **Crash recovery:** Reconstructs database state by replaying valid log records.
- **Salvage recovery:** Supports recovring the valid prefix of damaged logs if the final log is damaged.
- **Command-line interface:** Interact with the database using terminal commands.
- **Automated testing:** Uses pytest to verify functionality and selectede failure scenarios ranging for hardware problems to user error.
- **Performance benchmarking:** Compares the custom HashTable against Python's built-in dictionary.

## Project Structure

```text
PyStore/
├── application/
│   ├── cli.py
│   ├── pystore_v03.py
│   ├── operation_log.py
│   ├── test_cli.py
│   ├── test_pystore_v03.py
│   ├── test_operation_log.py
│   └── hashtables/
│       ├── hash_table.py
│       └── test_hash_table.py
├── benchmarks/
│   └── benchmark.py
├── .gitignore
└── README.md
```

Earlier development versions and local files are omitted.

## Architecture

### 1. Custom HashTable

PyStore uses a custom HashTable to store key-value pairs in memory.

Each key is processed by a hash function to determine the bucket in which its associated value should be stored.

The hashing algorithm sums the Unicode code points of the characters in a string using Python's `ord()` function.

The resulting sum is divided by the number of available buckets, and the remainder determines the bucket index.

```python
bucket_index = sum(ord(character) for character in key) % capacity
```

**Collision Handling**

PyStore uses **separate chaining** to resolve hash collisions.

When multiple keys hash to the same bucket, their key-value pairs are stored together in a list rather than overwriting existing entries.

When retrieving a value, the HashTable calculates the appropriate bucket index and searches that bucket for the requested key.

**Dynamic Resizing**

The HashTable starts with a configurable capacity, initially set to 8 buckets when created by PyStore.

The load factor is calculated as:

```text
Load Factor = Number of Stored Entries / Number of Buckets
```

Before inserting a new key, PyStore calculates the predicted load factor.

If this value exceeds **0.75**, the number of buckets doubles and existing entries are rehashed using the new capacity.

Updating an existing key does not increase the number of stored entries.

Deletion reduces the entry count but does not shrink the HashTable.

### 2. Database Interface

The `PyStore` class provides the main interface for interacting with the database.

The core operations are:

| Method | Description |
|---|---|
| `set_value(key, value)` | Inserts or updates a key-value pair. |
| `get_value(key)` | Retrieves the value associated with a key. |
| `delete_value(key)` | Deletes an existing key-value pair. |

All keys must be strings.

Supported value types include:

- Integer (`int`)
- Floating-point number (`float`)
- String (`str`)
- `None`

Boolean values are not supported.

Attempting to retrieve or delete a nonexistent key raises a `KeyError`.

### 3. JSON Snapshot Persistence

PyStore supports saving the current database state to a JSON file.

The `save()` method serialises the contents of the HashTable into JSON.

To reduce the risk of leaving a partially written snapshot, PyStore first writes to a temporary file before replacing the destination using `os.replace()`.

The `load()` method reads and validates a JSON snapshot before reconstructing the database.

It creates a temporary HashTable and populates it with the loaded entries.

Only after successful validation does PyStore replace the existing in-memory HashTable.

This ensures that failed loading operations preserve the existing database contents.

### 4. Write-Ahead Logging

PyStore implements optional **write-ahead logging (WAL)** to record database modifications.

When logging is enabled, SET and DELETE operations are recorded before the corresponding in-memory changes are performed.

Each operation is stored as a JSON Lines record.

Example:

```json
{"operation": "SET", "key": "Cake", "value": 95}
{"operation": "SET", "key": "Apple", "value": 20}
{"operation": "DELETE", "key": "Cake"}
```

Before modifying the in-memory HashTable, PyStore:

1. Serialises the operation into JSON.
2. Appends the operation to the log.
3. Flushes Python's file buffer using `flush()`.
4. Requests filesystem synchronisation using `os.fsync()`.
5. Updates the in-memory database if logging completes successfully.

This approach helps preserve a record of database operations for subsequent recovery.

**Recovery**

The `recover()` method reconstructs the database by replaying operations from the WAL.

Each record is validated before being applied to a temporary database representation.

Once recovery completes successfully, the reconstructed data replaces the existing in-memory database.

PyStore also implements `recover_salvage()`, which can recover valid records preceding certain incomplete final log entries.

When an incomplete final record is discarded, the recovered database enters read-only mode to prevent further modifications to the damaged log.

**Limitations**

The WAL implementation does not provide full transactional guarantees.

For example, if `os.fsync()` fails after a record has been written, the corresponding in-memory operation may fail while the record remains available for recovery.

Snapshots and WAL files are also not automatically coordinated into a transactional checkpoint system.

## Installation

### Requirements

- Python 3
- pytest for automated testing
- Git for cloning the repository

Clone the repository:

```bash
git clone https://github.com/wasil202/PyStore.git
```

Navigate to the project:

```bash
cd PyStore
```

Create a Python virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment on macOS or Linux:

```bash
source .venv/bin/activate
```

Install pytest:

```bash
python3 -m pip install pytest
```

## Command-Line Interface

PyStore provides an interactive CLI for performing database operations.

To launch it from the repository root:

```bash
cd application
python3 cli.py
```

The CLI supports the following commands:

| Command | Description |
|---|---|
| `SET KEY TYPE VALUE` | Insert or update a key-value pair. |
| `SET KEY none` | Store a key with a value of `None`. |
| `GET KEY` | Retrieve a stored value. |
| `DELETE KEY` | Delete an existing key. |
| `SAVE FILE.json` | Save a JSON snapshot. |
| `LOAD FILE.json` | Load a JSON snapshot. |
| `RECOVER` | Reconstruct the database from the WAL. |
| `EXIT` | Exit the application. |

### Example CLI Session

```text
Welcome to PyStore!

pystore> SET Cake int 95
OK

pystore> SET Apple str Red
OK

pystore> GET Cake
95

pystore> GET Apple
Red

pystore> SAVE snapshot.json
Database saved

pystore> DELETE Cake
OK

pystore> GET Cake
Error: Key Cake is not found

pystore> LOAD snapshot.json
Database loaded

pystore> GET Cake
95

pystore> EXIT
Goodbye!
```

### Supported Data Types

The CLI uses explicit data types when inserting values.

```text
SET Age int 25
SET Price float 12.99
SET Name str Alice
SET Missing none
```

Command names are case-insensitive.

Keys are case-sensitive, meaning `Cake` and `cake` represent different keys.

The current CLI separates arguments using whitespace, so keys and string values containing spaces are not supported.

### Recovering Data After Restart

The CLI uses the WAL file:

```text
pystore_log.json
```

The database does not automatically recover previously logged data when launched.

To restore the database in a new session, enter:

```text
pystore> RECOVER
Database recovered
```

Recovery should be performed before making new modifications when an existing WAL is present.

The WAL contains JSON Lines operation records and should not be loaded using the `LOAD` command, which expects a JSON snapshot.

## Automated Testing

PyStore uses **pytest** to test its functionality.

The test suite covers:

- HashTable insertion, retrieval, deletion, collisions, and resizing.
- Database input validation.
- JSON snapshot saving and loading.
- WAL record creation and validation.
- Database recovery and salvage recovery.
- Filesystem error handling.
- CLI operations and invalid commands.
- Persistence and recovery across application sessions.

Run the test suite from the project root:

```bash
python3 -m pytest application/ -v
```

Temporary directories and mocking are used to isolate filesystem operations and simulate failure scenarios.

## Performance Benchmarks

PyStore includes performance benchmarks comparing its custom HashTable against Python's built-in dictionary.

The benchmarks measure three operations:

- SET — Insertion
- GET — Retrieval
- DELETE — Deletion

Each operation is performed using **10,000 key-value pairs**, repeated five times.

The median execution time is used to reduce the impact of unusually slow runs.

### Benchmark Results

| Operation | Custom HashTable (s) | Python dict (s) | Relative Runtime |
|---|---:|---:|---:|
| SET | 0.053420 | 0.000316 | 169.03x |
| GET | 0.033415 | 0.000159 | 209.66x |
| DELETE | 0.004078 | 0.000143 | 28.57x |

The performance ratio is calculated as:

```text
Performance Ratio = HashTable Median Time / Dictionary Median Time
```

Python's built-in dictionary substantially outperforms the custom implementation.

This is expected because CPython's dictionary is highly optimised, whereas PyStore's HashTable is implemented in Python using separate chaining.

Despite differences in execution time, both structures generally provide average-case constant-time operations, with amortised constant-time insertion.

Big-O notation describes how computational work scales with input size rather than the absolute execution time of an implementation.

These benchmark measurements represent one local workload and should not be interpreted as universal performance guarantees.

### Running the Benchmark

From the project root:

```bash
python3 -m benchmarks.benchmark
```

## Known Limitations

PyStore is an educational project and is not designed for production workloads.

Current limitations include:

- No support for concurrent database writers.
- No transaction isolation or complete transaction rollback system.
- No guarantee of exactly-once operation effects following uncertain WAL failures.
- No automatic WAL compaction or checkpoint management.
- JSON snapshots and WAL recovery are not automatically coordinated.
- Recovery depends on the availability and integrity of the operation log.
- Snapshot replacement does not provide complete power-loss durability guarantees.
- The CLI requires manual WAL recovery after restarting.
- The CLI does not expose salvage recovery directly.
- Keys and string values containing spaces are not supported by the current CLI.
- Performance benchmarks cover a limited set of workloads and dataset sizes.

## Project Status

**PyStore v1.0**

The project implements a custom HashTable, key-value database interface, JSON persistence, write-ahead logging, recovery, an interactive CLI, automated testing, and performance benchmarks.

PyStore was developed to strengthen understanding of Python, data structures, database internals, filesystem operations, software testing, and version control.
