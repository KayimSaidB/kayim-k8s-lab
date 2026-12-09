# Journal

## Semaine 1 : Les bases

### Jour 1 : Installation
Installation de kubectl et kind :


Au final on a plutôt utilisé la fonctionalité dev container de github pour installer kubectl et kind, ca nous permet d'avoir un environnement reproductible et utilisable qu'importe le PC. Pour faire cela on configure un json, avec l'image de depart qu'on veut et les différentes features, ici on veut avoir docker, kind, kubectl, helm et python. En plus de ca on installe k9s dans un script de post creation,
et on cree les différents alias. 

output : 

```
@KayimSaidB ➜ /workspaces/kayim-k8s-lab (master) $ kind create cluster --name lab
Creating cluster "lab" ...
 ✓ Ensuring node image (kindest/node:v1.37.0) 🖼️ 
 ✓ Preparing nodes 📦  
 ✓ Writing configuration 📜 
 ✓ Starting control-plane 🕹️ 
 ✓ Installing CNI 🔌 
 ✓ Installing StorageClass 💾 
Set kubectl context to "kind-lab"
You can now use your cluster with:

kubectl cluster-info --context kind-lab

Not sure what to do next? 😅  Check out https://kind.sigs.k8s.io/docs/user/quick-start/
@KayimSaidB ➜ /workspaces/kayim-k8s-lab (master) $ k get nodes
NAME                STATUS     ROLES           AGE   VERSION
lab-control-plane   NotReady   control-plane   14s   v1.37.0
@KayimSaidB ➜ /workspaces/kayim-k8s-lab (master) $ k get nodes
NAME                STATUS   ROLES           AGE   VERSION
lab-control-plane   Ready    control-plane   35s   v1.37.0
```

Tout fonctionne correctement, k9s se lance et retrouve le lab. Pendant la configuration on a eu deux erreurs, la premiere était lié à l'utilisation de latest dans l'image ubuntu à spécifier, ca avait planté car il y avait incompatibilité entre la version d'ubuntu et docker il fallait etre explicite car pour l'instant ca ne gere pas Ubuntu, c'est assez important quand on deploie de spécifier des versions pour favoriser la compatibilité, le second bug est du même genre ici c'etait l'installation de python qui a posé problème car celle ci demande d'installer des outils comme pipx dans sa version par défaut.

```
Cannot write the shared pip path in
/usr/local/py-utils/venvs/pipx/lib/python3.12/site-packages.
ERROR: Feature "Python" ... failed to install!
```

Il semblerait que pipx ne fonctionne pas dans notre configuration actuelle mais nous n'en avons pas besoin (pour l'instant ?)

```
"ghcr.io/devcontainers/features/python:1": { "version": "3.12", "installTools": false }
```
On ajoute un false, ici clairement on est face a une situation de keep it simple et où on conserve uniquement ce dont on a besoin c'est important et où l'on doit être specifique! On choisit donc de notre côté de bien spécifier notre version de kind et notre version de k9s.

### Jour 2 : Premiere definition

Pods : 

Alors on commence par le pod la plus petite unité de calcul manipulé par Kube, on parle d'un ou plusieurs containers qui partagent le stockage et des ressources reseaux. Ce qui est contenu dans un pod du coup est toujours co-schedulé et tourne dans un contexte partagé.

Deployment : 

Un Deployment ca gere un set de pods pour faire tourner une application qui n'a pas besoin de conserver un state. Pour cela il utilise aussi un ReplicaSet qui assure qu'un certain nombre de pods tournent en même temps.

Service : 

Abstraction qui permet de connecter les pods au reseau ca permet d'avoir un dns stable devant les pods qui sont ephemeres. Que ce soit vers l'exterieur ou pour communiquer entre eux.


``
k create deployment web --image=nginx:1.27 --replicas=3
k get deploy,rs,pods --show-labels
``
Quand on fait ce deploiement on cree un replicaset automattiquement.
On peut scale assez facilement c'est assez impressionnant en terme de cluster management, 
Comment il sait quel replicatset supprimer ? Il va supprimer ceux qui tournent pas encore, les moins couteux puis les ceux sur noeuds qui en hebergent le plus les recents
POur la mise a jour/rollout comment il a associé le keyword rollout? Pas besoin de congiruation le suivi des versions se fait automatiquement chaque fois qu'on change le modele du pod
Quand je fais le rollout et que ca fail il garde les anciens pods c'est stylé

Choses a retenir : 

- Un pod seul ne se surveille pas et ne se controle pas c'est au travers d'un deploiement, on definit un nombre de replicat set et la boucle de réconciliation fait le taff pour etre sur de maintenir le nombre constant
- Quand l'image n'existe pas : Deployment -> cree un nouveau ReplicaSet -> Cherche a creer le pod, n'y arrive pas reste bloqué donc Deployment ne finit jamais les anciens qui tournent
- un Service permet d'avoir un nom stable resolu par le DNS et une IP virtuelle fixe et une repartition du traffic plutot que se baser sur les pods et leurs ips changeantes 


