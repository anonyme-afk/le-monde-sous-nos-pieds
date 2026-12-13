#!/usr/bin/env python3
"""LE MONDE SOUS NOS PIEDS - scénario complet, structuré en séquences.

Source unique de vérité : séquences, répliques (personnage, texte, émotion),
et moments visuels silencieux (beats) qui remplissent les durées de jeu.

Unités d'une séquence, dans l'ordre :
  L(qui, texte, émotion)  -> une réplique (voix générée)
  B(kind, secondes, note) -> un moment visuel sans parole (musique/bruitage)
"""
import json, os

CHARS = {"ELIAS": "elias", "VIKTOR": "viktor", "ANNA": "anna", "SOREN": "soren", "NARRATEUR": "narrateur"}

_lines = []
_seq = [0]
_units = []


def L(who, text, emotion="neutral", pause=0.45):
    _seq[0] += 1
    lid = f"{who[:3]}_{_seq[0]:04d}"
    line = dict(id=lid, char=CHARS[who], speaker=who, text=text, emotion=emotion, pause=pause)
    _lines.append(line)
    _units.append(dict(kind="line", id=lid))


def B(kind, seconds, note=""):
    _units.append(dict(kind="beat", beat=kind, seconds=seconds, note=note))


def N(text, emotion="mysterious", pause=0.6):
    L("NARRATEUR", text, emotion, pause)


SEQUENCES = []


def SEQ(id, title, act, bg, cast, fn):
    global _units
    _units = []
    fn()
    SEQUENCES.append(dict(id=id, title=title, act=act, bg=bg, cast=cast, units=list(_units)))


# =====================================================================
# ACTE I - HAMBOURG, 1889
# =====================================================================
def s1():
    N("Hambourg, 1889. Le fleuve Elbe roule encore sa brume vers la mer.")
    B("vista", 9, "brume sur le port, grues endormies")
    N("Sur les quais, les grues dorment debout, et les navires rêvent d'horizons.")
    B("action", 6, "Elias court sur le quai, casquette à la main")
    L("ELIAS", "Plus haut. Encore un peu plus haut.", "determined")
    L("ELIAS", "Si je lâche maintenant, ça tombe dans l'eau et je perds la journée.", "worried")
    L("ELIAS", "Et peut-être aussi mon poste d'apprenti. Mais ça, c'est un détail.", "worried")
    B("action", 7, "le filet est remonté, lourd et fumant")
    N("Le filet remonta lentement, chargé de vase, de cordages et d'une étrange lueur.")
    L("ELIAS", "Attends... qu'est-ce que c'est que ça ?", "curious")
    B("detail", 5, "gros plan sur le fragment lumineux")
    L("ELIAS", "Ce n'est pas une pierre. Ça brille comme une braise froide.", "curious")
    L("ELIAS", "Ça pèse trois fois plus que ça devrait, et pourtant c'est léger.", "curious")
    B("vista", 8, "le port au lever du soleil")
    L("ELIAS", "Le professeur va vouloir le voir. Il va vouloir le voir avant tout le monde.", "determined")
    N("Elias serra le fragment contre sa veste, et la brume de Hambourg parut s'écarter d'un pas.")
    B("action", 8, "Elias traverse les quais en courant, entre les cordages")


