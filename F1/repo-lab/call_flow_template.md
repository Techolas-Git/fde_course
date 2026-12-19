# Call flow: <command you traced>

```
python3 main.py <command>
└── main()                          main.py
    ├── storage.load_config()       tracker/storage.py
    ├── ...
    └── print(...)
```

For each step write: the function, the file it lives in, and what it gives back.
