## Imágenes publicadas en GHCR (Comercial Andina)

| Versión | Canal | Digest (`sha256`) | Referencia inmutable | Ejecución CI/CD |
| --- | --- | --- | --- | --- |
| v2.0 | stable | `sha256:d44eb69c0d4c7a1d3bda03da0f9c092875629a9a5ed3ccc5623fa8417919e792` | `ghcr.io/danielesquivel2001/esquivel_kevin_tarea3@sha256:d44eb69c0d4c7a1d3bda03da0f9c092875629a9a5ed3ccc5623fa8417919e792` | https://github.com/danielesquivel2001/Esquivel_Kevin_Tarea3/actions/runs/50695357613 |
| v1.0 | candidate | `sha256:8944d119cbce1281afeb03d399501e3e1b41186a12affc5053237f0c33113486` | `ghcr.io/danielesquivel2001/esquivel_kevin_tarea3@sha256:8944d119cbce1281afeb03d399501e3e1b41186a12affc5053237f0c33113486` | https://github.com/danielesquivel2001/Esquivel_Kevin_Tarea3/actions/runs/50711969231 |

## Rollback local verificado (`portal-dev` vs `portal-test`)

| Entorno | Puerto | Antes (v2.0) | Después (rollback `portal-test`) |
| --- | --- | --- | --- |
| `portal-dev` | `18081` | `version: "2.0"`, `limite_pedidos: 5` | `version: "2.0"`, `limite_pedidos: 5` |
| `portal-test` | `18082` | `version: "2.0"`, `limite_pedidos: 20` | `version: "1.0"`, `limite_pedidos: 10` (`HTTP 200 OK`) |