def s2():
    N("Le laboratoire sentait l'huile, la poussière et le génie un peu rancuni.")
    B("vista", 8, "intérieur du laboratoire, bobines qui tournent")
    L("VIKTOR", "Pose-le sur la table. Doucement. Ce n'est pas un pain.", "angry")
    L("ELIAS", "Il est chaud, professeur. Il est chaud alors que l'eau est glaciale.", "curious")
    L("VIKTOR", "Évidemment qu'il est chaud. Tout ce qui vit est chaud.", "determined")
    B("detail", 7, "Viktor examine le fragment à la loupe")
    L("VIKTOR", "Regarde. Regarde la gravure. Ce n'est pas une pierre, Elias. C'est une serrure.", "awe")
    L("ELIAS", "Une serrure ? Pour quelle porte ?", "curious")
    L("VIKTOR", "Pour la seule porte qui compte : celle sous nos pieds.", "mysterious")
    B("vista", 10, "Viktor devant ses cartes, obsession manifester")
    L("VIKTOR", "Vingt ans que je la cherche. Vingt ans qu'on me rit au nez, qu'on m'appelle le vieux fou du port.", "sad")
    L("VIKTOR", "Ils riront moins quand je ramènerai la preuve.", "determined")
    L("ELIAS", "Et... on la ramène, la preuve ?", "worried")
    L("VIKTOR", "Nous partons à l'aube. Tu as six heures pour dormir et six heures pour t'en vouloir.", "determined")
    L("ELIAS", "Six heures pour dormir, alors. J'en prends trois.", "curious")
    L("VIKTOR", "Fais ce que tu veux. Mais demain, tu portes les caisses.", "angry")
    N("Cette nuit-là, dans le laboratoire, la bobine de cuivre tourna encore toute seule.")
    B("detail", 6, "la bobine tourne seule dans la nuit")


def s3():
    N("La vieille bibliothèque du port gardait des livres qu'aucune main n'avait ouverts depuis un siècle.")
    B("vista", 9, "allée de la bibliothèque, poussière dans la lumière")
    L("ANNA", "Vous êtes en retard de quatre-vingt-dix-neuf ans, professeur.", "neutral")
    L("VIKTOR", "Lindqvist. Toujours aussi charmante.", "angry")
    L("ANNA", "Toujours aussi exacte. La carte que vous cherchez est ici. J'ai passé trois nuits dessus.", "determined")
    L("ELIAS", "Vous l'avez trouvée ?", "awe")
    L("ANNA", "J'ai trouvé ce qu'elle décrit. C'est différent. Il y a un glacier, une faille, et trois mots qui reviennent.", "determined")
    B("detail", 6, "la carte au chandelier")
    L("ANNA", "« Sous nos pieds ». Ce n'est pas une légende de marin, Elias. C'est une entrée.", "mysterious")
    L("VIKTOR", "Je le savais. Je le savais depuis le premier jour.", "awe")
    L("ANNA", "Vous saviez le premier jour. Moi j'ai les preuves du troisième. C'est mieux.", "determined")
    L("ELIAS", "Pourquoi vous venez avec nous ? Vous n'avez pas l'air d'aimer les aventures.", "curious")
    L("ANNA", "Je n'aime pas les aventures. J'aime les cartes qui mentent, et elles ne mentent jamais deux fois de la même façon.", "calm")
    L("VIKTOR", "Nous partirons avec ou sans votre approbation, mademoiselle.", "angry")
    L("ANNA", "Bien sûr. Mais vous partirez avec mes bottes, et c'est ça qui vous sauvera la vie.", "determined")
    N("La bibliothécaire éteignit les chandelles. La carte, elle, continuait de luire.")
    B("detail", 7, "la carte brille dans le noir")


def s4():
    N("Au matin, le Vaele attendait au quai, chargé de caisses, de cordes et d'une inquiétude ancienne.")
    B("vista", 10, "le navire au quai, voiles repliées")
    L("SOREN", "Le bateau s'appelle Vaele. Il veut dire la vigie. Ne le lui manquez pas de respect.", "calm")
    L("VIKTOR", "Capitaine, nous payons pour le passage jusqu'à la côte. Le reste ne vous regarde pas.", "angry")
    L("SOREN", "Tout ce qui monte sur mon pont me regarde, professeur. Même ce que je ne comprends pas.", "calm")
    L("ELIAS", "Capitaine... vous êtes déjà allé si loin, au nord ?", "curious")
    L("SOREN", "Je suis allé quelque part, gamin. Revenir, ça a été le plus dur.", "mysterious")
    L("ANNA", "Il y a des courants étranges dans cette mer. Vos cartes le disent aussi.", "neutral")
    L("SOREN", "Les cartes disent ce qu'on a osé écrire. La mer, elle, écrit tous les jours.", "calm")
    B("action", 8, "départ du navire, cordages, voiles qui se gonflent")
    L("ELIAS", "On reviendra, capitaine ?", "worried")
    L("SOREN", "On reviendra. Ou on ira ailleurs. Les deux sont des voyages.", "calm")
    N("Le Vaele quitta le port avec la marée, et Hambourg rétrécit derrière lui comme un souvenir.")
    B("vista", 10, "Hambourg s'éloigne, eau qui file le long de la coque")


