# TLS lab (F2.12): see a certificate and a handshake on your own laptop

Works in WSL/Ubuntu or the Mac terminal. Needs `openssl`, `python3` and `curl`.

```bash
bash make_certs.sh                          # make a practice CA and a certificate
openssl x509 -in certs/site.crt -noout -subject -issuer -dates
python3 https_server.py &                   # start the HTTPS server
# 1) Without trusting our CA: curl refuses (like a browser warning)
curl https://recipes.example.in:8443/ --resolve recipes.example.in:8443:127.0.0.1
# 2) Trusting our CA: the handshake succeeds
curl -v https://recipes.example.in:8443/ --resolve recipes.example.in:8443:127.0.0.1 --cacert certs/ca.crt
kill %1                                     # stop the server
```

`--resolve` tells curl "pretend DNS said recipes.example.in is 127.0.0.1", so no real DNS is needed.
