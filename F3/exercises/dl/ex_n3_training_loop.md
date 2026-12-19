# N3 · The training loop from memory

Without looking, write the 4 lines inside the batch loop of a PyTorch training loop
(plus the line that clears old gradients). Then write one plain-English sentence for each line.

```python
for epoch in range(EPOCHS):
    for xb, yb in train_loader:
        # line 1:
        # line 2:
        # line 3 (clear old gradients):
        # line 4:
        # line 5:
```
Extra: what goes wrong if you forget the "clear old gradients" line?
