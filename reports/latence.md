# Latence (fichier généré par `python -m scripts.latence`)

Machine : 2 cœurs, Linux, Python 3.13.18. Une requête à la fois, sans réseau.

| Route | Requêtes | p50 | p95 | p99 |
|---|---:|---:|---:|---:|
| `POST /moderate/text` | 1095 | 3.7 ms | 4.8 ms | 6.4 ms |
| `POST /moderate/image` | 42 | 215.9 ms | 257.8 ms | 278.8 ms |
