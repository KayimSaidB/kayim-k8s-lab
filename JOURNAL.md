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

Cluster creation : 

kind create cluster --name lab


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

### Jour 3 : Setup de l'api
On choisit de faire une api qui va venir stocker des users, des playlists, des morceaux et qui va venir tourner  avec Kubernetes. 
Dedans j'ai un fichier de config qui vient stocker la configuration et les variables d'environnement et venir empecher de demarrer  l'application de si la configuration est invalide.  
config.py va lire des variables d'environnement et la COnfigMap et le Secret de Kube va lui fournir.
Derreire on a des routes pour check la livenessProbe et la readinessProbe qui nous permette de savoir si le processus repond et si la base repondent.
La livenessProbe permet de check si le process est vivant mais check pas la base donc ne va aps redemarrer les pods si par exemple le readyz passe pas.
On va avoir un main qui lance le serveur et qui s'arrete au bout de 20 secondes quand il recoit le SIG_TERM.
Un dockerfile qui decrit comment construit notre python et l'exection du code, derreire c'est aussi l'image de notre deployement.
Dans le docker-compose on va retrouver la description de nos différents éléments.


Chose a retenir : 

- compose lance des conteneurs directement sur Docker, alors que kind fait tourner un cluster Kubernetes dans un conteneur Docker (lab-control-plane). Ce sont deux mondes séparés. C'est pour ça qu'il a fallu un kind load : sans lui, l'image construite sur un  Docker n'est pas visible depuis le cluster

la probe c'est une question posé au conteneur il en existe 3 types
liveness -> es tu encore vivant, en cas d'échec, Kubernetes redémarre le conteneu
readiness -> es tu pret a bosser, en cas d'échec, il retire le pod du Service, sans le tuer 
startup -> as tu fini de demarrer ? les deux autres attendent qu'elle ait réussi avant de se lancer

SIGTERM = "merci de t'arrêter
Le docker compose lit le yml et remplace par les valeurs de env et cree le containeur avec ce qu'il faut pour mon app et constuit les differents services ( db et api rosso modo la premeire accompagné d'un volume pous le stockage )



## Jour 4

 k create deployment playlist-api --image=playlist-api:0.1.0 --port=8000 --replicas=2   --dry-run=client -o yaml > deployment.
yaml

On peut creer un fichier de deploiement rien qu'avec une commande

Quand on a une Error CrashLoopBackOff ca tourne en boucle, checker les logs et faire k logs fonctionnent bien ainsi que plonger dans k9s qui nous permet de récupérer pas mal d'infos.
Readiness en echec le pod reste en vie ( on reach pas la base ) mais liveness ca restart presque direct (threshold plus timeout), donc liveness ne doit pas tester la base sinon c'est casacade de restart. Le probe ne va vérifier que ce qu'il teste dans notre cas il check seulement qu'on accede a la base mais si celle ci n'a pas de table bah il va pas pleurer non plus.
Le service il transmet qu'aux pods qui sont prets, EndpointSlice va garder les adresses donc ca peut etre missleading faut vraiment faire le describe pour voir si c'est ready or not (here i come you cant hide ..)
Le port-forward est connecté au pod si celui ci meurt faut le refaire c'est pas direct au service.
PAs de stockage permanent en base par defaut si c'est juste au sein du pod : 

Si on cree un schema au demarrage de l'appli ca cree un couplage si on remplace la base sans relancer l'api ca casse donc on doit separer les migrations et avoir un stcokage permanent a la base comme ca le schema persiste. En cas de besoin 

```k rollout restart```

est une bonne commande pour relancer les pods proprement.

## Jour 5
Commande pour setup 

kind delete cluster --name lab && kind create cluster --name lab
kind load docker-image playlist-api:0.1.0 --name lab
k apply -f k8s/
k port-forward svc/playlist-api 8080:80

PW=$(openssl rand -hex 16)
k create secret generic postgres-credentials \
  --from-literal=POSTGRES_USER=playlist \
  --from-literal=POSTGRES_PASSWORD=$PW \
  --from-literal=POSTGRES_DB=playlist

k create secret generic playlist-api-db \
  --from-literal=DATABASE_URL=postgresql://playlist:$PW@postgres:5432/playlist \
  --dry-run=client -o yaml | k apply -f -
ConfigMaps : API objet qui permet de stocker des donnes non confidentielles sous forme de variable d'environnement, d'argument CLI ou de fichier de config dans un volume
Ca permet de decoupler les choses spéficiques à l'env de l'image du contaire i.e plus de portabilité.
Pas d'encryption ni de secret!

