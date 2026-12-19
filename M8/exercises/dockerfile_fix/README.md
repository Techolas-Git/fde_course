# E1 · Fix a bad Dockerfile (M8.01)

`Dockerfile` here is a copy of `Dockerfile.bad`. Edit `Dockerfile` until the checker passes:

    python3 exercises/dockerfile_fix/check_dockerfile.py exercises/dockerfile_fix/Dockerfile

The checker reads the file (it doesn't build it). If Docker is installed, also build and run your fixed file:
`docker build -f exercises/dockerfile_fix/Dockerfile -t e1 .` then `docker run --rm -p 8000:8000 e1`.
Hint: the course `Dockerfile` in the M8 folder passes every check.
