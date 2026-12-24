# Build Windows standalone

GPTpython peut être construit comme application Windows autonome avec PyInstaller.

## Build local

```bash
pip install pyinstaller
pyinstaller packaging/gptpython.spec
```

L'exécutable est généré dans :

```
dist/GPTpython.exe
```

Le build utilise le mode graphique Qt sans console Windows.

Cette étape prépare la future génération d'un installeur Windows complet.
