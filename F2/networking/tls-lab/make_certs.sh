#!/usr/bin/env bash
# Make a tiny pretend "certificate authority" (CA) and use it to sign a certificate
# for recipes.example.in. This is what Let's Encrypt does for real, on the internet.
set -eu
mkdir -p certs && cd certs
# 1) The CA's private key and its own (self-signed) certificate
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 30 \
  -subj "/O=Techolas Practice CA/CN=Techolas Practice Root" 2>/dev/null
# 2) The website's private key and a certificate signing request (CSR)
openssl req -newkey rsa:2048 -nodes -keyout site.key -out site.csr \
  -subj "/CN=recipes.example.in" 2>/dev/null
# 3) The CA signs the request -> the website's certificate (valid 30 days)
printf "subjectAltName=DNS:recipes.example.in\n" > san.ext
openssl x509 -req -in site.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out site.crt -days 30 -extfile san.ext 2>/dev/null
echo "Made certs/ca.crt (the CA) and certs/site.crt + certs/site.key (the website)"
