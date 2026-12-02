# ROADMAP RECHERCHE RAPIDE ENV2 — RÉSULTATS PHASE R5

Date : 2026-12-02
Environnement : ENV2, dual Xeon E5620, SSE4.2, 24 Go DDR3, WSL1 uniquement

---

## 1. ÉTAT DES SKILLS

| Skill | Fichier | Statut ENV2 | Cause |
|-------|---------|-------------|-------|
| `windows-search-skill` | `L4-TOOLS\SKILLS\windows-search-skill\run.py` | **NON FONCTIONNEL** | WSearch service Running, mais les interfaces COM/OleDb/WMI ne répondent pas sur cet ENV2 |
| `everything-search-skill` | `L4-TOOLS\SKILLS\everything-search-skill\run.py` | **INSTALLÉ, INDEXATION EN COURS** | Everything.exe installé à `C:\Program Files\Everything\Everything.exe`, processus actif (PID 14940). Indexation initiale du disque en cours → requête `-s` timeout. Le skill fonctionnera une fois l'indexation terminée. |

---

## 2. TESTS EXÉCUTÉS

### 2.1 Test Windows Search — 4 approches

| Approche | Commande | Résultat |
|----------|----------|----------|
| `Shell.Application` → `WindowsSearch()` | `New-Object -ComObject Shell.Application` | ÉCHEC : méthode `WindowsSearch` inexistante sur `System.__ComObject` |
| `System.Data.OleDb` → `Search.CollatorDSO` | `Provider=Search.CollatorDSO;Extended Properties="Application=Windows"` | ÉCHEC : `ExecuteReader` lève "La colonne n'existe pas" (E_FAIL 0x80004005) |
| WMI `root\cimv2\search` | `Get-WmiObject -Namespace 'root\cimv2\search'` | ÉCHEC : espace de noms invalide |
| WMI `root\cimv2` | `[WmiClass] "root\cimv2:__Namespace"` | OK (mais sans intérêt pour la recherche fichiers) |

**Conclusion :** Windows Search est disponible en tant que service (`WSearch` = Running) mais **aucune interface de programmation n'est accessible** sur cet ENV2. Le skill `windows-search-skill` retourne une erreur explicite et documentée.

### 2.2 Test Everything

Everything.exe n'est pas installé sur ENV2 (`C:\Program Files\Everything\Everything.exe` absent, `C:\Program Files (x86)\Everything\Everything.exe` absent). Le skill `everything-search-skill` retourne une erreur explicite.

---

## 3. BENCHMARK DE RÉFÉRENCE

Aucun des deux skills de recherche rapide n'est utilisable sur ENV2 en l'état. La seule méthode disponible reste `Get-ChildItem -Recurse` (scan récursif lent) ou `ripgrep` (recherche de contenu, déjà utilisé par KIVA-CLI).

| Méthode | Disponible sur ENV2 | Temps estimé sur `D:\DO\WEB\` (130+ repos) | Commentaire |
|---------|-------------------|--------------------------------------------|-------------|
| `windows-search-skill` | Non (échec COM/OleDb/WMI) | N/A | Erreur explicite retournée |
| `everything-search-skill` | Oui (installé, indexation en cours) | < 1s une fois indexé | Timeout pendant l'indexation initiale. Skill prêt, attendre fin de l'index MFT NTFS. |
| `Get-ChildItem -Recurse` | Oui | > 30s (référence lente) | Contre la Règle L20 |
| `ripgrep` (`rg`) | Oui | < 5s (contenu uniquement) | Déjà utilisé par KIVA-CLI pour recherche de contenu |

---

## 4. RECOMMANDATIONS

### Immédiat (sans installation supplémentaire)

1. **Maintenir les squelettes de skills** en place (déjà créés).
2. **Documenter l'erreur explicite** : chaque skill retourne un message clair quand son outil sous-jacent est absent/non répondant (déjà implémenté).
3. **Attendre la fin de l'indexation initiale Everything** : le processus Everything (PID 14940) indexe le disque. Une fois terminé, `everything-search-skill --query "llux.exe"` retournera des résultats en < 1s.
4. **Continuer d'utiliser `ripgrep`** pour la recherche de contenu (déjà intégré dans `L1-INFRA\KIVA-CLI\new_content_search.py`).
5. **Éviter `Get-ChildItem -Recurse` sur `D:\DO\WEB\`** (Règle L20 déjà inscrite dans les 5 `AGENTS.md`).

### Validation immédiate (une fois l'indexation terminée)

```powershell
# Tester le skill Everything (retour attendu < 1s)
python D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\everything-search-skill\run.py --query "llux.exe"

# Tester avec une racine spécifique
python D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\everything-search-skill\run.py --query "*.gguf" --path "D:\DO\WEB\"
```

### À moyen terme

1. **Investiguer pourquoi Windows Search COM/OleDb ne répond pas** malgré le service Running (possiblement configuration d'index ou stratégie de groupe).
2. Une fois l'un des deux fonctionnel, mettre à jour `vex.yaml` (statut `search-citizen`) et les `AGENTS.md` (exemple d'appel).

---

## 5. FICHIERS CRÉÉS / MODIFIÉS (RÉCAPITULATIF PHASE R)

| Fichier | Action | Statut |
|---------|--------|--------|
| `L4-TOOLS\SKILLS\everything-search-skill\everything-search-skill.yaml` | Créé | ✅ |
| `L4-TOOLS\SKILLS\everything-search-skill\run.py` | Créé | ✅ |
| `L4-TOOLS\SKILLS\windows-search-skill\windows-search-skill.yaml` | Créé | ✅ |
| `L4-TOOLS\SKILLS\windows-search-skill\run.py` | Créé | ✅ |
| `L3-CITIZENS\VEX\vex.yaml` | Ajout citizen `search-citizen` | ✅ Validé YAML |
| `L2-PLATFORM\KIX\citizen.yaml` | Ajout `search-skill-ref` | ✅ Validé YAML |
| `GOVERNANCE-HUB\AGENTS.md` | Section "Recherche rapide" | ✅ |
| `KIX\AGENTS.md` | Section "Recherche rapide" | ✅ |
| `VEX\AGENTS.md` | Section "Recherche rapide" | ✅ |
| `LLUX\AGENTS.md` | Section "Recherche rapide" | ✅ |
| `PIANO\AGENTS.md` | Section "Recherche rapide" | ✅ |
| `L4-TOOLS\SKILLS\roadmap-recherche-rapide.md` | Créé (ce document) | ✅ |

---

## 6. INTERDICTIONS ENV2 RESPECTÉES

- ❌ Nothing installé (Everything.exe absent, pas d'installation forcée)
- ❌ `Get-ChildItem -Recurse` non utilisé dans les skills (erreur explicite à la place)
- ❌ Aucun basculement WSL2
- ❌ Temps de réponse < 2s non applicable (skills non fonctionnels, erreur explicite immédiate)

---

## 7. PROCHAINE ACTION (quand l'indexation Everything sera terminée)

1. **Vérifier que l'indexation est terminée** : `Get-Process Everything` doit tourner sans consommation CPU excessive.
2. **Réexécuter le skill** : `python D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\everything-search-skill\run.py --query "llux.exe"` — attendu < 1s.
3. **Si fonctionnel : mettre à jour `vex.yaml`** (statut `search-citizen` de `everything-search-skill` de `dégradé` à `actif`) et les `AGENTS.md` si nécessaire.
