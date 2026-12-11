# Procedure de verification WAL 0x243

## Avant chaque commit
python scripts/verify_wal_sha256.py
if ( -ne 0) {
    Write-Error "WAL integrity violation — commit bloqué"
    exit 1
}

## Apres rotation sequentielle
1. Verifier WAL avant rotation (RC=0)
2. Effectuer la rotation (stop/start sessions AM)
3. Verifier WAL apres rotation (RC=0)
4. Committer WAL/0x243.log avec trace de rotation

## Apres injection callback V9.10
1. Ecrire le fichier JSON dans .kilo/session_callbacks/
2. Verifier WAL (RC=0)
3. Le couloir destinataire lit le callback et confirme

## Indicateurs de succes
- RC=0 ou [G-PROOF] OK — sceaux WAL coherents
- F=0.0 (zero friction)
- H=0.0 (zero entropie)
