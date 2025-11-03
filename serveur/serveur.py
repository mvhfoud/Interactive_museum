# ==================================================================
#
# Schéma d un serveur
#
# ===================================================================

import musee
import scene
import graphe
import math
import json
import random
from collections import defaultdict
from flask import Flask, jsonify, request

from flask_cors import CORS
app = Flask(import_name=__name__, static_url_path='', static_folder='../client')
CORS(app)

room_size_x = 10
room_size_z = 10
PADDING = 0.5

laScene = None
leMusee = None
file_tableaux_a_afficher = []
paintings_in_room = {}  # (i, j) -> list of tableau keys placed in that room

# Allowed range for i and j
MIN_I, MAX_I = 0, 4
MIN_J, MAX_J = 0, 4


analytics = {
    "tag_clicks": defaultdict(int),
    "painting_clicks": defaultdict(int),
    "room_dwell": defaultdict(float),
    "visitor_last_clock": {},
    "visitor_current_room": {}
}


def addWallsRoom(laScene, i, j):
    x, z = i * room_size_x, j * room_size_z
    x -= room_size_x / 2
    z -= room_size_z / 2

    suffixe = f"{i}-{j}"
    
    nomMurH = "H-" + suffixe
    laScene.actor(nomMurH, "actor") \
        .add(scene.wall(nomMurH, 8, 3, 0.1, "murBleu")) \
        .add(scene.position(x, 0, z))
    
    nomMurV = "V-" + suffixe
    laScene.actor(nomMurV, "actor") \
        .add(scene.wall(nomMurV, 8, 3, 0.1, "murBleu")) \
        .add(scene.position(x, 0, z)) \
        .add(scene.rotation(0, math.pi / 2, 0))


def addPaintingsRoom(laScene, leMusee, i, j, tableaux_ids):
    """
    Add paintings to the specified room using the given tableau keys.
    It's assumed that tableaux_ids are unique and available in leMusee.tableaux.
    """

    suffixe = f"{i}-{j}"
    x, z = i * room_size_x, j * room_size_z
    x -= room_size_x / 2
    z -= room_size_z / 2

    tab_idx = 0
    # Walls along X-axis
    for pos_mur_x in [x + room_size_x / 4, x + room_size_x * 3 / 4]:
        for pos_mur_z, rotation in [
            (z + room_size_z - PADDING, 0),
            (z + PADDING, math.pi)
        ]:
            if tab_idx < len(tableaux_ids):
                cle_tab = tableaux_ids[tab_idx]
                tableau = leMusee.tableaux[cle_tab]
                largeur, hauteur = tableau.largeur / 100, tableau.hauteur / 100
                pos_mur_y = 1.5

                nomTab = f"T-{suffixe}-{tableau.cle}"
                if nomTab not in laScene.actors():
                    laScene.actor(nomTab, "actor") \
                        .add(scene.poster(nomTab, largeur, hauteur, tableau.url)) \
                        .add(scene.position(pos_mur_x, pos_mur_y, pos_mur_z)) \
                        .add(scene.rotation(0, rotation, 0))

                tab_idx += 1

    # Walls along Z-axis
    for pos_mur_z in [z + room_size_z / 4, z + room_size_z * 3 / 4]:
        for pos_mur_x, rotation in [
            (x + room_size_z - PADDING, math.pi / 2),
            (x + PADDING, math.pi * 3 / 2)
        ]:
            if tab_idx < len(tableaux_ids):
                cle_tab = tableaux_ids[tab_idx]
                tableau = leMusee.tableaux[cle_tab]
                largeur, hauteur = tableau.largeur / 100, tableau.hauteur / 100
                pos_mur_y = 1.5

                nomTab = f"T-{suffixe}-{tableau.cle}"
                if nomTab not in laScene.actors():
                    laScene.actor(nomTab, "actor") \
                        .add(scene.poster(nomTab, largeur, hauteur, tableau.url)) \
                        .add(scene.position(pos_mur_x, pos_mur_y, pos_mur_z)) \
                        .add(scene.rotation(0, rotation, 0))

                tab_idx += 1


