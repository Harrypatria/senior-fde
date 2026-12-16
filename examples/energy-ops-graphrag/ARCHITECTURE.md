# Architecture

```
+-------------------+        +-------------------+
|  nodes.csv (50)   |        |  links.csv (66)   |
+---------+---------+        +---------+---------+
          \                              /
           +--> load_graph (networkx) <-+
                        |
            +-----------+-----------+
            |                       |
    build_index (TF-IDF)    communities (segment)
            |                       |
            +-----------+-----------+
                        |
                 SearchResult
                 /           \
          local_search     global_search
             (SYS-01)        (SYS-03)
                 \           /
                  Streamlit app
                   (SYS-04)
```

Design notes.

- `load_graph` is the only mutation of global state. Everything downstream
  takes the graph and index as arguments. Pure functions wherever possible.
- Local search is "anchor + 2-hop ego". That covers the chains the business
  asked for (supplier -> segment -> process -> product -> system).
- Global search bypasses the index entirely. Communities are precomputed
  from the `segment` column; the lookup is O(1) per query.
- Provenance is not a field we tack on at the end. The search functions
  return it in `SearchResult` by construction.