def s5():
    N("Trois jours plus tard, le ciel se retourna comme un drap.")
    B("storm", 10, "mer démontée, pluie, mât qui plie")
    L("SOREN", "Tout le monde en bas ! Professeur, votre boîte, elle flotte ?", "urgent")
    L("VIKTOR", "Ma boîte contient vingt ans de ma vie !", "afraid")
    B("storm", 8, "la boîte glisse sur le pont")
    L("ELIAS", "Professeur, la boîte ! Elle glisse !", "urgent")
    L("ANNA", "Elias, tiens la corde ! Ne regarde pas la vague !", "urgent")
    L("ELIAS", "Je ne la regarde pas ! Je la sens, c'est déjà assez !", "afraid")
    L("SOREN", "Accroche-toi à ce que tu aimes, gamin, et laisse le reste partir !", "urgent")
    B("storm", 9, "la vague passe, le mât se plie")
    N("La vague passa. Le mât se plia. Le Vaele, lui, ne rompit pas.")
    L("SOREN", "On entre à Vik. Le port est petit, mais il tient encore debout.", "calm")
    L("ELIAS", "On a perdu une caisse. La plus lourde.", "sad")
    L("VIKTOR", "Une caisse. Pas la boîte. Une caisse, ça se remplace.", "determined")
    L("ANNA", "Non, professeur. Pas celle-là. Celle-là contenait vos cartes.", "worried")
    L("VIKTOR", "...Mes gravures. Mes relevés. Vingt ans de papier.", "sad")
    L("ANNA", "J'ai les copies. Trois nuits, professeur. Vous vous souvenez ?", "determined")
    B("vista", 10, "arrivée au village islandais, lanternes dans la neige")
    N("Le village islandais les accueillit avec des lanternes, du silence et de la soupe chaude.")
    L("SOREN", "Ici, on ne demande pas ce qu'on cherche. On demande ce qu'on laisse derrière soi.", "calm")
    L("ELIAS", "Et vous, qu'est-ce que vous avez laissé ?", "curious")
    L("SOREN", "Une promesse que je n'ai pas tenue. Je finirai bien par la tenir.", "mysterious")
    L("ANNA", "Capitaine... cette promesse, elle est au nord ?", "worried")
    L("SOREN", "Elle est en dessous. Et elle m'attend depuis longtemps.", "mysterious")
    B("vista", 8, "feu de bois, neige, village endormi")


SEQ("S1", "Le port de Hambourg", 1, "port_hamburg", ["elias"], s1)
SEQ("S2", "Le laboratoire du professeur", 1, "labo", ["elias", "viktor"], s2)
SEQ("S3", "La bibliothèque ancienne", 1, "bibliotheque", ["elias", "viktor", "anna"], s3)
SEQ("S4", "Le départ du navire", 1, "port_hamburg", ["elias", "anna", "soren"], s4)
SEQ("S5", "La tempête et le village", 1, "port_hamburg", ["elias", "viktor", "anna", "soren"], s5)

# =====================================================================
# ACTE II - LA DESCENTE
# =====================================================================