@app.route('/init')
def init():
    global laScene
    global leMusee
    global file_tableaux_a_afficher
    
    print("INIT")
    laScene = scene.Scene()
    leMusee = musee.Musee("assets/expo/", "inventaire.json")
    
    # test ajout asset
    laScene.actor("toit", "actor").add(scene.box("toit", 50, 0.1, 50, "blanc")) \
        .add(scene.position(20, 3, 20))

    for i in range(0, 6):
        for j in range(0, 6):
            addWallsRoom(laScene, i, j)


    return jsonify(laScene.jsonify())
     

@app.route('/tictac')
def tictac():
    global leMusee
    visitor_id = request.args.get("Visitor") or request.remote_addr or "anonymous"
    if leMusee is not None:
        t = request.args.get("Time", default=0, type=float)
        last_clock = analytics["visitor_last_clock"].get(visitor_id)
        if last_clock is not None and t >= last_clock:
            delta = t - last_clock
            current_room = analytics["visitor_current_room"].get(visitor_id)
            if current_room is not None:
                analytics["room_dwell"][current_room] += delta
        analytics["visitor_last_clock"][visitor_id] = t
        leMusee.graphe.synchrone()
        
    resultat = []
    return jsonify(resultat)


@app.route('/salle/')
def onSalle():
    global laScene
    global leMusee
    global file_tableaux_a_afficher
    global paintings_in_room
    
    if laScene is None or leMusee is None:
        return jsonify([])

    i = request.args.get("I", default=0, type=int)
    j = request.args.get("J", default=0, type=int)
    salle_time = request.args.get("Time", default=None, type=float)
    visitor_id = request.args.get("Visitor") or request.remote_addr or "anonymous"
    print("CHANGEMENT DE SALLE : i=", i, " - j=", j)

    # If out of allowed range, no paintings are shown.
    if not (MIN_I <= i <= MAX_I and MIN_J <= j <= MAX_J):
        analytics["visitor_current_room"][visitor_id] = (i, j)
        if salle_time is not None:
            analytics["visitor_last_clock"][visitor_id] = salle_time
        return jsonify(laScene.jsonify())

    previous_room = analytics["visitor_current_room"].get(visitor_id)
    if previous_room is not None and salle_time is not None:
        last_clock = analytics["visitor_last_clock"].get(visitor_id)
        if last_clock is not None and salle_time >= last_clock:
            delta = salle_time - last_clock
            analytics["room_dwell"][previous_room] += delta

    analytics["visitor_current_room"][visitor_id] = (i, j)
    if salle_time is not None:
        analytics["visitor_last_clock"][visitor_id] = salle_time

    # If paintings already exist for this room, just return the scene
    if (i, j) in paintings_in_room:
        return jsonify(laScene.jsonify())

    # We need to assign paintings for this room now
    # First, try to get up to 8 from file_tableaux_a_afficher
    tableaux_interessants_cles = []
    while len(file_tableaux_a_afficher) > 0 and len(tableaux_interessants_cles) < 8:
        candidate = file_tableaux_a_afficher.pop(0)
        if candidate in leMusee.tableaux_restants:
            tableaux_interessants_cles.append(candidate)

    # If fewer than 8, try from calculerObjetsDInteret
    if len(tableaux_interessants_cles) < 8:
        needed = 8 - len(tableaux_interessants_cles)
        new_paintings = leMusee.graphe.calculerObjetsDInteret(leMusee, needed)
        # Filter out any already used
        new_paintings = [t for t in new_paintings if t in leMusee.tableaux_restants and t not in tableaux_interessants_cles]
        tableaux_interessants_cles.extend(new_paintings)

    # If still fewer than 8, fill the rest with random paintings from tableaux_restants
    if len(tableaux_interessants_cles) < 8:
        needed = 8 - len(tableaux_interessants_cles)
        # Randomly select from remaining available paintings
        available_restants = list(leMusee.tableaux_restants - set(tableaux_interessants_cles))
        random.shuffle(available_restants)
        tableaux_interessants_cles.extend(available_restants[:needed])

    # We now have up to 8 paintings in tableaux_interessants_cles.
    # Store these paintings for this room
    paintings_in_room[(i, j)] = tableaux_interessants_cles

    # Place these paintings in the room
    addPaintingsRoom(laScene, leMusee, i, j, tableaux_interessants_cles)

    # Remove them from leMusee.tableaux_restants to prevent duplication elsewhere
    for tcle in tableaux_interessants_cles:
        if tcle in leMusee.tableaux_restants:
            leMusee.tableaux_restants.remove(tcle)

    return jsonify(laScene.jsonify())


