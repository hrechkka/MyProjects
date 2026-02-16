# Queue Assignment Algorithm

Automatic student queue assignment based on priorities using Hungarian algorithm (Kuhn-Munkres).

## Description

Optimal assignment of students to queue positions maximizing total priority. Uses Hungarian algorithm (Kuhn-Munkres) for bipartite graph matching.

## Features

- Assigns students to 31 queue positions
- Considers priorities for each position
- Handles complete and incomplete student data
- Fair distribution for equal priorities

## Input Format

File `stdin.txt`:
- First line: number of students (n)
- Next n lines: for each student
  - LastName FirstName
  - 31 numbers (priorities 0.1 to 1.0)

Example:
```
31
Ivanov Ivan 1.0 0.9 0.8 0.7 ...
Petrov Petr 0.5 0.6 0.7 1.0 ...
```

## Build & Run

```bash
g++ -std=c++11 -o queue main.cpp
./queue
```

Reads from `stdin.txt`, writes to `stdout.txt`.

## Algorithm

1. Read student data and priorities
2. Separate students into complete and incomplete data groups
3. Apply Hungarian algorithm for students with complete data
4. Fill remaining positions with incomplete data students

## Output Format

File `stdout.txt`:
```
1. Ivanov Ivan
2. Petrov Petr
...
```

## Technical Details

- Language: C++11
- Algorithm: Hungarian algorithm (Kuhn-Munkres)
- Queue size: 31 positions
- Precision: multiplied by 100000 for high priority accuracy

## Project Structure

```
очередь/
├── main.cpp          # Main code
├── stdin.txt         # Input data
├── stdout.txt        # Output (generated)
├── queue             # Executable (generated)
└── README.md
```
