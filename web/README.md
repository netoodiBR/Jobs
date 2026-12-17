# JobRadar frontend

React + TypeScript + Vite. Interface inspirada na composição do Wellfound, com identidade própria e dados da API JobRadar.

## Desenvolvimento

Na raiz: `python -m uvicorn app.main:app --reload`.
Em outro terminal: `cd web && npm ci && npm run dev`.
Abra http://localhost:5173. Para usar outro backend, defina `VITE_API_URL` em `.env.local`.

`npm run build` e `npm run lint` verificam o frontend.

A página usa `/jobs` e `/match`; as contagens dos polos são consultas reais. Salvos ficam no navegador. Não há login. O resultado de match exibe até 100 vagas. As vagas fictícias são identificadas.
