# Journal

## Intro
L'objectif de ce repo et de ce projet est de se familiariser mieux avec Kubernetes en mettant les mains dedans.
L'idée pour cela sera d'emuler la prépration du CKA (Certification Kubernetes Administrator) sans necessairement s'inscrire pour l'instant.
Pour cela, on va documenter les différentes actions réalisés chaque jour, et ce qu'on apprendra au fur et à mesure, en étant à la fois synthétique mais tout de même précis sur ce qu'on apprend. En terme de support, on utilisera Claude comme support en tant que LLMs (on peut en utliser d'autres selon les moments et les besoins), killercoda pour avoir différents types de scénarios ainsi que la documentation officielle.
On se serviera de ce repo pour stocker tout ce qui est relatif au projet et de ce journal pour stocker les observations et les leçons.

Le programme (prévisionnel) sera le suivant :  
- Semaine 1 : les bases, installation, premier deploiement et configuration
- Semaine 2 : Helm et Kustomize : enpaqueter l'application et gerer prod et dev
- Semaine 3 : Gateway API et autoscaling : exposer l'application et la faire monter en charge
- Semaine 4 : Creer un cluster kubeadm avec plusieurs noeuds : Comprendre le plan de contrôle, installer et mettre à jour un cluster
- Semaine 5 : Sécurité : RBAC, NetworkPolicies, ServiceAccounts : Restreindre qui accède à quoi, aussi bien pour les personnes que pour les applications
- Semaine 6 :  GitOps avec Argo CD : Déployer uniquement en poussant sur Git
- Semaine 7 : Observabilité avec Prometheus et Grafana : Savoir ce qui se passe dans ton cluster, et pas seulement s'il fonctionne
- Semaine 8 : Online boutique ( ou autre chose en vrai ) : Déployer et dépanner une vraie application distribuée
- Semaine 9 : Cloud managé : GKE et Terraform : Recréer ta plateforme sur GCP en infrastructure as code
- Semaine 10 : Couplage avec agentique/MCP : Faire tourner une application IA comme n'importe quel autre service
- Semaine 11 : Agentique en production : évaluation, sécurité, coûts
- Semaine 12 : Bilan : l'audit de la plateforme

## Semaine 1 : Les bases

### Jour 1 : Installation 

