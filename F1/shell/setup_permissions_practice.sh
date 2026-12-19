#!/usr/bin/env bash
# Creates three files with different permissions for shell exercise 7.
# Run it once:  bash setup_permissions_practice.sh
mkdir -p perm-practice
cd perm-practice
echo "Notes anyone can read" > notes.txt
echo 'echo "Hello from a script"' > deploy.sh
echo "API_KEY=not-a-real-key" > secret.env
chmod 644 notes.txt
chmod 755 deploy.sh
chmod 600 secret.env
ls -l
