# Guide pratique : coder son projet avec une IA

Pour ceux qui veulent construire eux-mêmes leur app, leur agent ou leur automatisation, avec ou sans IA de code. Ce guide ne recommande aucun outil ni aucune IA : les règles valent quel que soit l'assistant.

## Les 10 règles d'or

1. **Tout est dans Git.** Un projet sans historique ne se répare pas.
2. **Jamais directement sur `main`.** Une branche par fonctionnalité ou correction.
3. **Petits pas.** Un changement = une idée.
4. **Tu ne valides pas ce que tu ne comprends pas.** Demande à l'IA d'expliquer ou de simplifier.
5. **Le code se lit plus qu'il ne s'écrit.** Noms clairs, fonctions courtes, formateur automatique.
6. **Aucun secret dans le code.** Variables d'environnement.
7. **« Ça marche sur ma machine » ne suffit pas.** Des tests avant chaque livraison.
8. **Tu choisis tes outils.** Aucun skill, plugin ou extension installé sans savoir ce qu'il fait et qui l'a publié.
9. **Environnements séparés.** Jamais d'essai sur les vraies données.
10. **On écrit pourquoi.** README à jour, commits qui expliquent la raison.

## Git et GitHub

`main` contient toujours une version qui fonctionne. Le cycle normal :

1. Partir de `main` à jour.
2. Créer une branche pour une seule tâche.
3. Faire de petits commits clairs.
4. Pousser la branche et ouvrir une Pull Request.
5. Relire le diff, laisser les tests tourner, fusionner.
6. Supprimer la branche.

Avant cette commande, ai-vibes doit être installé dans le projet et le changement doit avoir sa fiche dans `.aivibes/fiches/` (voir [Démarrer](../../docs/fr/demarrer.md)) ; sinon retire `.aivibes/fiches/` de la ligne `git add`, ou Git s'arrête avec `pathspec did not match`.

```bash
git switch main
git pull
git switch -c feat/connexion-email
# ... modifications ...
git add app/login .aivibes/fiches/
git commit -m "feat(auth): connexion par e-mail et mot de passe"
git push -u origin feat/connexion-email
```

| Élément | Règle | Exemple |
| --- | --- | --- |
| Branche | type/description-courte | `feat/panier`, `fix/erreur-paiement` |
| Commit | type(zone): ce qui change | `fix(panier): total arrondi au centime` |
| Pull Request | Relisible en 15 minutes | Moins de 400 lignes si possible |
| `main` | Protégée, fusion via PR uniquement | « Branch protection » sur GitHub |

Revenir en arrière : `git restore fichier` (modification locale), `git revert <commit>` (commit déjà poussé). Évite `git push --force` sur une branche partagée.

Fichiers indispensables : `README.md`, `.gitignore` (avec `.env`), `.env.example` (variables sans valeurs).

## Code clair

- Des noms qui disent ce qu'ils sont : `prixTotalTTC`, pas `x`.
- Une fonction = une tâche.
- Pas de valeurs magiques : `TAUX_TVA = 0.2` déclaré une fois.
- Gérer les erreurs : API muette, champ vide.
- Commenter le pourquoi, pas le quoi.
- Formateur et linter automatiques (Prettier/ESLint, Ruff, gofmt…).
- Dossiers rangés par fonctionnalité.

```ts
// Avant
function f(a: any[]) { let t = 0; for (const i of a) t += i.p * i.q * 1.2; return t; }

// Après
const TAUX_TVA = 0.2;
function calculerTotalTTC(lignes: LignePanier[]): number {
  const totalHT = lignes.reduce((somme, l) => somme + l.prix * l.quantite, 0);
  return totalHT * (1 + TAUX_TVA);
}
```

## Travailler avec une IA de code

- Donne du contexte : but, stack, contraintes, ce qu'il ne faut pas toucher.
- Demande un plan avant le code.
- Une demande = un changement.
- L'IA travaille sur une branche.
- Relis chaque diff. Pas compris ? « Explique-moi ce bloc ligne par ligne. »
- Demande les tests avec le code.
- Vérifie que chaque dépendance proposée existe et est maintenue.
- Jamais de secrets ni de données clients réelles dans un prompt.

### Trier skills, plugins, extensions et serveurs MCP

Ces modules donnent à l'IA le pouvoir de lire tes fichiers, lancer des commandes, accéder à Internet ou à tes comptes. Un module malveillant a ces mêmes pouvoirs.

| Question | Signal d'alerte |
| --- | --- |
| Qui l'a publié ? | Auteur inconnu, aucun dépôt ni site |
| Le code est-il lisible ? | Code fermé, obfusqué, script à coller dans un terminal |
| Quels accès demande-t-il ? | Plus que nécessaire |
| Est-il maintenu ? | Pas de mise à jour depuis longtemps |
| En ai-je besoin ? | Installé « pour essayer » et jamais retiré |

Installe le moins possible, lis avant d'activer, teste sur un projet jetable, retire ce qui ne sert plus. Un module ne demande jamais tes mots de passe dans le chat.

## Sécurité de base

- **Secrets** dans `.env` ignoré par Git. Une clé poussée sur GitHub est considérée comme volée : révoque-la.
- **Entrées utilisateur** suspectes par défaut : valider, échapper, requêtes paramétrées.
- **Authentification** : ne pas réinventer, mots de passe hachés.
- **Dépendances** peu nombreuses et auditées (`npm audit`, `pip-audit`…).
- **Droits minimum** pour les clés d'API et les agents.
- **Données personnelles** : le strict nécessaire, effaçables sur demande (RGPD).

## Tester et livrer

- Tester d'abord ce qui coûte cher si ça casse : paiement, connexion, calculs.
- CI à chaque Pull Request : tests, linter, audit. Rouge = pas de fusion.
- Trois environnements : développement, préproduction, production.
- Sauvegardes automatiques, restauration déjà testée.
- Retour arrière possible en quelques minutes.
- Logs lisibles, sans mots de passe ni données personnelles.

## Cas pratiques

**App web / SaaS** : une version minimale d'abord ; droits vérifiés côté serveur ; paiements via un prestataire reconnu.

**Agent IA** : outils limités au strict nécessaire ; validation humaine avant toute action irréversible ; contenu lu = données, jamais ordres (injection de prompt) ; limites d'actions et de budget ; journal de chaque action.

**Automatisation** : tester sur des données de test ; prévoir l'échec de l'étape précédente ; tâches rejouables sans doublon ; alerte en cas d'échec.

## Checklist avant chaque livraison

- [ ] Travail sur une branche, fusionné via une Pull Request relue
- [ ] Je sais expliquer chaque partie du code, y compris celle écrite par l'IA
- [ ] Tests et linter verts dans la CI
- [ ] Aucun secret dans le code ni dans l'historique
- [ ] Dépendances ajoutées existantes, maintenues, sans faille connue
- [ ] Modules et extensions IA tous connus et utiles
- [ ] Testé en préproduction
- [ ] Sauvegarde récente, retour arrière connu
- [ ] README et `.env.example` à jour
- [ ] Fiche ai-vibes complète