def s6():
    N("Les montagnes se dressaient derrière Vik comme des vieillards patients.")
    B("vista", 10, "montagnes, neige, marche en file")
    L("ANNA", "La faille est à trois kilomètres, derrière cette crête. La carte dit qu'elle respire.", "determined")
    L("ELIAS", "Une faille qui respire ?", "curious")
    L("ANNA", "Toutes les failles respirent, Elias. C'est l'air qui descend qui nous intéresse.", "calm")
    L("VIKTOR", "Le fragment est froid depuis hier. Il sait qu'il rentre chez lui.", "mysterious")
    L("SOREN", "Le glacier ne pardonne pas l'orgueil. Marchez où je marche.", "calm")
    B("climb", 8, "ascension du glacier, crampons, corde")
    L("ELIAS", "Capitaine, vous avez déjà passé cette crevasse ?", "curious")
    L("SOREN", "Une fois. J'avais ton âge, et j'étais plus bête.", "mysterious")
    L("ANNA", "Attention ! La neige blanchit, elle est pourrie !", "urgent")
    B("climb", 7, "Elias glisse, Soren le rattrape")
    L("ELIAS", "Vous m'avez attrapé par le col.", "afraid")
    L("SOREN", "Je t'ai attrapé par le manteau. Tu tomberas plus vite que lui.", "calm")
    N("La fissure s'ouvrit dans la glace, bleue, énorme, comme une bouche arrondie par l'étonnement.")
    B("vista", 10, "la faille bleue s'ouvre dans la glace")
    L("VIKTOR", "Là. Regardez. Ce n'est pas de la glace, c'est une porte.", "awe")
    L("ANNA", "C'est une entrée. Ce n'est pas la même chose que sortir.", "worried")
    L("ELIAS", "On repartira par où ? ", "worried")
    L("SOREN", "On repartira. C'est tout ce que le capitaine promet.", "calm")
    L("VIKTOR", "La corde. On descend maintenant.", "determined")
    B("descent", 10, "descente dans la faille, corde, torches")


def s7():
    N("Sous la glace, le monde changea de règles.")
    B("vista", 10, "galerie rocheuse immense, torches minuscules")
    L("ELIAS", "C'est grand. C'est trop grand. Ma lampe ne fait que trois mètres.", "awe")
    L("ANNA", "C'est normal. La lumière a peu d'ambition.", "calm")
    B("walk", 8, "marche dans la galerie, ombres qui grandissent")
    L("VIKTOR", "Écoutez. Vous entendez ? Ce n'est pas un écho. Un écho revient plus faible.", "curious")
    L("ELIAS", "...Il revient plus fort.", "afraid")
    L("SOREN", "Reste près de moi, gamin. Et ne tire pas sur la corde.", "calm")
    L("ANNA", "Regardez le sol. Des traces. Quelqu'un est passé ici. Quelque chose est passé ici.", "worried")
    L("ELIAS", "Des traces de pieds ?", "curious")
    L("ANNA", "Des traces de pieds qui n'ont que trois doigts, Elias.", "worried")
    B("detail", 6, "empreintes à trois doigts dans la poussière")
    L("VIKTOR", "Trois doigts, et une démarche de bipède. C'est une créature intelligente.", "curious")
    L("SOREN", "Ou une créature qui aime bien marcher. Restons humbles, professeur.", "calm")
    N("Une goutte tomba de la voûte, et le son mit longtemps, très longtemps, à revenir.")
    B("detail", 6, "goutte qui tombe, écho interminable")