@app.route('/click/')
def onClick():
    global leMusee
    
    x = request.args.get('X', default=0, type=float)
    y = request.args.get('Y', default=0, type=float)
    z = request.args.get('Z', default=0, type=float)
    nomObjet = request.args.get('Nom')

    if nomObjet is not None:
        print("Objet sélectionné : ", nomObjet)
        print("Point d'intersection : ", x, " - ", y, " - ", z)
        pars_obj = nomObjet.split("-")
        if pars_obj[0] == "T" and len(pars_obj) == 4:
            # c'est un tableau
            _, salle_i, salle_j, nom_tableau = pars_obj
            noeud_tableau = leMusee.graphe.obtenirNoeudConnaissantNom(nom_tableau)
            visitor_id = request.args.get("Visitor") or request.remote_addr or "anonymous"
            analytics["painting_clicks"][nom_tableau] += 1
            if noeud_tableau and hasattr(noeud_tableau, "tags"):
                for tag in noeud_tableau.tags:
                    analytics["tag_clicks"][tag] += 1
            current_room = analytics["visitor_current_room"].get(visitor_id)
            if current_room is None:
                analytics["visitor_current_room"][visitor_id] = (int(salle_i), int(salle_j))
            print("Tags du tableau : ", noeud_tableau.tags)
            leMusee.graphe.asynchrone(noeud_tableau)
            leMusee.graphe.calculUpInteret()
            leMusee.graphe.calculDownInteret()
            
            print("Interet des concepts :\n", leMusee.graphe.root)
            
    resultat = []
    return jsonify(resultat)


@app.route('/assets')
def assets():
    materiaux = {}
    
    materiaux["rouge"] = {"color":[1,0,0]}
    materiaux["vert"]  = {"color":[0,1,0]} 
    materiaux["bleu"]  = {"color":[0,0,1]} 
    materiaux["blanc"] = {"color":[1,1,1], "texture":"./assets/textures/murs/dante.jpg","uScale":1,"vScale":1}
    materiaux["murBriques"] = {"color":[1,1,1], "texture":"./assets/textures/murs/briques.jpg","uScale":2,"vScale":1}
    materiaux["murBleu"] = {"color":[1,1,1], "texture":"./assets/textures/murs/bleuCanard.jpg","uScale":2,"vScale":1} 
    materiaux["parquet"] = {"color":[1,1,1], "texture":"./assets/textures/sol/parquet.jpg","uScale":2,"vScale":2}   

    return jsonify(materiaux)


@app.route('/metrics')
def metrics():
    def sort_dict_items(dico):
        return sorted(dico.items(), key=lambda item: item[1], reverse=True)

    tag_stats = sort_dict_items(analytics["tag_clicks"])
    painting_stats = sort_dict_items(analytics["painting_clicks"])
    room_stats = [
        {"room": f"{room[0]}-{room[1]}", "seconds": dwell_time}
        for room, dwell_time in analytics["room_dwell"].items()
    ]
    return jsonify({
        "tags": tag_stats,
        "paintings": painting_stats,
        "rooms": room_stats,
        "activeVisitors": len(analytics["visitor_current_room"])
    })


if __name__ == "__main__": 
    app.run(debug=True)
