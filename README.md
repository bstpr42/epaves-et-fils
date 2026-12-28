# Épaves & Fils

Un jeu de garage en 3D à la première personne, dans le navigateur. On part avec 500 €, on achète une épave, on trouve la panne, on commande la bonne pièce, on répare, on repeint et on livre la voiture au client.

**Jouer : https://bstpr42.github.io/epaves-et-fils/** (ordinateur conseillé)

## Fichiers
- `game.js` : économie, réparation, conduite, tablette, objectifs
- `world.js`, `rues.js` : ville, circulation, arbres, façades, personnages
- `garage.js` : mobilier, outils, affiches, éclairage du garage et le chat Cambouis
- `enligne.js` : salon en ligne avec un code, rôles, poches, équipe (PeerJS, liaison directe entre joueurs)
- `partage.js` : garde le même garage chez tout le monde en n'échangeant que les différences
- `motos.js` : les motos, leurs pièces et leur construction 3D
- `persos.js` : tous les personnages, dont les quinze joueurs tirés au sort
- `cars.js` : modèles, pièces, prix ; charge les carrosseries de `modeles/`
- `pieces.js`, `modeles/` : fabriqués dans Blender avec les scripts de `blender/`
- `sons.js` : tous les sons, préparés par `sons/montage.py`

## Crédits
- Voix et une partie des bruitages : [elevenlabs.io](https://elevenlabs.io), formule gratuite, usage non commercial
- Moteur 3D : [three.js](https://threejs.org) r160, licence MIT (`three.LICENSE.txt`)
- Liaison entre joueurs : [PeerJS](https://peerjs.com) 1.5.5, licence MIT (`peerjs.LICENSE.txt`)
- Polices : Barlow Semi Condensed et Bowlby One, Google Fonts