def s8():
    N("Puis la galerie s'ouvrit, et personne n'osa dire un mot pendant dix secondes.")
    B("vista", 12, "la cathédrale de cristaux se révèle")
    L("ELIAS", "C'est... c'est une église ?", "awe")
    L("ANNA", "C'est mieux qu'une église. C'est une ville qui a poussé comme un jardin.", "awe")
    L("VIKTOR", "Le fragment ! Regardez-le ! Il chante !", "awe")
    L("SOREN", "Ce n'est pas un chant. C'est quelqu'un qui parle très lentement.", "mysterious")
    L("ELIAS", "Qui ?", "afraid")
    L("ANNA", "Le monde. Ce monde-là. Il nous a sentis arriver.", "mysterious")
    B("vista", 10, "traversée de la cathédrale, éclats qui flottent")
    L("VIKTOR", "Vingt ans. Vingt ans, et c'est là. C'est là depuis toujours.", "sad")
    L("ELIAS", "Professeur... vous pleurez ?", "curious")
    L("VIKTOR", "Je regarde, Elias. C'est la même chose.", "sad")
    L("ANNA", "Le cœur de cristal bat. Il bat exactement comme un cœur.", "awe")
    L("SOREN", "Ne le touchez pas. On ne touche pas un cœur qui dort.", "worried")
    N("Le cœur de cristal pulsait, et à chaque pulsation, l'eau du lac répondait une note plus basse.")
    B("detail", 8, "le cœur de cristal pulse")
    L("ELIAS", "Il y a une inscription, sous le cœur. Ce sont des mots ?", "curious")
    L("ANNA", "C'est une écriture. Et elle ressemble à celle de la carte.", "awe")
    L("VIKTOR", "Laissez-moi voir. Laissez-moi voir !", "urgent")
    B("walk", 6, "ils passent sous la voûte, éclats lumineux")


def s9():
    N("Plus loin, la roche se couvrit de mousse, et la mousse de chaleur.")
    B("vista", 9, "jungle souterraine, fougères géantes")
    L("ELIAS", "Il y a des fougères. Des fougères grosses comme des maisons.", "awe")
    L("ANNA", "Restez sur le sentier. La lumière attire, la lumière ment parfois.", "determined")
    L("VIKTOR", "Écartez-vous !", "urgent")
    B("creature", 8, "une créature émerge des fougères")
    L("ELIAS", "C'est quoi, ça ?!", "afraid")
    L("ANNA", "Ne cours pas. Marche à reculons. Lentement.", "urgent")
    L("SOREN", "Gamin, attrape cette liane. Maintenant !", "urgent")
    B("action", 7, "Elias grimpe à la liane")
    L("ELIAS", "Il m'a frôlé ! Il m'a frôlé le bras !", "afraid")
    L("SOREN", "On ne frôle pas une bête, Elias. On lui échappe. C'est déjà beaucoup.", "calm")
    L("ANNA", "Regardez sa patte. Elle a peur de nous aussi. Elle protège quelque chose.", "curious")
    L("VIKTOR", "Elle protège le passage. Ce qui protège mène quelque part.", "determined")
    B("creature", 8, "la créature recule, disparaît dans la végétation")
    L("ELIAS", "Elle est partie ?", "afraid")
    L("SOREN", "Elle est partie. Ne la remercie pas, elle reviendrait.", "calm")
    L("ANNA", "Elias... ton bras. Tu saignes ?", "worried")
    L("ELIAS", "Non. Je... je tremble, c'est tout.", "worried")
    L("ANNA", "Alors tremble. C'est un bon signe. Ça veut dire que tu es encore vivant.", "calm")
    B("walk", 7, "le groupe avance dans la jungle")


