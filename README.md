# Cloud City 2177 : fichiers publics du forum

Ce dépôt contient les fichiers que le forum [Cloud City 2177](https://www.cloudcity2177.com) charge depuis [jsDelivr](https://www.jsdelivr.com), un CDN gratuit qui sert les fichiers des dépôts GitHub publics. On y trouve les icônes et les images du forum.

Le travail sur les templates se fait dans un autre dépôt, privé. Ici, ne mettez que des fichiers que n'importe quel visiteur peut voir.

## Les icônes

Le forum n'utilise pas Font Awesome en entier (plus de 2 000 icônes, 180 Ko) mais une version réduite aux icônes dont on se sert (environ 15 Ko). La liste est dans [`icons/liste.txt`](icons/liste.txt).

**Conséquence importante :** une icône qui n'est pas dans la liste ne s'affiche pas sur le forum, ni dans un template, ni dans un message. Il faut donc l'ajouter avant de s'en servir.

### Ajouter une icône (depuis le navigateur, rien à installer)

1. Trouvez le nom de l'icône sur [fontawesome.com/search?ic=free](https://fontawesome.com/search?ic=free). Seules les icônes gratuites (« Free ») marchent. Le nom est celui affiché sous l'icône, par exemple `coins` pour `fa-coins`.
2. Ouvrez [`icons/liste.txt`](icons/liste.txt) sur GitHub et cliquez sur le crayon (« Edit this file »).
3. Ajoutez une ligne avec le nom, par exemple `fa-coins`. Vous pouvez ajouter un commentaire après `#` pour dire où elle sert.
4. Cliquez sur « Commit changes… », écrivez une phrase du genre « Ajout de fa-coins », puis « Commit changes ».
5. Ouvrez l'onglet **Actions** du dépôt. Une tâche « Icônes » démarre ; au bout d'une minute environ, elle passe au vert.
6. Cliquez dessus : le résumé donne la ligne `<link …>` à mettre dans le template **overall_header** du forum (voir plus bas).

Si la tâche devient rouge, cliquez dessus : le message dit quelle ligne pose problème. C'est presque toujours une faute de frappe, ou une icône Pro (payante). Corrigez la ligne dans `liste.txt` et recommencez à l'étape 4.

### Mettre à jour le forum

Chaque nouvelle liste crée une version numérotée (`icones-v1`, `icones-v2`…). Le forum utilise une version précise, pour qu'une modification ici ne change jamais le forum sans qu'on le décide.

1. Admin Forumactif → Affichage → Templates → Général → **overall_header**.
2. Cherchez la ligne qui contient `CloudCity2177/Images@icones-v`.
3. Remplacez-la par la ligne donnée dans le résumé de la tâche (seul le numéro change).
4. Enregistrez, puis vérifiez sur le forum que l'icône s'affiche.

Pensez aussi à reporter la modification dans la copie d'overall_header du dépôt privé.

Revenir en arrière : remettez l'ancien numéro de version dans overall_header. Les anciennes versions restent disponibles.

### Utiliser une icône dans un message

```html
<i class="fa-solid fa-coins"></i>
```

`fa-solid` donne l'icône pleine. `fa-regular` (contour) n'existe en gratuit que pour une partie des icônes : si elle ne s'affiche pas, passez en `fa-solid`. Les icônes de marques (Discord, etc.) s'écrivent `fa-brands fa-discord` et doivent aussi être ajoutées à la liste.

## Les images

Les images du forum sont dans [`img/`](img/) : `img/svg/` pour les SVG, et `img/zupimages/` pour les copies des images hébergées sur zupimages, rangées avec le même chemin que sur zupimages.

Adresse d'une image via jsDelivr :

```
https://cdn.jsdelivr.net/gh/CloudCity2177/Images@<version>/img/<chemin>
```

`<version>` est un numéro de commit ou un tag : comme pour les icônes, on fige la version pour qu'une modification ici ne change jamais le forum sans qu'on le décide. Pour ajouter une image, déposez-la dans `img/` (sur GitHub : « Add file » → « Upload files »), puis utilisez l'adresse avec le numéro du nouveau commit.

## Travailler depuis Windows (facultatif)

Pour ajouter une icône, le navigateur suffit. Si vous préférez avoir les fichiers sur votre PC :

1. **Installer [GitHub Desktop](https://desktop.github.com)** et vous connecter avec votre compte GitHub. Il installe Git avec lui.
2. **Récupérer le dépôt** : File → Clone repository → choisissez `CloudCity2177/Images` → choisissez un dossier, par exemple `Documents\GitHub\Images`.
3. **Voir l'état du dépôt dans l'Explorateur de fichiers** (Windows 11 à jour) : Paramètres → Système → Avancé → « Explorateur de fichiers + contrôle de version » → ajoutez le dossier du dépôt. L'Explorateur affiche alors la branche, le dernier commit et les fichiers modifiés. Cette intégration sert à voir où on en est ; l'envoi des modifications se fait dans GitHub Desktop.
4. **Modifier** `icons\liste.txt` avec le Bloc-notes (ou n'importe quel éditeur), puis enregistrer.
5. **Envoyer** : dans GitHub Desktop, le fichier apparaît dans « Changes ». Écrivez un résumé en bas à gauche (« Ajout de fa-coins »), cliquez sur « Commit to main », puis sur « Push origin » en haut.
6. Suivez ensuite les étapes 5 et 6 de « Ajouter une icône ».

Avant de modifier quoi que ce soit, cliquez sur « Fetch origin » (puis « Pull » s'il le propose) pour récupérer les changements faits par les autres.

## Pour les curieux

- `icons/build.py` télécharge Font Awesome Free (version fixée dans le script), garde uniquement les icônes de la liste et écrit le résultat dans `icons/dist/`. On peut le lancer à la main : `pip install fonttools brotli` puis `python3 icons/build.py`.
- `.github/workflows/icones.yml` lance ce script à chaque modification de la liste, enregistre le résultat et crée le numéro de version.
- Licences : icônes Font Awesome Free sous CC BY 4.0, polices sous SIL OFL 1.1, code sous MIT (voir [fontawesome.com/license/free](https://fontawesome.com/license/free)).
