# LE MONDE SOUS NOS PIEDS - état de production

Long-métrage d'animation 2D vectorielle (SVG), 95 minutes, 1920x1080, 24 im/s, français.

## Décisions techniques (alignées sur les contraintes)

| Domaine | Outil prévu | Réalité sur cette machine | Choix retenu |
|---|---|---|---|
| Voix | Piper TTS | Piper 2023.11.14-2 Windows + voix FR `gilles` (H) et `mls` (F) | Piper TTS local |
| Lip-sync | Rhubarb Lip Sync | Rhubarb 1.14.0 Windows (download) | Rhubarb sur chaque réplique |
| Animation | SVG/HTML/JS | Chrome + Playwright disponibles | Moteur SVG + timeline JS |
| Rendu | capture navigateur | ~180-380 ms/image à 1080p | rendu par scène, parallélisé |
| Montage | FFmpeg | FFmpeg 9.1 (libx264, rubberband) | FFmpeg |
| Musique | LMMS | LMMS absente | musique originale **synthétisée** par un moteur Python (instruments synthétiques) |
| Bruitages | CC0 | Freesound nécessite compte | bruitages **synthétisés** (CC0, générés localement) |
| Montage audio | Audacity | Audacity absente (éditeur GUI) | mixage par FFmpeg (équivalent en ligne de commande) |

Les contraintes matérielles/logicielles absentes sont remplacées par une solution locale gratuite, comme demandé.

## Livrables

- `index.html` : lecteur du film (SVG par scènes, timeline synchronisée)
- `src/` : moteur, scénario, scènes
- `characters/`, `backgrounds/`, `effects/` : bibliothèques SVG
- `audio/`, `music/`, `voices/` : bande-son
- `subtitles/` : sous-titres SRT/VTT
- `exports/FILM_FINAL.mp4` : film final 1920x1080 24 im/s avec son

## Étapes

- [x] Installation des outils (FFmpeg, Piper, Rhubarb)
- [ ] Scénario (15 séquences, 95 min)
- [ ] Bible graphique des personnages
- [ ] Décors
- [ ] Dialogues (TTS)
- [ ] Lip-sync
- [ ] Musique
- [ ] Bruitages
- [ ] Scènes animées
- [ ] Rendu
- [ ] Mixage
- [ ] Export MP4
- [ ] Push GitHub