def s10():
    N("Après la jungle, tout devint calme, et le calme fut presque plus inquiétant.")
    B("vista", 10, "forêt luminescente, spores qui flottent")
    L("ELIAS", "On dirait que les champignons respirent.", "curious")
    L("ANNA", "C'est de la phosphorescence. C'est beau et c'est chimique.", "calm")
    L("ELIAS", "Ça peut être les deux.", "happy")
    L("ANNA", "...Oui. Ça peut être les deux.", "calm")
    B("walk", 7, "traversée de la forêt luminescente")
    L("VIKTOR", "Il y a un lac. Et au milieu du lac, une passerelle.", "curious")
    L("SOREN", "Ne touchez pas l'eau. Elle est trop calme.", "worried")
    L("ELIAS", "Capitaine, vous avez peur ?", "curious")
    L("SOREN", "J'ai peur de la chose qui a rendu l'eau si calme. C'est différent.", "calm")
    B("vista", 9, "le lac souterrain, reflets impossibles")
    L("ANNA", "Elias. Si on ne remonte pas... vous écrirez ce qu'on a vu ?", "worried")
    L("ELIAS", "On remontera. Et on écrira ensemble.", "determined")
    L("ANNA", "Je voulais entendre ça.", "happy")
    L("VIKTOR", "La passerelle est vieille. Elle tiendra si vous ne sautez pas.", "determined")
    L("SOREN", "Alors personne ne saute.", "calm")
    N("L'eau reflétait un ciel qui n'existait pas, et personne n'osa le dire tout haut.")
    B("detail", 7, "reflet du lac, visages penchés")


def s11():
    N("Le lac s'élargit. Puis le lac devint une mer, et la mer devint une horreur majestueuse.")
    B("vista", 11, "l'océan intérieur, immense")
    L("ELIAS", "C'est un océan. Sous nos pieds, il y a un océan.", "awe")
    L("ANNA", "Il y a des coquillages dans la pierre. Ce paysage a été un rivage. Il y a très longtemps.", "awe")
    L("VIKTOR", "Des millions d'années. Et une clé de métal qui chante à mon poignet.", "mysterious")
    B("boat", 9, "la barque glisse sur l'eau noire")
    L("SOREN", "Regardez les falaises. Les escaliers sont taillés. Ce n'est pas naturel.", "curious")
    L("ELIAS", "Ils sont montés par là. Les gens de la carte. Ils sont montés par là.", "determined")
    L("ANNA", "Elias, si tu as raison, il y a quelqu'un vivant en haut.", "worried")
    L("ELIAS", "J'espère. J'espère vraiment.", "afraid")
    L("SOREN", "Ramez. Et regardez l'eau, pas la falaise.", "calm")
    L("VIKTOR", "Pourquoi l'eau ?", "curious")
    L("SOREN", "Parce que ce qui vit dans l'eau nous regarde aussi.", "mysterious")
    B("boat", 8, "quelque chose passe sous la barque")
    N("La barque les porta sur l'eau noire, et les falaises grandirent jusqu'à manger le ciel de pierre.")
    B("climb", 8, "escaliers taillés dans la falaise")


SEQ("S6", "Les montagnes et le glacier", 2, "grotte", ["elias", "viktor", "anna", "soren"], s6)
SEQ("S7", "Les galeries rocheuses", 2, "grotte", ["elias", "viktor", "anna", "soren"], s7)
SEQ("S8", "La cathédrale de cristaux", 2, "cathedrale_cristaux", ["elias", "viktor", "anna", "soren"], s8)
SEQ("S9", "La jungle préhistorique", 2, "jungle", ["elias", "viktor", "anna", "soren"], s9)
SEQ("S10", "La forêt luminescente", 2, "foret_lumineuse", ["elias", "anna", "viktor", "soren"], s10)
SEQ("S11", "L'océan intérieur", 2, "ocean", ["elias", "viktor", "anna", "soren"], s11)

# =====================================================================
# ACTE III - LA CITÉ
# =====================================================================


