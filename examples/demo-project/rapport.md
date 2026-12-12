# Rapport ai-vibes — 10 fichier(s) de code

Ce rapport dit quelles vérifications ont eu lieu. Il ne certifie pas que le code est sûr.

```
🟢 Relu par un humain       2  ██
🟡 Vérifié par outils       2  ██
🟠 Déclaré                  1  █
🔴 Non vérifié              5  █████
```

| Fichier | Origine | Niveau | Pourquoi |
| --- | --- | --- | --- |
| `app/api/login/route.ts` | IA | 🟢 Relu par un humain | relu en entier par 2 personnes, 1 test(s), à jour |
| `tests/login.test.ts` | IA | 🟢 Relu par un humain | relu en entier par 2 personnes, 1 test(s), à jour |
| `lib/cart.ts` | Mixte | 🟡 Vérifié par outils | 1 test(s) et scans, revue TODO |
| `tests/cart.test.ts` | Mixte | 🟡 Vérifié par outils | 1 test(s) et scans, revue TODO |
| `components/Header.tsx` | IA | 🟠 Déclaré | pas de test listé |
| `lib/date-utils.js` | Copié (source inconnue) | 🔴 Non vérifié | copié, source inconnue |
| `lib/legacy.js` | Inconnue | 🔴 Non vérifié | eval() exécute n'importe quel texte comme du code |
| `lib/session.ts` | IA | 🔴 Non vérifié | counter-review by a second developer required (critical card) |
| `scripts/deploy.sh` | Aucune fiche | 🔴 Non vérifié | aucune fiche ne couvre ce fichier |
| `tests/session.test.ts` | IA | 🔴 Non vérifié | counter-review by a second developer required (critical card) |

## Constats

| Gravité | Règle | Fiche | Fichier | Message |
| --- | --- | --- | --- | --- |
| error | `builtin/second-review` | 2026-12-02-session.yaml |  | counter-review by a second developer required (critical card) |
| warning | `builtin/pending-review` | 2026-12-04-cart.yaml |  | human review not filled in (review.by / review.date) |
| warning | `builtin/pending-review` | 2026-12-06-date-utils.yaml |  | human review not filled in (review.by / review.date) |
| warning | `builtin/copied-source` | 2026-12-06-date-utils.yaml |  | copied code from an unknown source |
| info | `builtin/copied-source` | 2026-12-06-date-utils.yaml |  | license of the copied code is unknown |
| warning | `builtin/pending-review` | 2026-12-07-legacy.yaml |  | human review not filled in (review.by / review.date) |
| error | `pas-de-eval` | 2026-12-07-legacy.yaml | lib/legacy.js | eval() exécute n'importe quel texte comme du code |

6 fiche(s), 13 règle(s) actives, 2 erreur(s), 4 avertissement(s).
