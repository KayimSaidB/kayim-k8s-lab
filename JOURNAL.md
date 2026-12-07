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

