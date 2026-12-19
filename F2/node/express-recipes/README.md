# Saved recipes API (F2.11)

A small Express API in TypeScript: list, add and delete saved recipes, with `zod` validation.

## Run it
```bash
npm install
npm run dev        # http://localhost:3000
npm test           # 3 tests
```

## Try it
```bash
curl http://localhost:3000/health
curl -X POST http://localhost:3000/recipes -H "Content-Type: application/json" \
  -d '{"title":"Kerala fish curry","ingredients":["fish","kudampuli","coconut milk"],"minutes":45}'
curl http://localhost:3000/recipes
curl -X DELETE http://localhost:3000/recipes/1 -i
```

## Assumptions and limits
- Data lives in memory and is lost on restart (a later step can move it to PostgreSQL).
- No login: anyone who can reach the API can add or delete.