def s12():
    N("La cité était là, accrochée à la paroi, lumineuse et muette.")
    B("vista", 11, "la cité apparaît sur la falaise")
    L("ELIAS", "Il y a du monde. Des silhouettes. Et elles nous regardent.", "afraid")
    L("VIKTOR", "Ne bougez pas. Ne dites rien. Laissez-moi faire.", "determined")
    L("ANNA", "Professeur. Ils ont des lances.", "urgent")
    L("SOREN", "Et nous, nous avons un gamin, un savant et une carte. Restez derrière moi.", "calm")
    B("crowd", 9, "le peuple lumineux les entoure")
    L("ELIAS", "On vient en paix ! On ne veut rien prendre !", "afraid")
    L("VIKTOR", "Elias, tais-toi. Je suis le professeur. C'est moi qui parle.", "angry")
    L("ANNA", "Non. C'est lui qui a raison, et vous le savez.", "determined")
    L("VIKTOR", "La clé. Donnez-moi la clé. Elle m'appartient.", "angry")
    L("ELIAS", "Elle ne vous appartient pas. Elle nous a appelés, professeur. Nous tous.", "determined")
    N("La foule s'écarta. Une vieille voix, très douce, très ancienne, monta du sol.")
    B("crowd", 8, "la vieille femme lumineuse s'avance")
    L("ANNA", "Elle parle. Elle parle notre langue, ou presque.", "awe")
    L("ELIAS", "Elle dit... elle dit « encore une clé ».", "curious")
    L("VIKTOR", "Encore une clé ? Il y en a d'autres ?", "curious")
    L("SOREN", "Professeur, il y a des choses qui ne se prennent pas. Elles se demandent.", "calm")
    L("VIKTOR", "Je ne prends rien. Je prouve. C'est différent.", "angry")
    L("ANNA", "C'est différent pour vous. Pour eux, c'est la même main.", "determined")
    N("Viktor avança d'un pas. La clé dans sa main brillait comme une promesse, ou comme un piège.")
    B("detail", 8, "la clé dans la main de Viktor")


def s13():
    N("La clé tourna. Et le sol se souvint qu'il était un volcan.")
    B("volcano", 10, "la cité tremble, la lave monte")
    L("ELIAS", "Le sol tremble ! Le sol tremble vraiment !", "afraid")
    L("ANNA", "Ce n'est pas un tremblement, c'est un réveil ! La lave monte !", "urgent")
    L("VIKTOR", "Je ne voulais pas ça ! Je voulais prouver que j'avais raison !", "afraid")
    L("SOREN", "Vous avez prouvé, professeur. Maintenant courez !", "urgent")
    L("ELIAS", "Les tunnels ! Par où ? Le pont s'effondre !", "urgent")
    L("ANNA", "À gauche ! La carte dit qu'il respire vers l'ouest !", "urgent")
    B("run", 8, "course dans la cité qui s'effondre")
    L("SOREN", "Gamin, prends la vieille ! Anna, prends le professeur et ne le lâche pas !", "urgent")
    L("ELIAS", "Et vous ?!", "afraid")
    L("SOREN", "Je ferme la marche. C'est mon métier depuis quarante ans.", "calm")
    L("ELIAS", "Capitaine !", "afraid")
    L("SOREN", "Cours, gamin. Cours et ne me remercie pas maintenant.", "calm")
    N("Une colonne de feu s'éleva dans la cathédrale, et les cristaux chantèrent une note de verre cassé.")
    B("volcano", 9, "colonne de feu dans la cathédrale")
    L("ANNA", "Le tunnel ! Là ! La porte de pierre !", "urgent")
    L("VIKTOR", "Elle est fermée ! Elle est fermée !", "afraid")
    L("ELIAS", "La clé ! Utilisez la clé !", "urgent")
    L("VIKTOR", "Elle... elle obéit. Elle obéit à autre chose qu'à moi.", "awe")
    B("run", 7, "la porte s'ouvre, ils s'engouffrent")


