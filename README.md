# kayim-k8s-lab

Petit lab personnel pour apprendre Kubernetes en pratiquant.

## Objectif
Monter en compétence sur Kubernetes et l'écosystème cloud native en suivant
le programme de la CKA (Certified Kubernetes Administrator), sans
nécessairement passer l'examen pour l'instant.

Chaque session est documentée dans [JOURNAL.md](JOURNAL.md).

## Ressources
- Documentation officielle : https://kubernetes.io/docs/
- Scénarios pratiques : https://killercoda.com/kubernetes
- Assistants IA (Claude et d'autres selon les besoins)

## Programme (prévisionnel)
| Semaine | Thème | Objectif |
|---|---|---|
| 1 | Les bases | Installer un cluster, déployer et configurer une application |
| 2 | Helm et Kustomize | Empaqueter l'application, gérer dev et prod |
| 3 | Gateway API et autoscaling | Exposer l'application et la faire monter en charge |
| 4 | Cluster kubeadm multi-nœuds | Comprendre le plan de contrôle, installer et mettre à jour un cluster |
| 5 | Sécurité (RBAC, NetworkPolicies, ServiceAccounts) | Restreindre les accès des personnes et des applications |
| 6 | GitOps avec Argo CD | Déployer uniquement via Git |
| 7 | Observabilité (Prometheus, Grafana) | Comprendre ce qui se passe dans le cluster |
| 8 | Application distribuée (Online Boutique ou autre) | Déployer et dépanner des microservices |
| 9 | Cloud managé (GKE, Terraform) | Recréer la plateforme sur GCP en infrastructure as code |
| 10 | Agentique / MCP | Faire tourner une application IA comme un service classique |
| 11 | Agentique en production | Évaluation, sécurité, coûts |
| 12 | Bilan | Audit de la plateforme |

## Organisation du dépôt
- `app/` : l'application de démonstration (API FastAPI + Postgres)
- `k8s/` : les manifests Kubernetes
- `JOURNAL.md` : le carnet de bord