Secrets :
Par contre ici c'est un objet qui va contenir les mots de passe, les token de clé api etc etc
Ils sont independants des pods qui les utilisent donc y a moins de risque de les exposer, pareil on les recupere sous forme de variable env
Les secrets sont pas chiffrés mais encodés ce qui les protege c'est les droits d'accès.

C'est assez facile de creer les secrets et de les lire/decoder. On peut meme le faire avec k9s c'est top! 
On cree pas les secrets ici on va utiliser des outils comme Sealed ou External Secrets.

Question quelle difference entre rollout restart et apply du coup? QUe se passe t-il vraiment dans ces deux commandes ?

Un secret encodé se decode facilement ainsi il ne faut pas le commit mais le garder de son coté.
La modification d'un ConfigMap ne se réalise pas directement car quand on apply on fait une commande declarative le deploiement voit que son nom donc si le modele ne change pas alors aucun pod ne change pour faire ca ona besoin de relancer carrement les pods avec un rollout restart

Ainsi on peut resumer la difference ainsi 
apply : changement de description, kube va dedire ce qu'il faut faire parfois une maj parfois rien, par exemple quand on change la mémoire alors il change direct et redeploie
rollout restart : on force la maj sans rien changer donc on relit la configuration

Kustomize et helm permettent de faire d'automatiser les rollout quand on modifie la ConfigMap

128 represente le exit code donc si on ajoute le 9 du SIGKILL ca veut dire que le container a start mais qu'il a reach le plafond de memoire et qu'on l'a tué. S'il n'avait 

La request c'est ce qui est reservé et garanti kube va faire en sorte de choisir un noeud pour ca et qu'on va lui reserver mais la limit c'est le plafond s'il le depasse il est tué. pour la mémoire pour le cpu on a seulement un ralentissement.


## Jour 6
StatefulSet :
Permet d'avoir des noms de pods stables et choisi selon les besoins par exemple postgres-0 au lieu des noms aléatoires du Deployment
En terme de stockage ona  un volume dédiée par pods qui va le suivre meme quand il est recrée (cf comment ca fonctionnait avec Kubeflow), le demarrage se fait dans l'odre et l'usage du coup plutot pour des base de données ou des files de message
Ainsi le StatefulSet gere vraiment un groupe de pods avec une identité unique.  Plus d'intercheablité c'est important. 
Utile pour les choses stable avec identifiants reseaux inique, pour du stockage persistant, pour les truc ordonnées avec un deploiement graceful et le scale
La stabilité est synonyme de persistence entre les pod qui sont schedule et reschedule

LE stockage repose sur le PVC (PersistentVolumeClaim) aka la demande (j'ai besoin d'un 1Go bro ) et le PV le PersistantVolume le vrai disque qui est offert. En plus on ajoute la StorageClass qui est la facon de creer le disque

Ils ont besoin d'un Headless Service pour l'identié reseau des pods, c'est des services sans load balancer et pas un Single Service IP ca permet de se connecter sur des pods particulier donc des DNS persos.

La difference principale que j'ai remarqué entre le Deployment et le StatefulSet concretement c'est l'unicité des pods quand on les supprime on les recree c'est les memes noms, pas les memes IP ils vont donc act pareil car relié au meme disque, la persistance gravec au connexion avec les pvc et pv.
Les données sont stockés directement au sein du contenur lab-control-plane, si je supprime le cluster bye bye mes données.
Si on met 3 replicas alors faut dupliquer les creations de données 3 fois avec potententiellement une migration, faut gerer les deletes, les updates etc qui va devoir se charger de tout ca en temdps quasi reel? En tout cas pas Kubernetes faut un autre outil un opérateur genre CloudNativePG mais du coup faut pouvoir gerer sauvegarde, réplications etc.

Autre element a noter : 
CreateContainerConfigError peut arriver si on essaye de creer un container sans secret, faire tourner une base peut necessiter un service géré comme Cloud SQL, ce sera surment a creuser a un moment donné
L'addresse IP c'est comme le numero de tel, le dns c'est le nom de contact. Dans le cas d'un service headless, le numero change mais le contact est toujours le meme, dans le cas d'un deployment les deux changent mais grace au service tous les numéros sont redirigés vers le meme

Avec un Service headless, le contact (le nom) reste le même mais son numéro (l'IP du pod) change : le DNS donne directement le numéro du moment. Avec un Service classique devant un Deployment, les pods changent de nom et de numéro, mais on appelle le Service, qui garde le même nom et le même numéro, comme un standard téléphonique qui redirige vers un pod disponible. 