def s14():
    N("Le tunnel était étroit, chaud, et il montait comme une prière.")
    B("run", 9, "course dans le tunnel, roche qui tombe")
    L("ELIAS", "Capitaine ! Capitaine, répondez !", "afraid")
    L("SOREN", "Je suis là, gamin. Je suis toujours là.", "calm")
    L("ANNA", "Il y a de la lumière devant ! De la vraie lumière !", "happy")
    L("VIKTOR", "Je tiens. Je tiens. Je ne vous lâcherai pas.", "determined")
    B("run", 7, "roche qui s'effondre derrière eux")
    L("ELIAS", "Professeur, la roche ! Elle tombe !", "urgent")
    L("VIKTOR", "Elias ! Passe devant ! Cours !", "urgent")
    L("ELIAS", "Pas sans vous !", "afraid")
    L("SOREN", "Va, gamin. Et quand tu seras dehors, ne te retourne pas tout de suite.", "calm")
    L("ELIAS", "Capitaine...", "sad")
    L("SOREN", "Je tiens ma promesse. Je la tiens enfin.", "calm")
    B("cave", 8, "la lumière de la sortie grandit")
    N("La sortie s'ouvrit sur le vent d'Islande, glacé, vivant, immense.")
    L("ELIAS", "Anna ! Professeur !", "afraid")
    L("ANNA", "On est là. On est là, Elias.", "worried")
    L("ELIAS", "Soren ?", "afraid")
    L("ANNA", "...La neige couvre ses traces. On attendra demain.", "sad")
    L("VIKTOR", "C'est moi. C'est ma faute. Tout ça, c'est moi.", "sad")
    L("ELIAS", "Non. C'est nous. Et on va remonter ce qu'on a vu.", "determined")
    B("vista", 10, "la neige islandaise, l'aube")


def s15():
    N("Un an plus tard, à Hambourg, la pluie nettoyait encore les vitres du laboratoire.")
    B("vista", 9, "le laboratoire au matin, lumière neuve")
    L("ELIAS", "Professeur, la bobine tremble encore.", "curious")
    L("VIKTOR", "Elle tremble parce qu'elle se souvient. Les machines ont de la mémoire, Elias.", "calm")
    L("ANNA", "J'ai fini la carte. La vraie. Celle qu'on peut montrer.", "determined")
    L("ELIAS", "Et la clé ?", "curious")
    L("VIKTOR", "Elle est là. Sur l'étagère. Elle attend qu'on la mérite.", "calm")
    L("ELIAS", "Et Soren ?", "sad")
    L("ANNA", "Soren est revenu par la mer, comme il l'avait promis. Il est arrivé hier soir.", "happy")
    L("ELIAS", "Il va bien ?", "curious")
    L("ANNA", "Il porte encore son vieux manteau. Et il parle comme s'il n'était jamais parti.", "calm")
    L("VIKTOR", "Elias. J'ai une faveur à te demander.", "calm")
    L("ELIAS", "Tout ce que vous voulez, professeur.", "curious")
    L("VIKTOR", "Appelle-moi Viktor. Le professeur a fini son cours.", "sad")
    B("vista", 10, "port de Hambourg au crépuscule")
    N("Dehors, le port s'étirait sous la brume. Sous nos pieds, quelque chose respirait toujours.")
    N("Et Elias savait maintenant que le monde ne se termine pas là où s'arrête la lumière.")
    N("Il commence exactement là.")
    B("end", 8, "carton final")


SEQ("S15", "Épilogue : Hambourg, 1890", 3, "labo", ["elias", "viktor", "anna"], s15)
SEQ("S12", "L'ancienne cité", 3, "cite", ["elias", "viktor", "anna", "soren"], s12)
SEQ("S13", "Les cavernes volcaniques", 3, "volcan", ["elias", "viktor", "anna", "soren"], s13)
SEQ("S14", "Le tunnel d'évacuation", 3, "tunnel", ["elias", "viktor", "anna", "soren"], s14)

# ordre de projection (S15 doit être la dernière séquence)
_ORDER = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12", "S13", "S14", "S15"]
SEQUENCES.sort(key=lambda s: _ORDER.index(s["id"]))


def build():
    return dict(title="Le Monde Sous Nos Pieds", lines=_lines, sequences=SEQUENCES)


if __name__ == "__main__":
    d = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "script.json")
    json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(_lines)} répliques, {len(SEQUENCES)} séquences -> {out}")
